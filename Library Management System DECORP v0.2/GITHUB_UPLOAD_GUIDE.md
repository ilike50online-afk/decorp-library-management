# GitHub Upload Guide for DECORP Library Management System

## 📋 Prerequisites
- GitHub account
- Web browser
- Your project files ready

## 🚀 Upload Methods

### Method 1: GitHub Web Interface (Recommended)

1. **Create Repository**
   - Go to https://github.com
   - Click "+" → "New repository"
   - Repository name: `decorp-library-management`
   - Description: "DECORP Library Management System with book tracking, member management, and activity logging"
   - Choose Public or Private
   - Click "Create repository"

2. **Upload Files**
   - Click "uploading an existing file" link
   - Or drag and drop files from your computer
   - Upload these files in this order:

### 📁 Required Files Structure:
```
decorp-library-management/
├── app.py                    # Main Flask application
├── library.db                 # SQLite database (optional - can be regenerated)
├── requirements.txt            # Python dependencies
├── templates/
│   ├── index.html            # Main library page
│   ├── members.html          # Member management page
│   └── member_detail.html    # Member details page
├── static/                     # Static assets folder (create if needed)
│   └── decorplogo.webp    # DECORP logo (if available)
└── README.md                   # Project documentation
```

3. **Upload Order** (upload in this sequence):
   1. `requirements.txt`
   2. `app.py`
   3. `README.md`
   4. `templates/index.html`
   5. `templates/members.html`
   6. `templates/member_detail.html`
   7. `static/` folder (if exists)
   8. Any other files

### Method 2: GitHub Desktop App

1. **Download GitHub Desktop**
   - From https://desktop.github.com/

2. **Clone/Create Repository**
   - File → "New repository" or "Add local repository"
   - Name: `decorp-library-management`

3. **Add Files**
   - Drag your project folder to GitHub Desktop
   - Or File → "Add local repository"

4. **Commit & Push**
   - Write commit message: "Initial commit - DECORP Library Management System"
   - Click "Publish repository"

### Method 3: Command Line (If Git Available)

```bash
# Initialize repository
git init

# Add all files
git add .

# First commit
git commit -m "Initial commit - DECORP Library Management System"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/decorp-library-management.git

# Push to GitHub
git push -u origin main
```

## 📝 Repository Description Template

```
# DECORP Library Management System v0.2

A comprehensive library management system for Dagupan Electric Corporation (DECORP) featuring:

## 🎯 Features
- **Book Management**: Add, edit, delete, search books
- **Member Management**: Register, edit, delete, search members
- **Borrowing System**: Check-in/check-out with due date tracking
- **Activity Logging**: Persistent server-side activity logs
- **Search & Filter**: Real-time search for books and members
- **Letter Navigation**: Quick member navigation shortcuts
- **Modern UI**: Professional design with notifications

## 🛠️ Technology Stack
- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Architecture**: RESTful API design

## 📁 Project Structure
- `app.py`: Main Flask application with API endpoints
- `templates/`: HTML templates for web interface
- `library.db`: SQLite database (auto-generated)
- `requirements.txt`: Python dependencies

## 🚀 Getting Started
1. Ensure Python 3.7+ is installed
2. Install dependencies: `pip install -r requirements.txt`
3. Run application: `python app.py`
4. Access at: http://localhost:5000

## 📊 Database Schema
- **Books**: shelf_number, rack_number, book_number, title, author, category, quantity, status, borrower, dates
- **Members**: id (primary key), member_id (editable), name, email, phone, address, registration_date
- **Activity Logs**: action, message, log_class, timestamp
- **Borrowing History**: Complete audit trail of all book transactions

## 🔧 Configuration
- **Port**: 5000 (configurable)
- **Debug Mode**: Enabled for development
- **Database**: SQLite with foreign key relationships
```

## ⭐ Features Highlight

### 🔍 Smart Search
- Real-time member search by name, ID, email, phone, address
- Book filtering by category, status, search terms
- API-powered search with fallback to client-side

### ✏️ Enhanced Editing
- Dual-key system: permanent `id` + editable `member_id`
- Professional modal forms with validation
- Real-time updates with success notifications

### 📊 Activity Tracking
- Server-side persistent activity logs
- Complete borrowing history
- Integration with notification system

### 🎨 User Interface
- Modern, responsive design
- Letter shortcuts for quick navigation
- Professional notification system
- Consistent DECORP branding

## 🤝 Contributing
1. Fork the repository
2. Create feature branch
3. Make your changes
4. Submit pull request

## 📄 License
This project is developed for Dagupan Electric Corporation (DECORP) internal use.

---

**Note**: This system was designed specifically for DECORP's library management needs with focus on usability, data integrity, and professional appearance.
```

## 🔐 Security Notes

- **Database**: SQLite with parameterized queries
- **Input Validation**: Server-side validation for all forms
- **XSS Protection**: Proper output encoding
- **CSRF Protection**: Flask-WTF recommended for production

## 📞 Support

For issues or questions regarding this DECORP Library Management System, please contact the development team or submit issues in the GitHub repository.

---

**Last Updated**: May 2026
**Version**: 0.2
**Developer**: DECORP IT Team
