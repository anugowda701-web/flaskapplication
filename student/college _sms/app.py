# ==============================================================================
# 1. IMPORTS AND SETUP
# ==============================================================================
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os

# Define the application
app = Flask(__name__)

# Configure the SQLite database
# The database file will be stored in the instance folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'a_very_secret_and_unique_key_123'  # Needed for form security/flashing

db = SQLAlchemy(app)

# ==============================================================================
# 2. DATABASE MODEL (Student)
# ==============================================================================
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    course = db.Column(db.String(50), nullable=False)

    def __repr__(self):
        return f'<Student {self.roll_number}>'

# ==============================================================================
# 3. ROUTES (CRUD Operations)
# ==============================================================================

@app.route('/')
def index():
    """Display the list of all students."""
    students = Student.query.all()
    return render_template('index.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
def add_student():
    """Add a new student."""
    if request.method == 'POST':
        # Get data from the form
        name = request.form.get('name')
        roll_number = request.form.get('roll_number')
        course = request.form.get('course')

        # Create a new Student object
        new_student = Student(name=name, roll_number=roll_number, course=course)

        # Add to database and commit
        try:
            db.session.add(new_student)
            db.session.commit()
            return redirect(url_for('index'))
        except:
            # Handle potential roll_number duplication error
            return "Error: Roll number already exists or invalid data.", 400

    return render_template('form.html', title='Add New Student', student=None)

@app.route('/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    """Edit an existing student record."""
    student = Student.query.get_or_404(student_id)

    if request.method == 'POST':
        # Update student attributes
        student.name = request.form.get('name')
        student.roll_number = request.form.get('roll_number')
        student.course = request.form.get('course')
        
        # Commit changes
        try:
            db.session.commit()
            return redirect(url_for('index'))
        except:
            return "Error: Roll number already exists or invalid data.", 400

    return render_template('form.html', title='Edit Student', student=student)

@app.route('/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    """Delete a student record."""
    student = Student.query.get_or_404(student_id)
    
    # Delete from database and commit
    db.session.delete(student)
    db.session.commit()
    
    return redirect(url_for('index'))


# ==============================================================================
# 4. INITIALIZATION AND RUN
# ==============================================================================
# This ensures the database tables are created before running the application
with app.app_context():
    # Only create the database file and tables if they don't exist
    if not os.path.exists('instance/students.db'):
        db.create_all()

if __name__ == '__main__':
    app.run(debug=True)