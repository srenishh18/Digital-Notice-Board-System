# Digital Notice Board System

**A role-based Flask web application for colleges to create, manage, and publish notices with real-time Oracle APEX integration.**

---

## 🎯 Overview

The Digital Notice Board System is a modern web platform designed to streamline notice management and communication within educational institutions. It replaces traditional paper-based systems with an intuitive, centralized digital solution that enables seamless information dissemination across departments.

### 📋 Purpose
Provide efficient digital communication infrastructure for colleges while maintaining strict role-based access control and notice workflow management.

---

## ✨ Key Features

### Authentication & Access Control
- ✅ Secure email/password login integrated with Oracle APEX REST API
- ✅ Three role levels: Admin, Staff, and Viewer (Student)
- ✅ Session-based authentication with role-based route protection
- ✅ Auto-login redirect based on user role

### Notice Management
- ✅ Create, read, update, and delete notices with titles, content, and metadata
- ✅ Department and category classification
- ✅ Status workflow: Pending → Approved/Rejected → Archived
- ✅ Priority levels and 7-day expiry date management
- ✅ Full-text search across notice titles and content
- ✅ Advanced filtering by department, category, and search query
- ✅ File attachment support

### Admin Dashboard
- ✅ Real-time statistics (total notices, pending approvals, active notices, user count)
- ✅ Notice moderation interface (approve/reject/archive/delete)
- ✅ Complete user management (CRUD operations) with role/department assignment
- ✅ Notice editing and status modification tools
- ✅ Archive management for historical notices

### Staff Portal
- ✅ Submit notices for admin approval (auto-approved if admin)
- ✅ View and manage personal published notices
- ✅ Access all departments and categories for notice creation
- ✅ Personal notice statistics dashboard

### Public Viewer Interface
- ✅ Display only approved notices on public board
- ✅ Advanced filtering and full-text search
- ✅ Notice detail pages with author, date, and metadata
- ✅ Responsive design for desktop and mobile devices

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.7+, Flask 3.0+, Werkzeug 3.0.1 |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap |
| **API Client** | Requests 2.31 (REST) |
| **Database** | Oracle APEX REST APIs |
| **Environment** | Python Virtual Environment (.venv) |

---

## 📁 Project Structure

```
Digital-Notice-Board-System/
├── app.py                    # Main Flask application
├── services.py               # APEX REST API client wrapper
├── config.py                 # Configuration (hidden via .gitignore)
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
├── LICENSE                  # MIT License
│
├── static/                  # Static assets
│   ├── css/
│   │   └── style.css        # Tailwind + custom styling
│   ├── js/
│   │   └── script.js        # Client-side functionality
│   └── uploads/             # File upload directory
│
├── templates/               # HTML Jinja2 templates
│   ├── base.html            # Base layout
│   ├── login.html           # Authentication page
│   ├── home.html            # Public notice board
│   ├── viewer.html          # Viewer dashboard
│   ├── notice_detail.html   # Notice detail page
│   ├── admin.html           # Admin dashboard
│   ├── admin_notices.html   # Admin notice management
│   ├── admin_archive.html   # Notice archive
│   ├── admin_users.html     # User management
│   ├── create_user.html     # User creation form
│   ├── edit_user.html       # User edit form
│   ├── teacher.html         # Staff dashboard
│   ├── teacher_notices.html # Staff notices list
│   ├── create_notice.html   # Notice creation form
│   └── edit_notice.html     # Notice edit form
│
└── README.md               # This file
```

---

## 🚀 Quick Start

### Prerequisites
```
Python 3.7+
Git
pip (Python package manager)
```

### Installation & Setup

1. **Clone Repository**
```bash
git clone https://github.com/yourusername/Digital-Notice-Board-System.git
cd Digital-Notice-Board-System
```

2. **Create & Activate Virtual Environment**
```bash
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Application**
Update `config.py` with your settings:
```python
# config.py
DEBUG = True
SECRET_KEY = 'your-secret-key-here'
UPLOAD_FOLDER = 'static/uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024
```

5. **Run Application**
```bash
python app.py
```

6. **Access Application**
Open browser: `http://127.0.0.1:5000`

---

## 🔐 Demo Credentials

```
Admin Account:
  Email: rajesh.admin@college.edu
  Password: password123

Staff Account:
  Email: priya.staff@college.edu
  Password: password123

Student/Viewer:
  Access as Guest on Home page
```

---

## 🔄 Main Routes

### Public Routes
```
GET  /                    Redirect to home
GET  /home                Public notice board
GET  /login               Login page
POST /login               Process login
GET  /logout              Logout
GET  /notice/<id>         Notice detail
GET  /viewer              Viewer dashboard
```

### Admin Routes (Protected)
```
GET  /admin                    Admin dashboard
GET  /admin/notices            All notices
GET  /admin/archive            Archived notices
POST /admin/notice/<id>/approve Approve notice
POST /admin/notice/<id>/reject  Reject notice
POST /admin/notice/<id>/archive Archive notice
POST /admin/notice/<id>/delete  Delete notice
GET/POST /admin/notice/<id>/edit Edit notice
GET  /admin/users             User management
GET/POST /admin/user/new      Create user
GET/POST /admin/user/<id>/edit Edit user
POST /admin/user/<id>/delete  Delete user
```

