# registration.py - Simple user registration for Rachel only
from functools import wraps
from flask import flash, redirect, url_for, session, request, render_template
import mysql.connector
import os

# Get Rachel's email from environment variable
RACHEL_EMAIL = os.getenv("RACHEL_EMAIL")

def rachel_required(f):
    """Decorator to ensure only Rachel can access registration functions"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first', 'error')
            return redirect(url_for('login'))
        
        if session.get('user_email') != RACHEL_EMAIL:
            flash('Only the Chairperson can register new users', 'error')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function

def register_registration_routes(app, get_db_connection):
    """Register all user registration routes with the Flask app"""
    
    @app.route('/admin/register-user', methods=['GET', 'POST'])
    @rachel_required
    def admin_register_user():
        """Rachel-only page to register new users"""
        
        if request.method == 'POST':
            email = request.form.get('email', '').strip()
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            password = request.form.get('password', '')
            
            # Simple validation
            if not email or not password:
                flash('Email and password are required', 'error')
                return render_template('admin_register_user.html')
            
            if len(password) < 4:  # Simple check, you can adjust
                flash('Password must be at least 4 characters', 'error')
                return render_template('admin_register_user.html')
            
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                
                # Check if email exists
                cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    flash(f'Email {email} is already registered', 'error')
                    cursor.close()
                    conn.close()
                    return render_template('admin_register_user.html')
                
                # Insert new user
                try:
                    cursor.execute("""
                        INSERT INTO users (email, password_hash, first_name, last_name, created_at)
                        VALUES (%s, SHA2(%s, 256), %s, %s, NOW())
                    """, (email, password, first_name, last_name))
                    conn.commit()
                    
                    flash(f'✅ User {email} registered successfully!', 'success')
                    return redirect(url_for('admin_users'))
                    
                except mysql.connector.Error as e:
                    flash(f'Registration failed: {str(e)}', 'error')
                    conn.rollback()
                finally:
                    cursor.close()
                    conn.close()
            else:
                flash('Database connection error', 'error')
        
        return render_template('admin_register_user.html')
    
    # Optional: Disable public registration
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """Public registration disabled - redirect to login with message"""
        flash('New account registration is handled by the Chairperson only. Please contact Rachel directly.', 'info')
        return redirect(url_for('login'))