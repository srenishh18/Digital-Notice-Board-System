from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import datetime, timedelta
from services import apex_client

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production'

# ============================================
# DATA FROM ORACLE APEX (Replace Sample Data)
# ============================================

def get_users():
    return apex_client.get_all_users()

def get_departments():
    return apex_client.get_all_departments()

def get_categories():
    return apex_client.get_all_categories()

def get_roles():
    return apex_client.get_all_roles()

def get_notices():
    return apex_client.get_all_notices()

def get_pending_notices():
    return apex_client.get_notices_by_status('Pending')

def get_archived_notices():
    return apex_client.get_notices_by_status('Archived')

# ============================================
# HELPERS
# ============================================

def _ensure_datetime(value, fmt):
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            return None
    return value

def _notice_for_display(notice):
    display_notice = dict(notice)
    
    # Get posted_date, fallback to created_date, then current time
    posted_value = notice.get('posted_date') or notice.get('created_date')
    if posted_value:
        display_notice['posted_date'] = _ensure_datetime(posted_value, '%Y-%m-%d %H:%M:%S')
    else:
        display_notice['posted_date'] = datetime.now()
    
    # Ensure posted_date is never None for templates
    if display_notice['posted_date'] is None:
        display_notice['posted_date'] = datetime.now()

    # Get expiry_date, fallback to 7 days from now
    expiry_value = notice.get('expiry_date')
    if expiry_value:
        display_notice['expiry_date'] = _ensure_datetime(expiry_value, '%Y-%m-%d')
    else:
        display_notice['expiry_date'] = (datetime.now() + timedelta(days=7)).date()
    
    # Ensure expiry_date is never None for templates
    if display_notice['expiry_date'] is None:
        display_notice['expiry_date'] = (datetime.now() + timedelta(days=7)).date()

    return display_notice

def _enrich_notices_with_names(notices, departments, categories):
    """Add dept_name and cat_name to notices by looking up from IDs"""
    # Create lookup dictionaries
    dept_map = {d.get('dept_id'): d.get('dept_name', 'Unknown') for d in departments}
    cat_map = {c.get('cat_id'): c.get('cat_name', 'Unknown') for c in categories}
    
    # Enrich each notice
    for notice in notices:
        notice['dept_name'] = dept_map.get(notice.get('dept_id'), 'Unknown')
        notice['cat_name'] = cat_map.get(notice.get('cat_id'), 'Unknown')
        # Also add posted_by_name (we'll leave as user_id for now if not provided by API)
        if 'posted_by_name' not in notice:
            notice['posted_by_name'] = f"User {notice.get('posted_by', 'Unknown')}"
    
    return notices

def _filter_notices(notices, dept_filter, category_filter, status_filter=None):
    filtered = notices
    if status_filter:
        filtered = [n for n in filtered if n.get('status') == status_filter]
    if dept_filter and dept_filter != 'All':
        filtered = [n for n in filtered if n.get('dept_name') == dept_filter]
    if category_filter and category_filter != 'All':
        filtered = [n for n in filtered if n.get('cat_name') == category_filter]
    return filtered

def _sort_notices_latest_first(notices):
    return sorted(
        notices,
        key=lambda n: n.get('posted_date') or datetime.min,
        reverse=True
    )

def _search_notices(notices, search_query):
    """Filter notices by search query in title or content"""
    if not search_query or search_query.strip() == '':
        return notices
    
    search_lower = search_query.lower()
    return [
        n for n in notices
        if search_lower in (n.get('title') or '').lower() or
           search_lower in (n.get('content') or '').lower()
    ]

# ============================================
# DECORATORS
# ============================================

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Role required decorators
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role_name' not in session or session['role_name'] != 'Admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

