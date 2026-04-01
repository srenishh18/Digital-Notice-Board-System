# College Notice Board - Flask + Oracle APEX

A modern Flask-based notice management system that integrates directly with **Oracle APEX REST APIs** for real-time data synchronization.

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Virtual Environment (`.venv`)
- Flask 3.0+
- Requests library

### Installation

1. **Activate Virtual Environment**
```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Run Application**
```bash
python app.py
```

4. **Visit Application**
```
http://127.0.0.1:5000
```

---

## 📁 Project Structure

```
Database project/
├── app.py                          # Main Flask application (460 lines)
├── services.py                     # APEX REST API client wrapper  
├── config.py                       # Configuration & credentials
├── requirements.txt                # Python dependencies
├── .gitignore                      # Git ignore rules
└── 
├── static/                         # Static files
│   ├── css/
│   │   ├── home.css
│   │   ├── login.css
│   │   └── role.css
│   ├── js/
│   │   ├── home.js
│   │   └── role.js
│   └── uploads/                    # User file uploads
│
└── templates/                      # HTML pages
    ├── login.html                  # Authentication
    ├── home.html                   # Public notice board
    ├── notice_detail.html          # Notice details
    ├── admin.html                  # Admin dashboard
    ├── admin_notices.html          # Manage notices
    ├── admin_archive.html          # Archived notices
    ├── teacher.html                # Staff dashboard
    ├── teacher_notices.html        # Staff notices
    ├── create_notice.html          # Create/edit notice
    ├── edit_notice.html            # Edit notice
    └── viewer.html                 # Viewer dashboard
```

---

## ✨ Features

| Feature | Status | Details |
|---------|--------|---------|
| **Real-time Sync** | ✅ | Syncs with Oracle APEX database |
| **User Authentication** | ✅ | Login with APEX users |
| **Role-Based Access** | ✅ | Admin, Staff, Viewer roles |
| **Notice Management** | ✅ | Create, read, view notices |
| **Filtering** | ✅ | Filter by department/category |
| **File Upload** | ✅ | Attach files to notices |
| **Admin Dashboard** | ✅ | View statistics & approvals |
| **Responsive Design** | ✅ | Works on desktop & mobile |

---

## 🗄️ Database Integration

### Oracle APEX REST Endpoints

```
ROLES:        https://oracleapex.com/ords/batman007/roles/
DEPARTMENTS:  https://oracleapex.com/ords/batman007/departments/
CATEGORIES:   https://oracleapex.com/ords/batman007/categories/
USERS:        https://oracleapex.com/ords/batman007/users/
NOTICES:      https://oracleapex.com/ords/batman007/notices/
```

### Available Data

```
✅ Roles:        3 (Admin, Staff, Viewer)
✅ Departments:  8 (CSE, ECE, MECH, CIVIL + more)
✅ Categories:   6 (Exam, Event, Circular, Placement, Holiday, Achievements)
✅ Users:       12 (Admin, Staff, Student accounts)
✅ Notices:    25+ (Real notices from APEX)
```

---

## 🔐 Demo Credentials

**Workspace**: `BATMAN007`  
**APEX URL**: https://apex.oracle.com

### Admin Accounts
```
Email: rajesh.admin@college.edu
Pass:  password123
```

### Staff Accounts
```
Email: priya.staff@college.edu
Pass:  password123
```

### Student Accounts
```
Email: rahul.student@college.edu
Pass:  password123
```

---

## 🛣️ Application Routes

### Public Routes
- `GET /` → Redirect to home
- `GET /home` → Notice board
- `GET /login` → Login page
- `GET /notice/<id>` → Notice details
- `POST /login` → Authenticate user

### Admin Routes (Protected)
- `GET /admin` → Dashboard
- `GET /admin/notices` → Manage notices
- `GET /admin/archive` → Archived notices
- `POST /admin/notice/<id>/approve` → Approve notice
- `POST /admin/notice/<id>/reject` → Reject notice

### Staff Routes (Protected)
- `GET /teacher` → Staff dashboard
- `GET /teacher/notices` → My notices
- `GET /notice/new` → Create notice
- `POST /notice/new` → Submit notice
- `GET /admin/notice/<id>/edit` → Edit notice

---

## 📊 Technical Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python Flask 3.0 |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Database** | Oracle APEX (REST API) |
| **HTTP Client** | Requests 2.31 |
| **UI Framework** | Bootstrap (CSS) |

---

## ⚙️ Configuration

Edit `config.py` to change APEX credentials:

```python
APEX_BASE_URL = "https://oracleapex.com/ords/batman007"
APEX_USERNAME = "24AD088@KPRIET.AC.IN"
APEX_PASSWORD = "batman18"
```

---

## 🔧 File Descriptions

### `app.py` (Main Application)
- Flask app initialization
- All 20+ routes
- Authentication & authorization
- File upload handling
- Session management

### `services.py` (API Client)
- `ApexRestClient` class
- Methods for all 5 tables
- Data fetching & filtering
- Error handling

### `config.py` (Configuration)
- APEX REST endpoints
- Credentials
- HTTP headers

---

## 📝 Usage Example

```python
# In app.py, using the REST client:

from services import apex_client

# Get all departments
departments = apex_client.get_all_departments()

# Get notices by status
approved = apex_client.get_notices_by_status('Approved')

# Authenticate user
user = apex_client.authenticate_user('email@college.edu', 'password')
```

---

## ⚠️ Important Notes

### Development Only
- Uses Flask development server
- For production, use Gunicorn/uWSGI

### Security
- Credentials in `config.py` (use env vars in production)
- No password hashing in demo
- HTTPS only in production

### Write Operations
- Currently read-only via REST
- To enable creates/updates, configure APEX REST handlers

---

## 🚀 Deployment Checklist

- [ ] Update credentials in `config.py`
- [ ] Use environment variables for secrets
- [ ] Implement password hashing
- [ ] Add HTTPS/SSL
- [ ] Set up logging
- [ ] Configure production server (Gunicorn)
- [ ] Add database backup strategy
- [ ] Test on production APEX instance

---

## 📚 References

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Oracle APEX REST API](https://apex.oracle.com/)
- [Requests Library](https://docs.python-requests.org/)

---

## 👨‍💻 Author & Support

Created for College Management System  
**APEX Workspace**: BATMAN007

For issues, check APEX workspace at:  
https://apex.oracle.com/r/batman007

---

**Last Updated**: February 14, 2026
