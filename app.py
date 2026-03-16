from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
import mysql.connector
from mysql.connector import Error
from werkzeug.utils import secure_filename
import os
import time
import humanize
from functools import wraps
from dotenv import load_dotenv
from admin import register_admin_routes
from registration import register_registration_routes

# ==============================================
# Database Helper Functions
# ==============================================

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# Load environment variables from .env file
load_dotenv() 

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')
if not app.secret_key:
    raise ValueError("No SECRET_KEY set for Flask application. Please set it in .env file")

# ==============================================
# Register Admin Routes
# ==============================================

@app.context_processor
def inject_rachel_email():
    from admin import RACHEL_EMAIL
    return dict(rachel_email=RACHEL_EMAIL)

register_admin_routes(app, get_db_connection)
register_registration_routes(app, get_db_connection) 

# Database configuration
db_config = {
    'host': os.getenv('MYSQL_HOST'),
    'database': os.getenv('MYSQL_DB'),
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci'
}

# Upload configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt', 'jpg','jpeg', 'png', 'gif', 'zip', 'xlsx', 'xls', 'pptx', 'ppt', 'csv', 'mp3', 'mp4', 'wav'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ==============================================
# Login Required Decorator
# ==============================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ==============================================
# Database Helper Functions
# ==============================================

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        return None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def format_file_size(size):
    """Format file size in human readable format"""
    if size is None:
        return 'N/A'
    return humanize.naturalsize(size)

def get_file_icon(file_type):
    """Return appropriate emoji icon for file type"""
    if not file_type:
        return '📄'
    
    file_type = file_type.lower()
    if 'pdf' in file_type:
        return '📄'
    elif 'image' in file_type or any(ext in file_type for ext in ['jpg', 'jpeg', 'png', 'gif']):
        return '🖼️'
    elif 'word' in file_type or 'document' in file_type:
        return '📝'
    elif 'excel' in file_type or 'spreadsheet' in file_type:
        return '📊'
    elif 'powerpoint' in file_type or 'presentation' in file_type:
        return '📽️'
    elif 'zip' in file_type or 'archive' in file_type or 'compressed' in file_type:
        return '📦'
    elif 'audio' in file_type or any(ext in file_type for ext in ['mp3', 'wav']):
        return '🎵'
    elif 'video' in file_type or any(ext in file_type for ext in ['mp4', 'mov']):
        return '🎬'
    else:
        return '📁'

