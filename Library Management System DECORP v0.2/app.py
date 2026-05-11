from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
from datetime import datetime, timedelta
import os

app = Flask(__name__)

# Database initialization
def init_database():
    """Initialize SQLite database and create books table if not exists"""
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shelf_number TEXT,
            rack_number TEXT,
            book_number TEXT UNIQUE,
            title TEXT,
            author TEXT,
            category TEXT,
            quantity INTEGER DEFAULT 1,
            status TEXT DEFAULT 'Available',
            borrower TEXT,
            member_id INTEGER,
            date_borrowed TEXT,
            due_date TEXT,
            date_added TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create members table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id TEXT UNIQUE,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT,
            registration_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create borrowing_history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS borrowing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_number TEXT,
            title TEXT,
            author TEXT,
            member_id TEXT,
            member_name TEXT,
            action TEXT,
            action_date TEXT,
            due_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create activity_logs table for persistent logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT,
            message TEXT,
            log_class TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Add member_id column if it doesn't exist (for existing databases)
    cursor.execute("PRAGMA table_info(books)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'member_id' not in columns:
        cursor.execute("ALTER TABLE books ADD COLUMN member_id INTEGER")
    
    # Add quantity column if it doesn't exist (for existing databases)
    if 'quantity' not in columns:
        cursor.execute("ALTER TABLE books ADD COLUMN quantity INTEGER DEFAULT 1")
    
    # Insert sample data if tables are empty
    cursor.execute("SELECT COUNT(*) FROM books")
    if cursor.fetchone()[0] == 0:
        sample_books = [
            ('A1', 'R1', 'B001', 'Jellyde', 'Oller', 'Fiction', 2, 'Available', None, None, '', '', datetime.now().strftime('%Y-%m-%d')),
            ('A2', 'R1', 'B002', 'Jellyde', 'Oller', 'Fiction', 1, 'Available', None, None, '', '', datetime.now().strftime('%Y-%m-%d'))
        ]
        cursor.executemany('''
            INSERT INTO books (shelf_number, rack_number, book_number, title, author, category, quantity, status, borrower, member_id, date_borrowed, due_date, date_added)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_books)
    
    cursor.execute("SELECT COUNT(*) FROM members")
    if cursor.fetchone()[0] == 0:
        sample_members = [
            ('MEM001', 'Juan Dela Cruz', 'juan.delacruz@decorp.com', '09123456789', 'Dagupan City, Pangasinan'),
            ('MEM002', 'Maria Santos', 'maria.santos@decorp.com', '09198765432', 'Dagupan City, Pangasinan'),
            ('MEM003', 'Jose Reyes', 'jose.reyes@decorp.com', '09187654321', 'Dagupan City, Pangasinan')
        ]
        cursor.executemany('''
            INSERT INTO members (member_id, name, email, phone, address)
            VALUES (?, ?, ?, ?, ?)
        ''', sample_members)
    
    conn.commit()
    conn.close()

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('library.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/members')
def members_page():
    """Members management page"""
    return render_template('members.html')

@app.route('/members/<member_id>')
def member_detail_page(member_id):
    """Member detail page with borrowing history"""
    return render_template('member_detail.html', member_id=member_id)

@app.route('/api/books')
def get_books():
    """Get all books with optional search and filter"""
    search_term = request.args.get('search', '')
    filter_by = request.args.get('filter', 'All')
    
    conn = get_db_connection()
    
    # Build query
    query = "SELECT * FROM books WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (title LIKE ? OR author LIKE ? OR book_number LIKE ?)"
        params.extend([f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'])
    
    if filter_by != "All":
        if filter_by in ["Available", "Borrowed"]:
            query += " AND status = ?"
            params.append(filter_by)
        else:
            query += " AND category = ?"
            params.append(filter_by)
    
    query += " ORDER BY date_added DESC"
    
    books = conn.execute(query, params).fetchall()
    conn.close()
    
    # Convert to list of dictionaries
    books_list = [dict(book) for book in books]
    
    return jsonify(books_list)

@app.route('/api/books', methods=['POST'])
def add_book():
    """Add a new book with quantity support"""
    try:
        data = request.get_json()
        
        shelf = data.get('shelf_number')
        rack = data.get('rack_number')
        base_book_number = data.get('book_number')
        title = data.get('title')
        author = data.get('author')
        category = data.get('category')
        quantity = data.get('quantity', 1)
        
        if not all([shelf, rack, base_book_number, title, author]):
            return jsonify({'error': 'Please fill in all required fields'}), 400
        
        # Ensure quantity is a positive integer
        try:
            quantity = int(quantity)
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be a positive number'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Quantity must be a valid number'}), 400
        
        conn = get_db_connection()
        
        # Check if base book number already exists
        existing_book = conn.execute("SELECT * FROM books WHERE book_number = ?", (base_book_number,)).fetchone()
        if existing_book:
            conn.close()
            return jsonify({'error': 'Book number already exists!'}), 400
        
        # Create multiple book entries with sequential numbers
        created_books = []
        for i in range(quantity):
            if quantity == 1:
                book_number = base_book_number
            else:
                book_number = f"{base_book_number}-{i+1:02d}"
            
            # Check if this sequential number already exists
            existing = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
            if existing:
                conn.close()
                return jsonify({'error': f'Book number {book_number} already exists!'}), 400
            
            conn.execute('''
                INSERT INTO books (shelf_number, rack_number, book_number, title, author, category, quantity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (shelf, rack, book_number, title, author, category, quantity))
            created_books.append(book_number)
        
        conn.commit()
        conn.close()
        
        if quantity == 1:
            message = f'Book {base_book_number} added successfully!'
        else:
            message = f'{quantity} books added successfully! Numbers: {", ".join(created_books)}'
        
        return jsonify({
            'success': True, 
            'message': message, 
            'title': title, 
            'base_book_number': base_book_number,
            'quantity': quantity,
            'created_books': created_books
        })
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Book number already exists!'}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to add book: {str(e)}'}), 500

