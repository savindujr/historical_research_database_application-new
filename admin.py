# admin.py - Simple admin functions (no blueprints)
from functools import wraps
from flask import flash, redirect, url_for, session, request, render_template
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()


# Rachel's email constant
RACHEL_EMAIL = os.getenv("RACHEL_EMAIL")

def rachel_required(f):
    """Decorator to ensure only Rachel can access admin functions"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first', 'error')
            return redirect(url_for('login'))
        
        if session.get('user_email') != RACHEL_EMAIL:
            flash('Only the Chairperson can access this page', 'error')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

def verify_rachel_password(password, get_db_connection):
    """Verify that the password matches Rachel's account"""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT user_id FROM users 
            WHERE email = %s AND password_hash = SHA2(%s, 256)
        """, (RACHEL_EMAIL, password))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result is not None
    return False

def register_admin_routes(app, get_db_connection):
    """Register all admin routes with the Flask app"""
    
    @app.route('/admin-dashboard')
    @rachel_required
    def admin_dashboard():
        """Admin dashboard with statistics"""
        conn = get_db_connection()
        stats = {}
        
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            # Get statistics
            cursor.execute("SELECT COUNT(*) as total FROM users")
            stats['total_users'] = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as total FROM ResearchItems")
            stats['total_items'] = cursor.fetchone()['total']
            
            cursor.execute("SELECT COUNT(*) as total FROM Documents")
            stats['total_docs'] = cursor.fetchone()['total']
            
            # Get recent users
            cursor.execute("""
                SELECT user_id, email, first_name, last_name, created_at 
                FROM users 
                ORDER BY created_at DESC 
                LIMIT 5
            """)
            stats['recent_users'] = cursor.fetchall()
            
            cursor.close()
            conn.close()
        
        return render_template('admin_dashboard.html', stats=stats)
    
    @app.route('/admin-users')
    @rachel_required
    def admin_users():
        """Admin user list with delete option"""
        conn = get_db_connection()
        users = []
        
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT user_id, email, first_name, last_name, created_at, last_login
                FROM users 
                ORDER BY created_at DESC
            """)
            users = cursor.fetchall()
            cursor.close()
            conn.close()
        
        return render_template('admin_users.html', users=users, rachel_email=RACHEL_EMAIL)
    
    @app.route('/admin-delete-user/<int:user_id>', methods=['POST'])
    @rachel_required
    def admin_delete_user(user_id):
        """Delete a user - requires Rachel's password confirmation"""
        
        # Don't allow deleting yourself
        if user_id == session['user_id']:
            flash('You cannot delete your own account', 'error')
            return redirect(url_for('admin_users'))
        
        # PROTECT ADMIN ACCOUNT - Check if trying to delete the system Admin
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT email FROM users WHERE user_id = %s", (user_id,))
            user_to_delete = cursor.fetchone()
            cursor.close()
            conn.close()
            
            # Block deletion of Admin account
            if user_to_delete and user_to_delete['email'] == 'admin@tiakitaongatrust':
                flash('❌ The Admin system account cannot be deleted', 'error')
                return redirect(url_for('admin_users'))
        
        # Get password from form
        password = request.form.get('password', '')
        
        if not password:
            flash('Please enter your password to confirm deletion', 'error')
            return redirect(url_for('admin_users'))
        
        # Verify it's really Rachel
        if not verify_rachel_password(password, get_db_connection):
            flash('Incorrect password - deletion cancelled', 'error')
            return redirect(url_for('admin_users'))
        
        # Proceed with deletion
        conn = get_db_connection()
        
        if conn:
            cursor = conn.cursor(dictionary=True)
            try:
                # Get user info for message
                cursor.execute("SELECT email FROM users WHERE user_id = %s", (user_id,))
                user = cursor.fetchone()
                
                if not user:
                    flash('User not found', 'error')
                    return redirect(url_for('admin_users'))
                
                # Double-check again before deleting (extra safety)
                if user['email'] == 'admin@tiakitaongatrust':
                    flash('❌ Cannot delete system Admin account', 'error')
                    return redirect(url_for('admin_users'))
                
                # Delete the user
                cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
                conn.commit()
                
                flash(f'✅ User {user["email"]} has been deleted successfully', 'success')
                
            except mysql.connector.Error as e:
                flash(f'Error deleting user: {str(e)}', 'error')
                conn.rollback()
            finally:
                cursor.close()
                conn.close()
        
        return redirect(url_for('admin_users'))
    
    # Optional: Setup admin tables
    @app.route('/admin-setup', methods=['POST'])
    @rachel_required
    def admin_setup():
        """Create deletion_log table if it doesn't exist"""
        conn = get_db_connection()
        
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS deletion_log (
                        log_id INT PRIMARY KEY AUTO_INCREMENT,
                        admin_user_id INT,
                        deleted_user_id INT,
                        deleted_user_email VARCHAR(255),
                        deletion_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (admin_user_id) REFERENCES users(user_id),
                        FOREIGN KEY (deleted_user_id) REFERENCES users(user_id)
                    )
                """)
                conn.commit()
                flash('✅ Admin tables setup complete', 'success')
            except mysql.connector.Error as e:
                flash(f'Error setting up admin tables: {str(e)}', 'error')
            finally:
                cursor.close()
                conn.close()
        
        return redirect(url_for('admin_dashboard'))