# ==============================================
# Simple Authentication Routes
# ==============================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    # If already logged in, go to home
    if 'user_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            # Simple password check using SHA2 (matches your SQL setup)
            cursor.execute("""
                SELECT user_id, email, first_name, last_name 
                FROM users 
                WHERE email = %s AND password_hash = SHA2(%s, 256)
            """, (email, password))
            user = cursor.fetchone()
            
            if user:
                # Update last login
                cursor.execute("UPDATE users SET last_login = NOW() WHERE user_id = %s", (user['user_id'],))
                conn.commit()
                
                # Set session
                session['user_id'] = user['user_id']
                session['user_email'] = user['email']
                session['user_name'] = f"{user['first_name'] or ''} {user['last_name'] or ''}".strip() or user['email']
                
                flash(f'Welcome back!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid email or password', 'error')
            
            cursor.close()
            conn.close()
        else:
            flash('Database connection error', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         email = request.form.get('email', '').strip()
#         first_name = request.form.get('first_name', '').strip()
#         last_name = request.form.get('last_name', '').strip()
#         password = request.form.get('password', '')
#         confirm_password = request.form.get('confirm_password', '')
        
#         # Simple validation
#         if not email or not password:
#             flash('Email and password are required', 'error')
#             return render_template('register.html')
        
#         if password != confirm_password:
#             flash('Passwords do not match', 'error')
#             return render_template('register.html')
        
#         conn = get_db_connection()
#         if conn:
#             cursor = conn.cursor(dictionary=True)
            
#             # Check if email exists
#             cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
#             if cursor.fetchone():
#                 flash('Email already registered', 'error')
#                 cursor.close()
#                 conn.close()
#                 return render_template('register.html')
            
#             # Insert new user
#             try:
#                 cursor.execute("""
#                     INSERT INTO users (email, password_hash, first_name, last_name, created_at)
#                     VALUES (%s, SHA2(%s, 256), %s, %s, NOW())
#                 """, (email, password, first_name, last_name))
#                 conn.commit()
                
#                 flash('Registration successful! Please log in.', 'success')
#                 return redirect(url_for('login'))
#             except mysql.connector.Error as e:
#                 flash(f'Registration failed: {str(e)}', 'error')
#             finally:
#                 cursor.close()
#                 conn.close()
#         else:
#             flash('Database connection error', 'error')
    
#     return render_template('register.html')

# ==============================================
# Main Research Item Routes
# ==============================================

@app.route('/')
@login_required
def index():
    conn = get_db_connection()
    items = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                ri.ID,
                ri.Start_Date,
                ri.End_Date,
                ri.Name_of_Researcher,
                d.description_name as Description,
                p.priority_name as Priority,
                s.status_name as Status,
                al.location_name as ArchiveLocation,
                (SELECT COUNT(*) FROM ArchiveReferences WHERE research_item_id = ri.ID) as ArchiveRefCount,
                (SELECT COUNT(*) FROM Documents WHERE research_item_id = ri.ID) as DocumentCount
            FROM ResearchItems ri
            LEFT JOIN Description d ON ri.Description_ID = d.description_id
            LEFT JOIN Priority p ON ri.Priority_ID = p.priority_id
            LEFT JOIN Status s ON ri.Status_ID = s.status_id
            LEFT JOIN ArchiveLocation al ON ri.Archive_Location_ID = al.location_id
            ORDER BY ri.ID DESC
        """)
        items = cursor.fetchall()
        cursor.close()
        conn.close()
    
    return render_template('index.html', items=items)

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    conn = get_db_connection()
    opts = {'descriptions': [], 'priorities': [], 'statuses': [], 'locations': []}
    
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT description_id, description_name FROM Description ORDER BY description_name")
        opts['descriptions'] = cursor.fetchall()
        cursor.execute("SELECT priority_id, priority_name FROM Priority ORDER BY priority_name")
        opts['priorities'] = cursor.fetchall()
        cursor.execute("SELECT status_id, status_name FROM Status ORDER BY status_name")
        opts['statuses'] = cursor.fetchall()
        cursor.execute("SELECT location_id, location_name FROM ArchiveLocation ORDER BY location_name")
        opts['locations'] = cursor.fetchall()
        cursor.close()
        conn.close()
    
    if request.method == 'POST':
        start_date = request.form.get('start_date') or None
        end_date = request.form.get('end_date') or None
        researcher = request.form.get('researcher')
        reviewer = request.form.get('reviewer')
        desc_id = request.form.get('description_id') or None
        priority_id = request.form.get('priority_id') or None
        status_id = request.form.get('status_id') or None
        loc_id = request.form.get('archive_location_id') or None
        other_links = request.form.get('other_links')
        notes = request.form.get('id_notes')
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ResearchItems 
                (Start_Date, End_Date, Name_of_Researcher, Name_of_Reviewer, 
                 Description_ID, Priority_ID, Status_ID, Archive_Location_ID, 
                 Other_Links, ID_Notes, created_by)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (start_date, end_date, researcher, reviewer, desc_id, priority_id, 
                  status_id, loc_id, other_links, notes, session['user_id']))
            conn.commit()
            item_id = cursor.lastrowid
            cursor.close()
            conn.close()
            
            flash('Research item added successfully', 'success')
            return redirect(url_for('view', item_id=item_id))
    
    return render_template('add.html', opts=opts)

@app.route('/view/<int:item_id>')
@login_required
def view(item_id):
    conn = get_db_connection()
    item = None
    archive_refs = []
    documents = []
    
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get main item
        cursor.execute("""
            SELECT 
                ri.*,
                d.description_name as Description,
                p.priority_name as Priority,
                s.status_name as Status,
                al.location_name as ArchiveLocation,
                creator.email as created_by_email
            FROM ResearchItems ri
            LEFT JOIN Description d ON ri.Description_ID = d.description_id
            LEFT JOIN Priority p ON ri.Priority_ID = p.priority_id
            LEFT JOIN Status s ON ri.Status_ID = s.status_id
            LEFT JOIN ArchiveLocation al ON ri.Archive_Location_ID = al.location_id
            LEFT JOIN users creator ON ri.created_by = creator.user_id
            WHERE ri.ID = %s
        """, (item_id,))
        item = cursor.fetchone()
        
        if item:
            # Get archive references - show first name only
            cursor.execute("""
                SELECT ar.*, 
                    COALESCE(u.first_name, 'Deleted User') as created_by_email
                FROM ArchiveReferences ar
                LEFT JOIN users u ON ar.created_by = u.user_id
                WHERE ar.research_item_id = %s
                ORDER BY ar.created_date DESC
            """, (item_id,))
            archive_refs = cursor.fetchall()
            
            # Get documents - show first name only
            cursor.execute("""
                SELECT d.document_id, d.document_name, d.file_path, d.file_size, 
                    d.file_type, d.upload_date, d.description,  # Make sure description is selected
                    COALESCE(u.first_name, 'Unknown') as uploaded_by_email
                FROM Documents d
                LEFT JOIN users u ON d.created_by = u.user_id
                WHERE d.research_item_id = %s
                ORDER BY d.upload_date DESC
             """, (item_id,))
            documents = cursor.fetchall()            
            # Format file sizes for display
            for doc in documents:
                doc['formatted_size'] = format_file_size(doc['file_size'])
                doc['icon'] = get_file_icon(doc['file_type'])
        
        cursor.close()
        conn.close()
    
    if not item:
        flash('Research item not found', 'error')
        return redirect(url_for('index'))
    
    return render_template('view.html', item=item, archive_refs=archive_refs, documents=documents)

@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
def edit(item_id):
    conn = get_db_connection()
    opts = {'descriptions': [], 'priorities': [], 'statuses': [], 'locations': []}
    
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get dropdown options
        cursor.execute("SELECT description_id, description_name FROM Description ORDER BY description_name")
        opts['descriptions'] = cursor.fetchall()
        cursor.execute("SELECT priority_id, priority_name FROM Priority ORDER BY priority_name")
        opts['priorities'] = cursor.fetchall()
        cursor.execute("SELECT status_id, status_name FROM Status ORDER BY status_name")
        opts['statuses'] = cursor.fetchall()
        cursor.execute("SELECT location_id, location_name FROM ArchiveLocation ORDER BY location_name")
        opts['locations'] = cursor.fetchall()
        
        # Get current item
        cursor.execute("SELECT * FROM ResearchItems WHERE ID = %s", (item_id,))
        item = cursor.fetchone()
        
        cursor.close()
        conn.close()
    
    if request.method == 'POST':
        start_date = request.form.get('start_date') or None
        end_date = request.form.get('end_date') or None
        researcher = request.form.get('researcher')
        reviewer = request.form.get('reviewer')
        desc_id = request.form.get('description_id') or None
        priority_id = request.form.get('priority_id') or None
        status_id = request.form.get('status_id') or None
        loc_id = request.form.get('archive_location_id') or None
        other_links = request.form.get('other_links')
        notes = request.form.get('id_notes')
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE ResearchItems SET
                    Start_Date = %s, End_Date = %s, Name_of_Researcher = %s,
                    Name_of_Reviewer = %s, Description_ID = %s, Priority_ID = %s,
                    Status_ID = %s, Archive_Location_ID = %s, Other_Links = %s,
                    ID_Notes = %s
                WHERE ID = %s
            """, (start_date, end_date, researcher, reviewer, desc_id, priority_id,
                  status_id, loc_id, other_links, notes, item_id))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Research item updated successfully', 'success')
            return redirect(url_for('view', item_id=item_id))
    
    return render_template('edit.html', item=item, opts=opts)