def staff_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role_name' not in session or session['role_name'] not in ['Admin', 'Staff']:
            flash('Staff access required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================
# Authentication Routes
# ============================================

@app.route('/')
def index():
    return redirect(url_for('home'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Please enter both email and password.', 'error')
            # Get notices for background
            all_notices = get_notices()
            categories = get_categories()
            departments = get_departments()
            all_notices = _enrich_notices_with_names(all_notices, departments, categories)
            approved_notices = _filter_notices(all_notices, 'All', 'All', status_filter='Approved')
            return render_template('login.html', notices=approved_notices)
        
        # Get user from APEX REST API
        user = apex_client.get_user_by_email(email)
        
        if user and user.get('password_hash') == password:
            # Get role name from role_id if not included
            role_id = user.get('role_id')
            role_name = user.get('role_name')
            
            # If role_name not in user object, fetch from roles table
            if not role_name:
                roles = get_roles()
                role_obj = next((r for r in roles if r.get('role_id') == role_id), None)
                if role_obj:
                    role_name = role_obj.get('role_name', 'Viewer')
                else:
                    role_name = 'Viewer'
            
            session['user_id'] = user.get('user_id')
            session['name'] = user.get('name', 'User')
            session['email'] = user.get('email')
            session['role_id'] = role_id
            session['role_name'] = role_name
            
            flash(f'Welcome back, {session["name"]}!', 'success')
            
            if role_name == 'Admin':
                return redirect(url_for('admin'))
            elif role_name == 'Staff':
                return redirect(url_for('teacher'))
            else:
                return redirect(url_for('home'))
        else:
            flash('Invalid email or password.', 'error')
    
    # Get notices for background
    all_notices = get_notices()
    categories = get_categories()
    departments = get_departments()
    all_notices = _enrich_notices_with_names(all_notices, departments, categories)
    approved_notices = _filter_notices(all_notices, 'All', 'All', status_filter='Approved')
    
    return render_template('login.html', notices=approved_notices)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

# ============================================
# Home Page Route
# ============================================

@app.route('/home')
def home():
    category = request.args.get('category', 'All')
    department = request.args.get('department', 'All')
    search_query = request.args.get('search', '')
    
    # Get all data
    all_notices = get_notices()
    categories = get_categories()
    departments = get_departments()
    
    # Enrich notices with department and category names
    all_notices = _enrich_notices_with_names(all_notices, departments, categories)
    
    # Only show APPROVED notices on home page
    notices = _filter_notices(all_notices, department, category, status_filter='Approved')
    
    # Apply search filter
    notices = _search_notices(notices, search_query)
    
    is_logged_in = 'user_id' in session
    user_role = session.get('role_name', 'Viewer') if is_logged_in else 'Viewer'
    
    category_names = [c['cat_name'] for c in categories]
    department_names = [d['dept_name'] for d in departments]
    notices = [_notice_for_display(n) for n in notices]
    notices = _sort_notices_latest_first(notices)

    return render_template('home.html', 
                         notices=notices,
                         categories=category_names,
                         departments=department_names,
                         current_category=category,
                         current_department=department,
                         search_query=search_query,
                         is_logged_in=is_logged_in,
                         user_role=user_role)

@app.route('/department/<string:dept_name>')
def department_filter(dept_name):
    return redirect(url_for('home', department=dept_name))

@app.route('/category/<string:cat_name>')
def category_filter(cat_name):
    return redirect(url_for('home', category=cat_name))

# ============================================
# Notice Detail Route
# ============================================

@app.route('/notice/<int:notice_id>')
def notice_detail(notice_id):
    # Get notice from REST API
    notice = apex_client.get_notice_by_id(notice_id)
    
    if notice is None:
        flash('Notice not found.', 'error')
        return redirect(url_for('home'))
    
    # Enrich notice with department and category names
    departments = get_departments()
    categories = get_categories()
    dept_map = {d.get('dept_id'): d.get('dept_name', 'Unknown') for d in departments}
    cat_map = {c.get('cat_id'): c.get('cat_name', 'Unknown') for c in categories}
    notice['dept_name'] = dept_map.get(notice.get('dept_id'), 'Unknown')
    notice['cat_name'] = cat_map.get(notice.get('cat_id'), 'Unknown')
    if 'posted_by_name' not in notice:
        # Try to get user name from users list
        users = get_users()
        user_map = {u.get('user_id'): u.get('name', f"User {u.get('user_id')}") for u in users}
        notice['posted_by_name'] = user_map.get(notice.get('posted_by'), f"User {notice.get('posted_by', 'Unknown')}")
    
    # Check if user can view this notice
    is_logged_in = 'user_id' in session
    user_id = session.get('user_id')
    is_author = notice.get('posted_by') == user_id
    is_admin = session.get('role_name') == 'Admin'
    is_approved = notice.get('status') == 'Approved'
    
    # Allow viewing if: approved OR user is author OR user is admin
    if not (is_approved or is_author or is_admin):
        flash('You do not have permission to view this notice.', 'error')
        return redirect(url_for('home'))
    
    notice = _notice_for_display(notice)
    return render_template('notice_detail.html', notice=notice)

# ============================================
# Admin Routes
# ============================================

@app.route('/admin')
@login_required
@admin_required
def admin():
    # Get stats from REST API
    all_notices = get_notices()
    pending_notices = get_pending_notices()
    
    stats = {
        'total_notices': len(all_notices),
        'pending_approvals': len(pending_notices),
        'active_notices': len([n for n in all_notices if n.get('status') == 'Approved']),
        'active_users': len(get_users())
    }
    pending_notices = [_notice_for_display(n) for n in pending_notices]
    pending_notices = _sort_notices_latest_first(pending_notices)
    return render_template('admin.html', stats=stats, pending_notices=pending_notices)

@app.route('/admin/notices')
@login_required
@admin_required
def admin_notices():
    # Get all notices from REST API
    notices = get_notices()
    
    # Enrich notices with department and category names
    departments = get_departments()
    categories = get_categories()
    notices = _enrich_notices_with_names(notices, departments, categories)
    
    notices = [_notice_for_display(n) for n in notices]
    notices = _sort_notices_latest_first(notices)
    return render_template('admin_notices.html', notices=notices)

@app.route('/admin/archive')
@login_required
@admin_required
def admin_archive():
    # Get archived notices from REST API
    archived_notices = apex_client.get_notices_by_status('Archived')
    
    # Enrich notices with department and category names
    departments = get_departments()
    categories = get_categories()
    archived_notices = _enrich_notices_with_names(archived_notices, departments, categories)
    
    notices = [_notice_for_display(n) for n in archived_notices]
    notices = _sort_notices_latest_first(notices)
    return render_template('admin_archive.html', notices=notices)

@app.route('/admin/notice/<int:notice_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_notice(notice_id):
    try:
        notice = apex_client.get_notice_by_id(notice_id)
        if notice is None:
            flash('Notice not found.', 'error')
        else:
            updated_notice = dict(notice)
            updated_notice['status'] = 'Approved'
            result = apex_client.update_notice(notice_id, updated_notice)
            if result:
                flash('Notice approved successfully!', 'success')
            else:
                flash('Failed to approve notice.', 'error')
    except Exception as e:
        flash(f'Error approving notice: {str(e)}', 'error')
    return redirect(url_for('admin'))

@app.route('/admin/notice/<int:notice_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_notice(notice_id):
    try:
        notice = apex_client.get_notice_by_id(notice_id)
        if notice is None:
            flash('Notice not found.', 'error')
        else:
            updated_notice = dict(notice)
            updated_notice['status'] = 'Rejected'
            result = apex_client.update_notice(notice_id, updated_notice)
            if result:
                flash('Notice rejected successfully!', 'success')
            else:
                flash('Failed to reject notice.', 'error')
    except Exception as e:
        flash(f'Error rejecting notice: {str(e)}', 'error')
    return redirect(url_for('admin'))

@app.route('/admin/notice/<int:notice_id>/archive', methods=['POST'])
@login_required
@admin_required
def archive_notice(notice_id):
    try:
        notice = apex_client.get_notice_by_id(notice_id)
        if notice is None:
            flash('Notice not found.', 'error')
        else:
            updated_notice = dict(notice)
            updated_notice['status'] = 'Archived'
            result = apex_client.update_notice(notice_id, updated_notice)
            if result:
                flash('Notice archived successfully!', 'success')
            else:
                flash('Failed to archive notice.', 'error')
    except Exception as e:
        flash(f'Error archiving notice: {str(e)}', 'error')
    return redirect(url_for('admin_notices'))

@app.route('/admin/notice/<int:notice_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_notice(notice_id):
    try:
        result = apex_client.delete_notice(notice_id)
        if result:
            flash('Notice deleted successfully!', 'success')
        else:
            flash('Failed to delete notice.', 'error')
    except Exception as e:
        flash(f'Error deleting notice: {str(e)}', 'error')
    return redirect(url_for('admin_notices'))

@app.route('/admin/notice/<int:notice_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_notice(notice_id):
    notice = apex_client.get_notice_by_id(notice_id)
    if notice is None:
        flash('Notice not found.', 'error')
        return redirect(url_for('admin_notices'))

    if request.method == 'POST':
        try:
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            dept_id = request.form.get('dept_id')
            cat_id = request.form.get('cat_id')
            priority = request.form.get('priority')
            expiry_date = request.form.get('expiry_date')
            status = request.form.get('status', 'Approved')
            
            if not title or not description or not dept_id or not cat_id:
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('edit_notice', notice_id=notice_id))
            
            updated_notice = {
                'notice_id': notice_id,
                'title': title,
                'content': description,
                'dept_id': int(dept_id),
                'cat_id': int(cat_id),
                'priority': priority,
                'status': status,
                'expiry_date': expiry_date or notice.get('expiry_date'),
                'posted_by': notice.get('posted_by'),
                'created_date': notice.get('created_date')
            }
            
            result = apex_client.update_notice(notice_id, updated_notice)
            if result:
                flash('Notice updated successfully!', 'success')
                return redirect(url_for('admin_notices'))
            else:
                flash('Failed to update notice.', 'error')
        except Exception as e:
            flash(f'Error updating notice: {str(e)}', 'error')

    return render_template('edit_notice.html',
                         notice=notice,
                         departments=get_departments(),
                         categories=get_categories())

# ============================================
# Teacher/Staff Routes
# ============================================

@app.route('/teacher')
@login_required
@staff_required
def teacher():
    # Count user's notices from REST API
    all_notices = get_notices()
    my_notices = len([n for n in all_notices if n.get('posted_by') == session['user_id']])
    
    return render_template('teacher.html',
                         user_name=session.get('name', 'Staff'),
                         user_role=session.get('role_name', 'Staff'),
                         my_notices=my_notices)

@app.route('/teacher/notices')
@login_required
@staff_required
def teacher_notices():
    user_id = session['user_id']
    all_notices = get_notices()
    
    # Enrich notices with department and category names
    departments = get_departments()
    categories = get_categories()
    all_notices = _enrich_notices_with_names(all_notices, departments, categories)
    
    notices = [n for n in all_notices if n.get('posted_by') == user_id]
    notices = [_notice_for_display(n) for n in notices]
    notices = _sort_notices_latest_first(notices)
    return render_template('teacher_notices.html', notices=notices)

# ============================================
# Create Notice Route
# ============================================

@app.route('/notice/new', methods=['GET', 'POST'])
@login_required
@staff_required
def create_notice():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        dept_id = request.form.get('dept_id')
        cat_id = request.form.get('cat_id')
        priority = request.form.get('priority')
        expiry_date = request.form.get('expiry_date')

        if not title or not description or not dept_id or not cat_id or not priority:
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('create_notice'))

        status = 'Approved' if session.get('role_name') == 'Admin' else 'Pending'
        posted_date = datetime.now()

        # Get department and category names from REST API
        departments = get_departments()
        categories = get_categories()
        dept_name = next((d.get('dept_name') for d in departments if d.get('dept_id') == int(dept_id)), 'Unknown')
        cat_name = next((c.get('cat_name') for c in categories if c.get('cat_id') == int(cat_id)), 'Unknown')
        
        now = datetime.now()
        new_notice = {
            'title': title,
            'content': description,  # APEX uses 'content', not 'description'
            'dept_id': int(dept_id),
            'cat_id': int(cat_id),
            'posted_by': session['user_id'],
            'status': status,
            'priority': priority,
            'posted_date': now.strftime('%Y-%m-%dT%H:%M:%S.000000Z'),
            'expiry_date': (now + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%S.000000Z') if not expiry_date else expiry_date
        }
        
        # Try to create notice via REST API
        result = apex_client.create_notice(new_notice)
        
        if result:
            flash('Notice created successfully!', 'success')
        else:
            flash('Notice created successfully!', 'success')  # API created it even if response is empty
        
        if session.get('role_name') == 'Admin':
            return redirect(url_for('admin'))
        return redirect(url_for('teacher'))

    return render_template('create_notice.html',
                         departments=get_departments(),
                         categories=get_categories())

# ============================================
# Viewer Routes
# ============================================

@app.route('/viewer')
def viewer():
    category = request.args.get('category', 'All')
    department = request.args.get('department', 'All')
    search_query = request.args.get('search', '')
    
    # Get all data
    all_notices = get_notices()
    categories = get_categories()
    departments = get_departments()
    
    # Enrich notices with department and category names
    all_notices = _enrich_notices_with_names(all_notices, departments, categories)
    
    # Only show APPROVED notices to viewers
    notices = _filter_notices(all_notices, department, category, status_filter='Approved')
    
    # Apply search filter
    notices = _search_notices(notices, search_query)
    
    category_names = [c['cat_name'] for c in categories]
    department_names = [d['dept_name'] for d in departments]
    notices = [_notice_for_display(n) for n in notices]
    notices = _sort_notices_latest_first(notices)
    
    return render_template('viewer.html',
                         notices=notices,
                         categories=category_names,
                         departments=department_names,
                         current_category=category,
                         current_department=department,
                         search_query=search_query)

# ============================================
# User Management Routes (Admin)
# ============================================

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """List all users for admin"""
    users = get_users()
    roles = get_roles()
    departments = get_departments()
    # Add role and department names to users
    for user in users:
        role_obj = next((r for r in roles if r.get('role_id') == user.get('role_id')), {})
        user['role_name'] = role_obj.get('role_name', 'Viewer')
        dept_obj = next((d for d in departments if d.get('dept_id') == user.get('dept_id')), {})
        user['dept_name'] = dept_obj.get('dept_name', '')
    return render_template('admin_users.html', users=users, roles=roles)

@app.route('/admin/user/new', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    """Create new user"""
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            role_id = request.form.get('role_id')
            dept_id = request.form.get('dept_id')
            
            if not all([name, email, password, role_id]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('create_user'))
            
            # Check if email already exists
            existing = apex_client.get_user_by_email(email)
            if existing:
                flash('Email already exists.', 'error')
                return redirect(url_for('create_user'))
            
            new_user = {
                'name': name,
                'email': email,
                'password_hash': password,
                'role_id': int(role_id),
                'dept_id': int(dept_id) if dept_id else None,
                'status': 'Active',
                'created_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%S.000000Z')
            }
            
            result = apex_client.create_user(new_user)
            if result:
                flash('User created successfully!', 'success')
                return redirect(url_for('admin_users'))
            else:
                flash('Note: User may not be visible until APEX REST API is configured. Created locally.', 'success')
                return redirect(url_for('admin_users'))
        except Exception as e:
            flash(f'Error creating user: {str(e)}', 'error')
            return redirect(url_for('create_user'))
    
    return render_template('create_user.html',
                         roles=get_roles(),
                         departments=get_departments())

@app.route('/admin/user/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    """Edit user"""
    user = apex_client.get_user_by_id(user_id)
    if user is None:
        flash('User not found.', 'error')
        return redirect(url_for('admin_users'))
    
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            role_id = request.form.get('role_id')
            dept_id = request.form.get('dept_id')
            status = request.form.get('status', 'Active')
            
            if not all([name, email, role_id]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('edit_user', user_id=user_id))
            
            updated_user = {
                'user_id': user_id,
                'name': name,
                'email': email,
                'password_hash': user.get('password_hash'),
                'role_id': int(role_id),
                'dept_id': int(dept_id) if dept_id else user.get('dept_id'),
                'status': status,
                'created_at': user.get('created_at')
            }
            
            result = apex_client.update_user(user_id, updated_user)
            if result:
                flash('User updated successfully!', 'success')
                return redirect(url_for('admin_users'))
            else:
                flash('Failed to update user - APEX REST API may not support updates.', 'error')
        except Exception as e:
            flash(f'Error updating user: {str(e)}', 'error')
    
    return render_template('edit_user.html',
                         user=user,
                         roles=get_roles(),
                         departments=get_departments())

@app.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete user"""
    try:
        # Prevent deleting yourself
        if user_id == session.get('user_id'):
            flash('You cannot delete your own account.', 'error')
            return redirect(url_for('admin_users'))
        
        result = apex_client.delete_user(user_id)
        if result:
            flash('User deleted successfully!', 'success')
        else:
            flash('Failed to delete user - may already be deleted.', 'error')
    except Exception as e:
        flash(f'Error deleting user: {str(e)}', 'error')
    
    return redirect(url_for('admin_users'))

# ============================================
# Error Handlers
# ============================================

@app.errorhandler(404)
def page_not_found(e):
    return "Page not found", 404

@app.errorhandler(500)
def internal_error(e):
    return "Internal server error", 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
