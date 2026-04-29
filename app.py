from flask import Flask, render_template, request, redirect, url_for, flash
import pyodbc

app = Flask(__name__)
app.secret_key = 'simple-student-system'

# Database connection
def get_db_connection():
    server = 'localhost,1433'
    database = 'StudentDB1'
    username = 'sa'
    password = 'Password@123'

    connection_string = f'''
    DRIVER={{ODBC Driver 18 for SQL Server}};
    SERVER={server};
    DATABASE={database};
    UID={username};
    PWD={password};
    TrustServerCertificate=yes;
    '''
        
     
     
    
    try:
        conn = pyodbc.connect(connection_string)
        return conn
    except pyodbc.Error as e:
        print(f"Database connection error: {e}")
        return None
# View all students (Home page)
@app.route('/')
def index():
    conn = get_db_connection()
    if conn is None:
        flash('Database connection failed!', 'error')
        return render_template('index.html', students=[])
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT StudentID, Name, Age, Grade, Email FROM Students ORDER BY Name")
        students = cursor.fetchall()
        return render_template('index.html', students=students)
    except Exception as e:
        flash(f'Error fetching students: {str(e)}', 'error')
        return render_template('index.html', students=[])
    finally:
        conn.close()

# Show add student form
@app.route('/add')
def add():
    return render_template('add_student.html')

# Handle add student form submission
@app.route('/save', methods=['POST'])
def save():
    name = request.form['name']
    age = request.form['age']
    grade = request.form['grade']
    email = request.form['email']
    
    # Simple validation
    if not name or not age or not grade or not email:
        flash('All fields are required!', 'error')
        return redirect(url_for('add'))
    
    conn = get_db_connection()
    if conn is None:
        flash('Database connection failed!', 'error')
        return redirect(url_for('add'))
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Students (Name, Age, Grade, Email) 
            VALUES (?, ?, ?, ?)
        """, (name, age, grade, email))
        conn.commit()
        flash('Student added successfully!', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error adding student: {str(e)}', 'error')
        return redirect(url_for('add'))
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)