@app.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete(item_id):
    conn = get_db_connection()
    if conn:
        # First get all documents to delete physical files
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT file_path FROM Documents WHERE research_item_id = %s", (item_id,))
        documents = cursor.fetchall()
        
        # Delete physical files
        for doc in documents:
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], doc['file_path'])
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Error deleting file {file_path}: {e}")
        
        # Delete research item (cascade deletes references and documents from DB)
        cursor.execute("DELETE FROM ResearchItems WHERE ID = %s", (item_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Research item and all associated data deleted', 'success')
    
    return redirect(url_for('index'))

# ==============================================
# Archive Reference Routes
# ==============================================

@app.route('/add_archive_ref/<int:item_id>', methods=['POST'])
@login_required
def add_archive_ref(item_id):
    code = request.form['reference_code']
    url = request.form.get('reference_url')
    description = request.form.get('description')
    
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ArchiveReferences 
            (research_item_id, reference_code, reference_url, description, created_by)
            VALUES (%s, %s, %s, %s, %s)
        """, (item_id, code, url, description, session['user_id']))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Archive reference added', 'success')
    
    return redirect(url_for('view', item_id=item_id) + '#archive-refs')

@app.route('/delete_archive_ref/<int:reference_id>', methods=['POST'])
@login_required
def delete_archive_ref(reference_id):
    item_id = request.form.get('item_id')
    
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM ArchiveReferences WHERE reference_id = %s", (reference_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Archive reference deleted', 'success')
    
    return redirect(url_for('view', item_id=item_id) + '#archive-refs')

# ==============================================
# Document Routes
# ==============================================

@app.route('/upload_document/<int:item_id>', methods=['POST'])
@login_required
def upload_document(item_id):
    """Upload a document for a research item"""
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('view', item_id=item_id) + '#documents')
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('view', item_id=item_id) + '#documents')
    
    description = request.form.get('description', '')
    
    # Check if file type is allowed
    if not allowed_file(file.filename):
        flash(f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}", 'error')
        return redirect(url_for('view', item_id=item_id) + '#documents')
    
    # Check file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)
    
    if file_size > MAX_FILE_SIZE:
        flash(f"File too large (max {humanize.naturalsize(MAX_FILE_SIZE)})", 'error')
        return redirect(url_for('view', item_id=item_id) + '#documents')
    
    try:
        # Generate unique filename
        original_filename = secure_filename(file.filename)
        timestamp = int(time.time())
        name, ext = os.path.splitext(original_filename)
        import random
        random_suffix = random.randint(1000, 9999)
        unique_filename = f"{timestamp}_{random_suffix}_{name[:50]}{ext}"
        
        # Save file
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        
        # Get file type
        file_type = file.content_type
        if not file_type:
            ext = ext.lower().replace('.', '')
            file_type = f"application/{ext}" if ext else "application/octet-stream"
        
        # Save to database
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Documents 
                (research_item_id, document_name, file_path, file_size, file_type, description, created_by)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (item_id, original_filename, unique_filename, file_size, file_type, description, session['user_id']))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash(f'Uploaded "{original_filename}"', 'success')
        else:
            flash('Database connection error', 'error')
            
    except Exception as e:
        flash(f'Error uploading file: {str(e)}', 'error')
        # Clean up file if upload failed
        if 'unique_filename' in locals():
            file_to_delete = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            if os.path.exists(file_to_delete):
                try:
                    os.remove(file_to_delete)
                except:
                    pass
    
    return redirect(url_for('view', item_id=item_id) + '#documents')

@app.route('/documents/<filename>')
@login_required
def view_document(filename):
    """View a document in the browser"""
    try:
        filename = secure_filename(filename)
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception as e:
        flash(f'Error viewing document: {str(e)}', 'error')
        return redirect(request.referrer or url_for('index'))

@app.route('/documents/<filename>/download')
@login_required
def download_document(filename):
    """Download a document"""
    try:
        filename = secure_filename(filename)
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    except Exception as e:
        flash(f'Error downloading document: {str(e)}', 'error')
        return redirect(request.referrer or url_for('index'))

@app.route('/delete_document/<int:document_id>', methods=['POST'])
@login_required
def delete_document(document_id):
    item_id = request.form.get('item_id')
    
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT file_path, document_name FROM Documents WHERE document_id = %s", (document_id,))
        doc = cursor.fetchone()
        
        if doc:
            # Delete physical file
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], doc['file_path'])
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except Exception as e:
                    flash(f'Error deleting file: {str(e)}', 'error')
            
            # Delete from database
            cursor.execute("DELETE FROM Documents WHERE document_id = %s", (document_id,))
            conn.commit()
            flash(f'Document "{doc["document_name"]}" deleted', 'success')
        else:
            flash('Document not found', 'error')
        
        cursor.close()
        conn.close()
    
    return redirect(url_for('view', item_id=item_id) + '#documents')

# ==============================================
# Reference Management Routes
# ==============================================

@app.route('/refs/<ref_key>')
@login_required
def refs_list(ref_key):
    table_map = {
        'priority': ('Priority', 'priority_id', 'priority_name'),
        'status': ('Status', 'status_id', 'status_name'),
        'description': ('Description', 'description_id', 'description_name'),
        'location': ('ArchiveLocation', 'location_id', 'location_name')
    }
    
    if ref_key not in table_map:
        flash('Invalid reference type', 'error')
        return redirect(url_for('index'))
    
    table, id_col, name_col = table_map[ref_key]
    
    conn = get_db_connection()
    rows = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"SELECT {id_col} as id, {name_col} as name FROM {table} ORDER BY {name_col}")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
    
    return render_template('refs_list.html', ref_key=ref_key, rows=rows)

@app.route('/refs/<ref_key>/add', methods=['GET', 'POST'])
@login_required
def refs_add(ref_key):
    table_map = {
        'priority': ('Priority', 'priority_name'),
        'status': ('Status', 'status_name'),
        'description': ('Description', 'description_name'),
        'location': ('ArchiveLocation', 'location_name')
    }
    
    if ref_key not in table_map:
        flash('Invalid reference type', 'error')
        return redirect(url_for('index'))
    
    table, name_col = table_map[ref_key]
    
    if request.method == 'POST':
        name = request.form['name']
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(f"INSERT INTO {table} ({name_col}) VALUES (%s)", (name,))
                conn.commit()
                flash('Added successfully', 'success')
            except mysql.connector.IntegrityError:
                flash('This value already exists', 'error')
            finally:
                cursor.close()
                conn.close()
        
        return redirect(url_for('refs_list', ref_key=ref_key))
    
    return render_template('refs_add.html', ref_key=ref_key)

@app.route('/refs/<ref_key>/delete/<int:item_id>', methods=['POST'])
@login_required
def refs_delete(ref_key, item_id):
    table_map = {
        'priority': 'Priority',
        'status': 'Status',
        'description': 'Description',
        'location': 'ArchiveLocation'
    }
    
    if ref_key not in table_map:
        flash('Invalid reference type', 'error')
        return redirect(url_for('index'))
    
    table = table_map[ref_key]
    id_col = f"{ref_key}_id" if ref_key != 'location' else 'location_id'
    
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(f"DELETE FROM {table} WHERE {id_col} = %s", (item_id,))
            conn.commit()
            flash('Deleted successfully', 'success')
        except mysql.connector.IntegrityError:
            flash('Cannot delete - this value is in use', 'error')
        finally:
            cursor.close()
            conn.close()
    
    return redirect(url_for('refs_list', ref_key=ref_key))

# ==============================================
# User Profile Routes (Simplified)
# ==============================================

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    conn = get_db_connection()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE users 
                    SET first_name = %s, last_name = %s 
                    WHERE user_id = %s
                """, (first_name, last_name, session['user_id']))
                conn.commit()
                cursor.close()
                
                # Update session name
                session['user_name'] = f"{first_name} {last_name}".strip() or session['user_email']
                flash('Profile updated', 'success')
        
        elif action == 'change_password':
            current = request.form.get('current_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')
            
            if new != confirm:
                flash('New passwords do not match', 'error')
            else:
                # Simple password check
                cursor = conn.cursor(dictionary=True)
                cursor.execute("""
                    SELECT user_id FROM users 
                    WHERE user_id = %s AND password_hash = SHA2(%s, 256)
                """, (session['user_id'], current))
                if cursor.fetchone():
                    cursor.execute("""
                        UPDATE users 
                        SET password_hash = SHA2(%s, 256) 
                        WHERE user_id = %s
                    """, (new, session['user_id']))
                    conn.commit()
                    flash('Password changed', 'success')
                else:
                    flash('Current password is incorrect', 'error')
                cursor.close()
        
        conn.close()
        return redirect(url_for('profile'))
    
    # GET request - fetch user data
    user = None
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT user_id, email, first_name, last_name, created_at, last_login
            FROM users WHERE user_id = %s
        """, (session['user_id'],))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
    
    return render_template('profile.html', user=user)

@app.route('/users')
@login_required
def list_users():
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
    
    return render_template('users_list.html', users=users)

# ==============================================
# Error Handlers
# ==============================================

@app.errorhandler(413)
def too_large(e):
    flash(f'File too large. Max size: {humanize.naturalsize(MAX_FILE_SIZE)}', 'error')
    return redirect(request.referrer or url_for('index'))

@app.errorhandler(404)
def page_not_found(e):
    flash('Page not found', 'error')
    return redirect(url_for('index'))

# ==============================================
# Run the app
# ==============================================

if __name__ == '__main__':
    app.run(debug=True)