@app.route('/api/books/batch-delete', methods=['POST'])
def batch_delete_books():
    """Delete multiple books at once"""
    try:
        data = request.get_json()
        book_numbers = data.get('book_numbers', [])
        
        if not book_numbers:
            return jsonify({'error': 'No books selected for deletion'}), 400
        
        if not isinstance(book_numbers, list):
            return jsonify({'error': 'Invalid book numbers format'}), 400
        
        conn = get_db_connection()
        
        # Check which books exist before deletion
        deleted_books = []
        not_found_books = []
        
        for book_number in book_numbers:
            book = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
            if book:
                conn.execute("DELETE FROM books WHERE book_number = ?", (book_number,))
                deleted_books.append(book_number)
            else:
                not_found_books.append(book_number)
        
        conn.commit()
        conn.close()
        
        if deleted_books:
            message = f'Successfully deleted {len(deleted_books)} book(s): {", ".join(deleted_books)}'
            if not_found_books:
                message += f'. {len(not_found_books)} book(s) not found: {", ".join(not_found_books)}'
        else:
            return jsonify({'error': 'No books found to delete'}), 404
        
        return jsonify({
            'success': True, 
            'message': message, 
            'deleted_books': deleted_books,
            'not_found_books': not_found_books
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to delete books: {str(e)}'}), 500

@app.route('/api/books/<book_number>')
def get_book(book_number):
    """Get a single book"""
    try:
        conn = get_db_connection()
        book = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
        conn.close()
        
        if not book:
            return jsonify({'error': 'Book not found!'}), 404
        
        return jsonify(dict(book))
        
    except Exception as e:
        return jsonify({'error': f'Failed to get book: {str(e)}'}), 500

@app.route('/api/books/<book_number>', methods=['PUT'])
def update_book(book_number):
    """Update a book"""
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        
        # Check if book exists
        book = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
        if not book:
            conn.close()
            return jsonify({'error': 'Book not found!'}), 404
        
        # Update book
        conn.execute('''
            UPDATE books 
            SET shelf_number = ?, rack_number = ?, title = ?, author = ?, category = ?, quantity = ?
            WHERE book_number = ?
        ''', (data['shelf_number'], data['rack_number'], data['title'], data['author'], data['category'], data['quantity'], book_number))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True, 
            'message': 'Book updated successfully!', 
            'book_number': book_number, 
            'title': data['title']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to update book: {str(e)}'}), 500

@app.route('/api/books/<book_number>', methods=['DELETE'])
def delete_book(book_number):
    """Delete a book"""
    try:
        conn = get_db_connection()
        conn.execute("DELETE FROM books WHERE book_number = ?", (book_number,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Book deleted successfully!', 'book_number': book_number})
        
    except Exception as e:
        return jsonify({'error': f'Failed to delete book: {str(e)}'}), 500

@app.route('/api/books/<book_number>/checkout', methods=['POST'])
def checkout_book(book_number):
    """Checkout a book with member support"""
    try:
        data = request.get_json()
        borrower = data.get('borrower')
        member_id = data.get('member_id')
        
        if not borrower:
            return jsonify({'error': 'Please enter borrower name!'}), 400
        
        conn = get_db_connection()
        
        # Check if book is available
        book = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
        if not book:
            conn.close()
            return jsonify({'error': 'Book not found!'}), 404
        
        if book['status'] != 'Available':
            conn.close()
            return jsonify({'error': 'This book is already borrowed!'}), 400
        
        # Get member information if member_id is provided
        member_name = borrower
        if member_id:
            member = conn.execute("SELECT * FROM members WHERE member_id = ?", (member_id,)).fetchone()
            if member:
                member_name = member['name']
                member_id = member['id']
            else:
                return jsonify({'error': 'Member not found!'}), 400
        
        today = datetime.now().strftime('%Y-%m-%d')
        due_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        
        conn.execute('''
            UPDATE books 
            SET status = 'Borrowed', borrower = ?, member_id = ?, date_borrowed = ?, due_date = ?
            WHERE book_number = ?
        ''', (member_name, member_id, today, due_date, book_number))
        
        # Log to borrowing history
        conn.execute('''
            INSERT INTO borrowing_history (book_number, title, author, member_id, member_name, action, action_date, due_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (book_number, book['title'], book['author'], member_id, member_name, 'Borrowed', today, due_date))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True, 
            'message': f'Book checked out to {member_name}!', 
            'book_number': book_number, 
            'borrower': member_name,
            'member_id': member_id,
            'title': book['title']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to checkout book: {str(e)}'}), 500

@app.route('/api/books/<book_number>/checkin', methods=['POST'])
def checkin_book(book_number):
    """Check-in a book"""
    try:
        conn = get_db_connection()
        
        # Check if book exists and is borrowed
        book = conn.execute("SELECT * FROM books WHERE book_number = ?", (book_number,)).fetchone()
        if not book:
            conn.close()
            return jsonify({'error': 'Book not found!'}), 404
        
        if book['status'] != 'Borrowed':
            conn.close()
            return jsonify({'error': 'This book is not borrowed!'}), 400
        
        conn.execute('''
            UPDATE books 
            SET status = 'Available', borrower = '', member_id = NULL, date_borrowed = '', due_date = ''
            WHERE book_number = ?
        ''', (book_number,))
        
        # Log to borrowing history
        today = datetime.now().strftime('%Y-%m-%d')
        conn.execute('''
            INSERT INTO borrowing_history (book_number, title, author, member_id, member_name, action, action_date, due_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (book_number, book['title'], book['author'], book['member_id'], book['borrower'], 'Returned', today, book['due_date']))
        
        # Log to activity logs
        checkin_message = f'"{book["title"]}" ({book_number}) returned by {book["borrower"] or "Unknown"}'
        conn.execute('''
            INSERT INTO activity_logs (action, message, log_class)
            VALUES (?, ?, ?)
        ''', ('Book Checked In', checkin_message, 'checkin'))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Book checked in successfully!', 'book_number': book_number, 'title': book['title'], 'borrower': book['borrower']})
        
    except Exception as e:
        return jsonify({'error': f'Failed to check-in book: {str(e)}'}), 500

@app.route('/api/members')
def get_members():
    """Get all members"""
    try:
        conn = get_db_connection()
        members = conn.execute("SELECT * FROM members ORDER BY registration_date DESC").fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        members_list = [dict(member) for member in members]
        
        return jsonify(members_list)
    except Exception as e:
        return jsonify({'error': f'Failed to get members: {str(e)}'}), 500

@app.route('/api/members/search')
def search_members():
    """Search members by name, member_id, email, phone, or address"""
    try:
        search_term = request.args.get('search', '').strip()
        
        if not search_term:
            return jsonify({'error': 'Search term is required'}), 400
        
        conn = get_db_connection()
        members = conn.execute('''
            SELECT * FROM members 
            WHERE member_id LIKE ? OR name LIKE ? OR email LIKE ? OR phone LIKE ? OR address LIKE ?
            ORDER BY name
        ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')).fetchall()
        
        conn.close()
        
        # Convert to list of dictionaries
        members_list = [dict(member) for member in members]
        
        return jsonify(members_list)
        
    except Exception as e:
        return jsonify({'error': f'Failed to search members: {str(e)}'}), 500

@app.route('/api/members', methods=['POST'])
def add_member():
    """Add a new member"""
    try:
        data = request.get_json()
        
        member_id = data.get('member_id')
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        address = data.get('address')
        
        if not all([member_id, name]):
            return jsonify({'error': 'Member ID and Name are required fields'}), 400
        
        conn = get_db_connection()
        
        # Check if member ID already exists
        existing_member = conn.execute("SELECT * FROM members WHERE member_id = ?", (member_id,)).fetchone()
        if existing_member:
            conn.close()
            return jsonify({'error': 'Member ID already exists!'}), 400
        
        conn.execute('''
            INSERT INTO members (member_id, name, email, phone, address)
            VALUES (?, ?, ?, ?, ?)
        ''', (member_id, name, email, phone, address))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Member added successfully!', 'member_id': member_id, 'name': name})
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Member ID already exists!'}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to add member: {str(e)}'}), 500

@app.route('/api/members/<int:member_db_id>')
def get_member(member_db_id):
    """Get a single member by database ID"""
    try:
        conn = get_db_connection()
        member = conn.execute("SELECT * FROM members WHERE id = ?", (member_db_id,)).fetchone()
        conn.close()
        
        if not member:
            return jsonify({'error': 'Member not found!'}), 404
        
        return jsonify(dict(member))
        
    except Exception as e:
        return jsonify({'error': f'Failed to get member: {str(e)}'}), 500

@app.route('/api/members/<member_id>/history')
def get_member_history(member_id):
    """Get member's borrowing history"""
    try:
        conn = get_db_connection()
        
        # Get member info
        member = conn.execute("SELECT * FROM members WHERE member_id = ?", (member_id,)).fetchone()
        if not member:
            conn.close()
            return jsonify({'error': 'Member not found!'}), 404
        
        # Get borrowing history from history table
        history = conn.execute('''
            SELECT * FROM borrowing_history 
            WHERE member_id = ? OR member_name = ?
            ORDER BY action_date DESC, created_at DESC
        ''', (member['id'], member['name'])).fetchall()
        
        conn.close()
        
        # Convert to list of dictionaries
        history_list = []
        for record in history:
            history_dict = dict(record)
            # Format for display
            history_list.append(history_dict)
        
        return jsonify({
            'member': dict(member),
            'history': history_list
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get member history: {str(e)}'}), 500

@app.route('/api/members/<int:member_db_id>', methods=['PUT'])
def update_member(member_db_id):
    """Update a member by database ID"""
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        
        # Check if member exists
        member = conn.execute("SELECT * FROM members WHERE id = ?", (member_db_id,)).fetchone()
        if not member:
            conn.close()
            return jsonify({'error': 'Member not found!'}), 404
        
        # Check if new member_id conflicts with existing member (if changing member_id)
        new_member_id = data.get('member_id')
        if new_member_id and new_member_id != member['member_id']:
            existing_member = conn.execute("SELECT * FROM members WHERE member_id = ? AND id != ?", (new_member_id, member_db_id)).fetchone()
            if existing_member:
                conn.close()
                return jsonify({'error': 'Member ID already exists!'}), 400
        
        # Update member including member_id if provided
        conn.execute('''
            UPDATE members 
            SET member_id = COALESCE(?, member_id), name = ?, email = ?, phone = ?, address = ?
            WHERE id = ?
        ''', (new_member_id, data['name'], data.get('email'), data.get('phone'), data.get('address'), member_db_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True, 
            'message': 'Member updated successfully!', 
            'member_id': new_member_id or member['member_id'], 
            'name': data['name']
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to update member: {str(e)}'}), 500

@app.route('/api/members/<member_id>', methods=['DELETE'])
def delete_member(member_id):
    """Delete a member"""
    try:
        conn = get_db_connection()
        
        # Check if member has borrowed books
        borrowed_books = conn.execute("SELECT COUNT(*) FROM books WHERE member_id = (SELECT id FROM members WHERE member_id = ?)", (member_id,)).fetchone()[0]
        if borrowed_books > 0:
            conn.close()
            return jsonify({'error': 'Cannot delete member with borrowed books!'}), 400
        
        conn.execute("DELETE FROM members WHERE member_id = ?", (member_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Member deleted successfully!'})
        
    except Exception as e:
        return jsonify({'error': f'Failed to delete member: {str(e)}'}), 500

@app.route('/api/members/simple')
def get_members_simple():
    """Get members for dropdown"""
    try:
        conn = get_db_connection()
        members = conn.execute("SELECT member_id, name FROM members ORDER BY name").fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        members_list = [dict(member) for member in members]
        
        return jsonify(members_list)
    except Exception as e:
        return jsonify({'error': f'Failed to get members: {str(e)}'}), 500

@app.route('/api/logs')
def get_activity_logs():
    """Get activity logs"""
    try:
        conn = get_db_connection()
        logs = conn.execute("SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT 50").fetchall()
        conn.close()
        
        # Convert to list of dictionaries
        logs_list = [dict(log) for log in logs]
        
        return jsonify(logs_list)
    except Exception as e:
        return jsonify({'error': f'Failed to get logs: {str(e)}'}), 500

@app.route('/api/logs', methods=['POST'])
def add_activity_log():
    """Add activity log"""
    try:
        data = request.get_json()
        action = data.get('action')
        message = data.get('message')
        log_class = data.get('log_class', '')
        
        if not all([action, message]):
            return jsonify({'error': 'Action and message are required'}), 400
        
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO activity_logs (action, message, log_class)
            VALUES (?, ?, ?)
        ''', (action, message, log_class))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Log added successfully'})
        
    except Exception as e:
        return jsonify({'error': f'Failed to add log: {str(e)}'}), 500

@app.route('/api/overdue')
def get_overdue_books():
    """Get overdue books"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db_connection()
    overdue_books = conn.execute('''
        SELECT * FROM books 
        WHERE status = 'Borrowed' AND due_date < ? 
        ORDER BY due_date
    ''', (today,)).fetchall()
    conn.close()
    
    # Calculate overdue days
    overdue_list = []
    for book in overdue_books:
        book_dict = dict(book)
        due_date = datetime.strptime(book['due_date'], '%Y-%m-%d')
        days_overdue = (datetime.now() - due_date).days
        book_dict['days_overdue'] = days_overdue
        overdue_list.append(book_dict)
    
    return jsonify(overdue_list)

@app.route('/api/reports')
def get_reports():
    """Get library statistics"""
    conn = get_db_connection()
    
    total_books = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    available_books = conn.execute("SELECT COUNT(*) FROM books WHERE status = 'Available'").fetchone()[0]
    borrowed_books = conn.execute("SELECT COUNT(*) FROM books WHERE status = 'Borrowed'").fetchone()[0]
    
    today = datetime.now().strftime('%Y-%m-%d')
    overdue_books = conn.execute('''
        SELECT COUNT(*) FROM books 
        WHERE status = 'Borrowed' AND due_date < ? 
    ''', (today,)).fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_books': total_books,
        'available_books': available_books,
        'borrowed_books': borrowed_books,
        'overdue_books': overdue_books
    })

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
