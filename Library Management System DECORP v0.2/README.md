# DECORP Library Management System

A simple library management system built with Python and SQLite database, designed for Dagupan Electric Corporation (DECORP).

## Features

- **Book Management**: Add and delete books
- **Search & Filter**: Search books by title, author, or book number; filter by status or category
- **Checkout/Check-in**: Manage book borrowing with due dates
- **Overdue Tracking**: View overdue books and calculate overdue days
- **Reports**: Generate library statistics
- **SQLite Database**: Lightweight, file-based database storage

## Requirements

- Python 3.6 or higher
- tkinter (usually comes pre-installed with Python)
- sqlite3 (usually comes pre-installed with Python)

## Installation

1. Ensure Python is installed on your system
2. Download or clone this repository
3. Navigate to the project directory

## Usage

1. Run the application:
   ```bash
   python library_management_system.py
   ```

2. The application will create a SQLite database file (`library.db`) automatically if it doesn't exist

3. Use the interface to:
   - Add new books using the left panel
   - Search and filter books using the right panel
   - View all books in the inventory table
   - Manage book checkout/check-in operations
   - View overdue books and generate reports

## Database Schema

The `books` table contains the following fields:
- `id`: Primary key (auto-increment)
- `shelf_number`: Shelf location
- `rack_number`: Rack location  
- `book_number`: Unique book identifier
- `title`: Book title
- `author`: Book author
- `category`: Book category
- `status`: Book status (Available/Borrowed)
- `borrower`: Name of borrower (if borrowed)
- `date_borrowed`: Date when book was borrowed
- `due_date`: Due date for return
- `date_added`: Date when book was added to system

## Sample Data

The application comes with two sample books pre-loaded to demonstrate functionality.

## File Structure

```
Library Management System DECORP v0.2/
├── library_management_system.py  # Main application file
├── library.db                    # SQLite database (created automatically)
└── README.md                     # This file
```

## Notes

- The database file (`library.db`) will be created in the same directory as the application
- Book numbers must be unique
- Default loan period is 14 days
- All data is stored locally in the SQLite database