### Staff Routes (Protected)
```
GET  /teacher              Staff dashboard
GET  /teacher/notices      Staff's notices
GET/POST /notice/new       Create notice
```

---

## 🛡️ Security Features

- ✅ Session-based authentication
- ✅ Role-based access control decorators
- ✅ Password verification system
- ✅ CSRF protection (Flask default)
- ✅ SQL injection prevention
- ✅ Secure session management
- ✅ Secrets excluded from git (.gitignore)

### 🚨 Production Deployment Checklist

```
CRITICAL - Before Going Live:

✓ Move secrets to environment variables (.env file)
✓ Generate strong SECRET_KEY
✓ Implement password hashing (bcrypt)
✓ Enable HTTPS/SSL certificates
✓ Use production WSGI server (Gunicorn, uWSGI)
✓ Implement rate limiting
✓ Add request validation & sanitization
✓ Set up comprehensive logging
✓ Configure database connection pooling
✓ Run security audit & penetration testing
✓ Set up monitoring & alerts
✓ Configure automated backups
✓ Document deployment procedure
```

---

## 🔧 Core Functions

### Data Processing
```python
_ensure_datetime(value, fmt)           # Convert strings to datetime
_notice_for_display(notice)            # Format for templates
_enrich_notices_with_names(...)        # Add metadata names
_filter_notices(...)                   # Filter by criteria
_sort_notices_latest_first(...)        # Sort descending
_search_notices(query, notices)        # Full-text search
```

### Decorators
```python
@login_required                        # Require authenticated user
@admin_required                        # Require admin role
@staff_required                        # Require staff or admin
```

---

## 📊 Architecture

### Three-Tier Design
```
┌─────────────────┐
│   Frontend      │  HTML5, CSS3, JavaScript
│   (Templates)   │  Bootstrap responsive UI
└────────┬────────┘
         │
┌────────▼──────────┐
│   Flask Routes    │  Business logic, routing
│   & Decorators    │  Session management
└────────┬──────────┘
         │
┌────────▼──────────┐
│  Service Layer    │  REST API client
│  (services.py)    │  Data transformation
└────────┬──────────┘
         │
         └───────────► Oracle APEX REST API
```

---

## 🐛 Troubleshooting

### Login Issues
- Verify APEX REST API is reachable
- Check credentials in `config.py`
- Ensure user exists in APEX database

### Notices Not Displaying
- Verify backend API endpoints
- Check notice status is 'Approved'
- Ensure departments/categories populated

### File Upload Errors
- Verify `static/uploads/` exists
- Check Flask has write permissions
- Verify file size < 16MB limit

### Virtual Environment Issues
```bash
# Deactivate current environment
deactivate

# Remove and recreate venv
rm -r .venv  # or rmdir /s .venv on Windows
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate      # macOS/Linux
pip install -r requirements.txt
```

---

## 📈 Performance Tips

- Enable caching for static files
- Use pagination for large datasets
- Optimize APEX API queries
- Compress CSS/JS assets
- Enable browser caching headers
- Consider CDN for static files (production)
- Implement database connection pooling
- Enable query result caching

---

## 🤝 Contributing

Contributions are welcome! Follow these steps:

1. Fork the repository
2. Create feature branch
   ```bash
   git checkout -b feature/AmazingFeature
   ```
3. Make changes and commit
   ```bash
   git commit -m 'Add AmazingFeature'
   ```
4. Push to branch
   ```bash
   git push origin feature/AmazingFeature
   ```
5. Open Pull Request

### Contribution Guidelines
- Follow PEP 8 style guide
- Add comments for complex logic
- Update README for new features
- Test before submitting PR
- Keep commits focused and meaningful

---

## 📝 License

This project is licensed under the **MIT License** - see [LICENSE](LICENSE) file for details.

MIT License grants:
- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use
- ❌ Liability
- ❌ Warranty

---

## 👨‍💼 About

**Project:** Digital Notice Board System  
**Version:** 1.0.0  
**Status:** Active Development ✅  
**Last Updated:** April 2026

---

## 📞 Support

- 🐛 **Report Bugs:** [GitHub Issues](https://github.com/yourusername/Digital-Notice-Board-System/issues)
- 💬 **Discussions:** [GitHub Discussions](https://github.com/yourusername/Digital-Notice-Board-System/discussions)
- 📧 **Email:** your-email@college.edu

---

## 🔗 Useful Links

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Python Requests](https://requests.readthedocs.io/)
- [Bootstrap Docs](https://getbootstrap.com/)
- [Git Tutorials](https://git-scm.com/doc)
- [Oracle APEX](https://oracle.com/apex)

---

## 🎓 Learning Resources

- **Flask Web Development** - Miguel Grinberg
- **Python REST APIs** - Build Modern Web Services
- **Web Security Academy** - OWASP
- **Database Design** - Fundamentals

---

**⭐ If you found this helpful, please star the repository!**

