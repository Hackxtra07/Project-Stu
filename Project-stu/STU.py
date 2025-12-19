import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import hashlib
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use('Agg')
import webbrowser
import os

class CompleteEducationalSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Complete Educational Management System")
        self.root.geometry("1400x800")
        
        # Data structures
        self.subjects = ['Mathematics', 'Science', 'English', 'Social Studies', 
                        'Computer Science', 'Physical Education', 'Art', 'Music']
        self.classes = [str(i) for i in range(1, 13)]
        self.sections = ['A', 'B', 'C', 'D']
        
        # Colors
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#2c3e50',
            'info': '#1abc9c'
        }
        
        # Database
        self.db_path = 'educational_system_complete.db'
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Current user
        self.current_user = None
        self.user_role = None
        
        # Create all tables
        self.create_all_tables()
        
        # Setup UI
        self.show_login()
    
    def create_all_tables(self):
        """Create all database tables"""
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'teacher', 'student')),
                full_name TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Students table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                admission_no TEXT UNIQUE,
                roll_no TEXT,
                class TEXT,
                section TEXT,
                dob DATE,
                gender TEXT,
                father_name TEXT,
                mother_name TEXT,
                address TEXT,
                phone TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Teachers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                employee_id TEXT UNIQUE,
                qualification TEXT,
                subjects TEXT,
                experience INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Subjects table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_name TEXT UNIQUE NOT NULL,
                class TEXT,
                syllabus TEXT,
                chapters TEXT
            )
        ''')
        
        # Study materials table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_materials (
                material_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                title TEXT NOT NULL,
                type TEXT,
                file_path TEXT,
                uploaded_by INTEGER,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Questions table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                chapter TEXT,
                question TEXT NOT NULL,
                options TEXT,
                correct_answer TEXT,
                marks INTEGER,
                difficulty TEXT,
                created_by INTEGER,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Exams table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exams (
                exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_name TEXT NOT NULL,
                subject_id INTEGER,
                class TEXT,
                max_marks INTEGER,
                exam_date DATE,
                created_by INTEGER,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Marks table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS marks (
                mark_id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER,
                student_id INTEGER,
                subject_id INTEGER,
                marks_obtained REAL,
                grade TEXT,
                remarks TEXT,
                entered_by INTEGER,
                FOREIGN KEY (exam_id) REFERENCES exams(exam_id),
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date DATE,
                status TEXT,
                remarks TEXT,
                marked_by INTEGER,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')
        
        # Practice tests table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS practice_tests (
                test_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                subject_id INTEGER,
                score REAL,
                total_questions INTEGER,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                time_taken INTEGER,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Progress tracking table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress (
                progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                subject_id INTEGER,
                date DATE,
                hours_studied REAL,
                topics_covered TEXT,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        self.conn.commit()
        
        # Create admin if not exists
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                ('admin', hashlib.sha256('admin123'.encode()).hexdigest(), 'admin', 'Administrator')
            )
            self.conn.commit()
        
        # Add sample data
        self.add_sample_data()
    
    def add_sample_data(self):
        """Add sample data for testing"""
        # Add sample subjects
        for subject in self.subjects:
            self.cursor.execute(
                "INSERT OR IGNORE INTO subjects (subject_name, class, syllabus, chapters) VALUES (?, ?, ?, ?)",
                (subject, '10', f'Syllabus for {subject}', 'Chapter 1, Chapter 2, Chapter 3')
            )
        
        # Add sample teacher
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE username='teacher1'")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                ('teacher1', hashlib.sha256('teacher123'.encode()).hexdigest(), 'teacher', 'John Smith')
            )
            teacher_id = self.cursor.lastrowid
            self.cursor.execute(
                "INSERT INTO teachers (user_id, employee_id, qualification, subjects, experience) VALUES (?, ?, ?, ?, ?)",
                (teacher_id, 'T001', 'M.Ed', 'Mathematics,Science', 5)
            )
        
        # Add sample student
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE username='student1'")
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute(
                "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                ('student1', hashlib.sha256('student123'.encode()).hexdigest(), 'student', 'Alice Johnson')
            )
            student_id = self.cursor.lastrowid
            self.cursor.execute(
                """INSERT INTO students (user_id, admission_no, roll_no, class, section, dob, gender, 
                   father_name, mother_name, address, phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (student_id, 'ADM001', '1', '10', 'A', '2008-05-15', 'Female', 
                 'Robert Johnson', 'Mary Johnson', '123 Main St', '555-0123')
            )
        
        # Add sample questions
        self.cursor.execute("SELECT COUNT(*) FROM questions")
        if self.cursor.fetchone()[0] == 0:
            sample_questions = [
                ('Mathematics', 'Algebra', 'What is 2 + 2?', '3,4,5,6', '4', 1, 'Easy'),
                ('Science', 'Physics', 'What is the unit of force?', 'Newton,Joule,Watt,Pascal', 'Newton', 1, 'Easy'),
                ('English', 'Grammar', 'Choose the correct sentence', 'He go to school,He goes to school,He going to school,He gone to school', 'He goes to school', 1, 'Easy'),
                ('Mathematics', 'Geometry', 'What is the area of a square with side 5?', '', '25', 2, 'Medium'),
                ('Science', 'Chemistry', 'What is H2O?', '', 'Water', 1, 'Easy'),
            ]
            
            for subject, chapter, question, options, answer, marks, difficulty in sample_questions:
                self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", (subject,))
                subject_id = self.cursor.fetchone()[0]
                self.cursor.execute(
                    "INSERT INTO questions (subject_id, chapter, question, options, correct_answer, marks, difficulty, created_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (subject_id, chapter, question, options, answer, marks, difficulty, 1)
                )
        
        self.conn.commit()
    
    def show_login(self):
        """Show login screen"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Login frame
        login_frame = tk.Frame(self.root, bg=self.colors['light'])
        login_frame.pack(fill=tk.BOTH, expand=True)
        
        # Center frame
        center = tk.Frame(login_frame, bg='white', relief=tk.RAISED, bd=2)
        center.place(relx=0.5, rely=0.5, anchor='center', width=400, height=450)
        
        # Title
        tk.Label(center, text="Educational System", font=('Arial', 24, 'bold'), 
                bg='white', fg=self.colors['primary']).pack(pady=30)
        
        # Login form
        form_frame = tk.Frame(center, bg='white')
        form_frame.pack(pady=20, padx=30, fill=tk.BOTH)
        
        tk.Label(form_frame, text="Username", bg='white', anchor='w').pack(fill=tk.X, pady=(10,5))
        self.username_entry = tk.Entry(form_frame, font=('Arial', 12))
        self.username_entry.pack(fill=tk.X, pady=(0,15))
        self.username_entry.insert(0, 'admin')
        
        tk.Label(form_frame, text="Password", bg='white', anchor='w').pack(fill=tk.X, pady=(0,5))
        self.password_entry = tk.Entry(form_frame, show='*', font=('Arial', 12))
        self.password_entry.pack(fill=tk.X, pady=(0,20))
        self.password_entry.insert(0, 'admin123')
        
        tk.Label(form_frame, text="Role", bg='white', anchor='w').pack(fill=tk.X, pady=(0,5))
        self.role_var = tk.StringVar(value='admin')
        role_combo = ttk.Combobox(form_frame, textvariable=self.role_var, 
                                 values=['admin', 'teacher', 'student'], state='readonly')
        role_combo.pack(fill=tk.X, pady=(0,20))
        
        # Login button
        tk.Button(form_frame, text="Login", command=self.login, 
                 bg=self.colors['primary'], fg='white', font=('Arial', 12, 'bold'),
                 height=2).pack(fill=tk.X, pady=10)
        
        # Demo credentials
        demo_frame = tk.Frame(center, bg='white')
        demo_frame.pack(pady=10)
        tk.Label(demo_frame, text="Admin: admin/admin123", bg='white', 
                font=('Arial', 9)).pack()
        tk.Label(demo_frame, text="Teacher: teacher1/teacher123", bg='white', 
                font=('Arial', 9)).pack()
        tk.Label(demo_frame, text="Student: student1/student123", bg='white', 
                font=('Arial', 9)).pack()
    
    def login(self):
        """Handle login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get()
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        self.cursor.execute(
            "SELECT id, full_name FROM users WHERE username=? AND password=? AND role=?",
            (username, hashed_password, role)
        )
        
        user = self.cursor.fetchone()
        
        if user:
            self.current_user = {'id': user[0], 'name': user[1], 'username': username}
            self.user_role = role
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid credentials!")
    
    def show_dashboard(self):
        """Show main dashboard"""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Header
        header = tk.Frame(self.root, bg=self.colors['primary'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="Educational Management System", 
                font=('Arial', 20, 'bold'), bg=self.colors['primary'], 
                fg='white').pack(side=tk.LEFT, padx=20)
        
        user_frame = tk.Frame(header, bg=self.colors['primary'])
        user_frame.pack(side=tk.RIGHT, padx=20)
        tk.Label(user_frame, text=f"Welcome, {self.current_user['name']} ({self.user_role})",
                font=('Arial', 11), bg=self.colors['primary'], fg='white').pack(side=tk.LEFT, padx=10)
        
        tk.Button(user_frame, text="Logout", command=self.show_login,
                 bg=self.colors['danger'], fg='white').pack(side=tk.LEFT)
        
        # Main content
        main_frame = tk.Frame(self.root, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar
        sidebar = tk.Frame(main_frame, bg=self.colors['dark'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        tk.Label(sidebar, text="Navigation", font=('Arial', 14, 'bold'),
                bg=self.colors['dark'], fg='white').pack(pady=20)
        
        # Main content area
        self.content_area = tk.Frame(main_frame, bg='white')
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Create navigation buttons
        self.create_navigation(sidebar)
        
        # Show default content
        self.show_dashboard_content()
    
    def create_navigation(self, sidebar):
        """Create navigation buttons"""
        buttons = []
        
        if self.user_role == 'admin':
            buttons = [
                ("📊 Dashboard", self.show_dashboard_content),
                ("👥 Student Management", self.show_student_management),
                ("👨‍🏫 Teacher Management", self.show_teacher_management),
                ("📚 Subjects & Syllabus", self.show_subjects),
                ("📝 Exams & Marks", self.show_exams),
                ("📊 Reports", self.show_reports),
                ("📁 Study Materials", self.show_study_materials),
                ("❓ Questions Bank", self.show_questions),
                ("📅 Attendance", self.show_attendance),
                ("⚙️ Settings", self.show_settings)
            ]
        elif self.user_role == 'teacher':
            buttons = [
                ("📊 Dashboard", self.show_dashboard_content),
                ("👥 My Students", self.show_my_students),
                ("📝 Enter Marks", self.enter_marks),
                ("📁 Upload Materials", self.upload_material_dialog),
                ("❓ Manage Questions", self.show_questions),
                ("📅 Mark Attendance", self.mark_attendance),
                ("📊 Student Reports", self.generate_student_reports)
            ]
        else:  # student
            buttons = [
                ("📊 My Dashboard", self.show_student_dashboard),
                ("📚 My Subjects", self.show_my_subjects),
                ("📊 My Marks", self.show_my_marks),
                ("📁 Study Materials", self.show_available_materials),
                ("🧪 Practice Tests", self.show_practice_tests),
                ("📈 My Progress", self.track_progress),
                ("📅 My Attendance", self.show_my_attendance)
            ]
        
        for text, command in buttons:
            btn = tk.Button(sidebar, text=text, command=command,
                          bg=self.colors['dark'], fg='white',
                          font=('Arial', 11), anchor='w', relief=tk.FLAT,
                          cursor='hand2', width=20)
            btn.pack(fill=tk.X, padx=10, pady=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.colors['secondary']))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors['dark']))
    
    def clear_content(self):
        """Clear content area"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def show_dashboard_content(self):
        """Show dashboard content"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Dashboard", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Stats frame
        stats_frame = tk.Frame(self.content_area, bg='white')
        stats_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Get statistics
        stats = self.get_statistics()
        
        # Display stats
        stat_cards = [
            ("Total Students", stats['students'], self.colors['primary']),
            ("Total Teachers", stats['teachers'], self.colors['success']),
            ("Active Exams", stats['exams'], self.colors['warning']),
            ("Study Materials", stats['materials'], self.colors['info'])
        ]
        
        for i, (title, value, color) in enumerate(stat_cards):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            
            tk.Label(card, text=str(value), font=('Arial', 28, 'bold'),
                    bg=color, fg='white').pack(pady=(20,5))
            tk.Label(card, text=title, font=('Arial', 11),
                    bg=color, fg='white').pack(pady=(0,20))
            
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Quick actions based on role
        action_frame = tk.Frame(self.content_area, bg='white')
        action_frame.pack(pady=30, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(action_frame, text="Quick Actions", 
                font=('Arial', 18, 'bold'), bg='white').pack(anchor='w', pady=(0,10))
        
        if self.user_role == 'admin':
            actions = [
                ("➕ Add New Student", self.add_student),
                ("📝 Schedule Exam", self.schedule_exam),
                ("📊 Generate Report", self.generate_report),
                ("📁 Upload Material", self.upload_material_dialog)
            ]
        elif self.user_role == 'teacher':
            actions = [
                ("📝 Enter Marks", self.enter_marks),
                ("📅 Mark Attendance", self.mark_attendance),
                ("📁 Upload Notes", self.upload_material_dialog),
                ("❓ Add Questions", self.add_question_dialog)
            ]
        else:
            actions = [
                ("🧪 Take Test", self.take_practice_test),
                ("📖 Study Materials", self.show_available_materials),
                ("📈 View Progress", self.track_progress),
                ("📊 View Marks", self.show_my_marks)
            ]
        
        for action_text, action_command in actions:
            btn = tk.Button(action_frame, text=action_text, command=action_command,
                          bg=self.colors['light'], fg=self.colors['dark'],
                          font=('Arial', 12), height=2, width=20)
            btn.pack(side=tk.LEFT, padx=10, pady=5)
    
    def get_statistics(self):
        """Get dashboard statistics"""
        stats = {}
        
        self.cursor.execute("SELECT COUNT(*) FROM students")
        stats['students'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM teachers")
        stats['teachers'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM exams WHERE exam_date >= date('now')")
        stats['exams'] = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM study_materials")
        stats['materials'] = self.cursor.fetchone()[0]
        
        return stats
    
    def show_student_management(self):
        """Show student management"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Student Management", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Control frame
        control_frame = tk.Frame(self.content_area, bg='white')
        control_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(control_frame, text="➕ Add New Student", 
                 command=self.add_student, bg=self.colors['success'], 
                 fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="📊 Generate Reports", 
                 command=self.generate_student_reports,
                 bg=self.colors['primary'], fg='white').pack(side=tk.LEFT, padx=5)
        
        # Search frame
        search_frame = tk.Frame(self.content_area, bg='white')
        search_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(search_frame, text="Search:", bg='white').pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Button(search_frame, text="Search", 
                 command=self.search_students, bg=self.colors['info'], 
                 fg='white').pack(side=tk.LEFT, padx=5)
        
        # Student list
        list_frame = tk.Frame(self.content_area, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview for students
        columns = ('ID', 'Name', 'Class', 'Section', 'Roll No', 'Phone')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.student_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load students
        self.load_students()
        
        # Action buttons
        action_frame = tk.Frame(self.content_area, bg='white')
        action_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(action_frame, text="View Details", 
                 command=self.view_student_details,
                 bg=self.colors['info'], fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Edit Student", 
                 command=self.edit_student,
                 bg=self.colors['warning'], fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="Delete Student", 
                 command=self.delete_student,
                 bg=self.colors['danger'], fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="View Marks", 
                 command=self.view_student_marks,
                 bg=self.colors['primary'], fg='white').pack(side=tk.LEFT, padx=5)
    
    def load_students(self, search_term=""):
        """Load students into treeview"""
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        if search_term:
            self.cursor.execute('''
                SELECT s.student_id, u.full_name, s.class, s.section, s.roll_no, s.phone
                FROM students s
                JOIN users u ON s.user_id = u.id
                WHERE u.full_name LIKE ? OR s.roll_no LIKE ? OR s.class LIKE ?
                ORDER BY s.class, s.roll_no
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        else:
            self.cursor.execute('''
                SELECT s.student_id, u.full_name, s.class, s.section, s.roll_no, s.phone
                FROM students s
                JOIN users u ON s.user_id = u.id
                ORDER BY s.class, s.roll_no
            ''')
        
        for student in self.cursor.fetchall():
            self.student_tree.insert('', 'end', values=student)
    
    def search_students(self):
        """Search students"""
        search_term = self.search_entry.get()
        self.load_students(search_term)
    
    def add_student(self):
        """Add new student dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Student")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        
        # Form
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("Username", "username", "entry"),
            ("Password", "password", "entry"),
            ("Full Name", "full_name", "entry"),
            ("Email", "email", "entry"),
            ("Admission No", "admission_no", "entry"),
            ("Roll No", "roll_no", "entry"),
            ("Class", "class", "combo", self.classes),
            ("Section", "section", "combo", self.sections),
            ("Date of Birth (YYYY-MM-DD)", "dob", "entry"),
            ("Gender", "gender", "combo", ["Male", "Female", "Other"]),
            ("Father's Name", "father_name", "entry"),
            ("Mother's Name", "mother_name", "entry"),
            ("Address", "address", "text"),
            ("Phone", "phone", "entry")
        ]
        
        entries = {}
        for i, (label, field, field_type, *options) in enumerate(fields):
            tk.Label(form_frame, text=label).grid(row=i, column=0, sticky='w', pady=5)
            
            if field_type == "entry":
                entry = tk.Entry(form_frame, width=40)
                entry.grid(row=i, column=1, pady=5, padx=(10,0))
                if field == "password":
                    entry.config(show="*")
                entries[field] = entry
            elif field_type == "combo":
                combo = ttk.Combobox(form_frame, values=options[0], width=37)
                combo.grid(row=i, column=1, pady=5, padx=(10,0))
                entries[field] = combo
            elif field_type == "text":
                text = tk.Text(form_frame, width=40, height=3)
                text.grid(row=i, column=1, pady=5, padx=(10,0))
                entries[field] = text
        
        def save():
            try:
                # Create user
                self.cursor.execute(
                    "INSERT INTO users (username, password, role, full_name, email) VALUES (?, ?, ?, ?, ?)",
                    (entries['username'].get(), 
                     hashlib.sha256(entries['password'].get().encode()).hexdigest(),
                     'student', entries['full_name'].get(), entries['email'].get())
                )
                user_id = self.cursor.lastrowid
                
                # Create student
                address = entries['address'].get("1.0", "end-1c") if isinstance(entries['address'], tk.Text) else entries['address'].get()
                
                self.cursor.execute('''
                    INSERT INTO students (user_id, admission_no, roll_no, class, section, dob, gender,
                                          father_name, mother_name, address, phone)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, entries['admission_no'].get(), entries['roll_no'].get(),
                      entries['class'].get(), entries['section'].get(), entries['dob'].get(),
                      entries['gender'].get(), entries['father_name'].get(), entries['mother_name'].get(),
                      address, entries['phone'].get()))
                
                self.conn.commit()
                messagebox.showinfo("Success", "Student added successfully!")
                dialog.destroy()
                self.load_students()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add student: {str(e)}")
        
        tk.Button(form_frame, text="Save", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=len(fields), column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=len(fields), column=1, pady=20)
    
    def view_student_details(self):
        """View student details"""
        selection = self.student_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student!")
            return
        
        item = self.student_tree.item(selection[0])
        student_id = item['values'][0]
        
        self.cursor.execute('''
            SELECT s.*, u.full_name, u.email
            FROM students s
            JOIN users u ON s.user_id = u.id
            WHERE s.student_id=?
        ''', (student_id,))
        
        student = self.cursor.fetchone()
        
        if student:
            dialog = tk.Toplevel(self.root)
            dialog.title("Student Details")
            dialog.geometry("500x400")
            
            details_frame = tk.Frame(dialog, padx=20, pady=20)
            details_frame.pack(fill=tk.BOTH, expand=True)
            
            details = [
                ("Full Name:", student[13]),
                ("Admission No:", student[2]),
                ("Roll No:", student[3]),
                ("Class/Section:", f"{student[4]}-{student[5]}"),
                ("Date of Birth:", student[6]),
                ("Gender:", student[7]),
                ("Father's Name:", student[8]),
                ("Mother's Name:", student[9]),
                ("Address:", student[10]),
                ("Phone:", student[11]),
                ("Email:", student[14])
            ]
            
            for i, (label, value) in enumerate(details):
                tk.Label(details_frame, text=label, font=('Arial', 10, 'bold')).grid(row=i, column=0, sticky='w', pady=5)
                tk.Label(details_frame, text=value).grid(row=i, column=1, sticky='w', pady=5, padx=10)
    
    def edit_student(self):
        """Edit student (simplified - would be similar to add_student but with existing data)"""
        messagebox.showinfo("Info", "Edit functionality would open a form similar to Add Student with pre-filled data")
    
    def delete_student(self):
        """Delete selected student"""
        selection = self.student_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student!")
            return
        
        item = self.student_tree.item(selection[0])
        student_id = item['values'][0]
        student_name = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Delete student: {student_name}?"):
            try:
                # Get user_id first
                self.cursor.execute("SELECT user_id FROM students WHERE student_id=?", (student_id,))
                user_id = self.cursor.fetchone()[0]
                
                # Delete student
                self.cursor.execute("DELETE FROM students WHERE student_id=?", (student_id,))
                # Delete user
                self.cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
                
                self.conn.commit()
                messagebox.showinfo("Success", "Student deleted successfully!")
                self.load_students()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete student: {str(e)}")
    
    def view_student_marks(self):
        """View student marks"""
        selection = self.student_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student!")
            return
        
        item = self.student_tree.item(selection[0])
        student_id = item['values'][0]
        student_name = item['values'][1]
        
        self.cursor.execute('''
            SELECT s.subject_name, m.marks_obtained, e.max_marks, m.grade, e.exam_name
            FROM marks m
            JOIN subjects s ON m.subject_id = s.subject_id
            JOIN exams e ON m.exam_id = e.exam_id
            WHERE m.student_id=?
            ORDER BY e.exam_date DESC
        ''', (student_id,))
        
        marks = self.cursor.fetchall()
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Marks - {student_name}")
        dialog.geometry("600x400")
        
        tk.Label(dialog, text=f"Marks for {student_name}", 
                font=('Arial', 16, 'bold')).pack(pady=10)
        
        if marks:
            # Create treeview
            tree_frame = tk.Frame(dialog)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(tree_frame, columns=('Subject', 'Exam', 'Marks', 'Max', 'Grade'), show='headings', height=10)
            
            for col in ('Subject', 'Exam', 'Marks', 'Max', 'Grade'):
                tree.heading(col, text=col)
                tree.column(col, width=100)
            
            for subject, obtained, max_marks, grade, exam in marks:
                tree.insert('', 'end', values=(subject, exam, obtained, max_marks, grade))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            tk.Label(dialog, text="No marks found for this student", 
                    font=('Arial', 14)).pack(pady=50)
    
    def show_teacher_management(self):
        """Show teacher management"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Teacher Management", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Add teacher button
        tk.Button(self.content_area, text="➕ Add New Teacher", 
                 command=self.add_teacher, bg=self.colors['success'], 
                 fg='white').pack(pady=10)
        
        # Teachers list
        list_frame = tk.Frame(self.content_area, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tree = ttk.Treeview(list_frame, columns=('ID', 'Name', 'Employee ID', 'Qualification', 'Subjects'), 
                           show='headings', height=15)
        
        for col in ('ID', 'Name', 'Employee ID', 'Qualification', 'Subjects'):
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        self.cursor.execute('''
            SELECT t.teacher_id, u.full_name, t.employee_id, t.qualification, t.subjects
            FROM teachers t
            JOIN users u ON t.user_id = u.id
        ''')
        
        for teacher in self.cursor.fetchall():
            tree.insert('', 'end', values=teacher)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def add_teacher(self):
        """Add new teacher"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Teacher")
        dialog.geometry("400x400")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Username:").grid(row=0, column=0, sticky='w', pady=5)
        username_entry = tk.Entry(form_frame, width=30)
        username_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame, text="Password:").grid(row=1, column=0, sticky='w', pady=5)
        password_entry = tk.Entry(form_frame, width=30, show='*')
        password_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Full Name:").grid(row=2, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=30)
        name_entry.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="Employee ID:").grid(row=3, column=0, sticky='w', pady=5)
        emp_entry = tk.Entry(form_frame, width=30)
        emp_entry.grid(row=3, column=1, pady=5)
        
        tk.Label(form_frame, text="Qualification:").grid(row=4, column=0, sticky='w', pady=5)
        qual_entry = tk.Entry(form_frame, width=30)
        qual_entry.grid(row=4, column=1, pady=5)
        
        tk.Label(form_frame, text="Subjects:").grid(row=5, column=0, sticky='w', pady=5)
        subjects_entry = tk.Entry(form_frame, width=30)
        subjects_entry.grid(row=5, column=1, pady=5)
        
        tk.Label(form_frame, text="Experience (years):").grid(row=6, column=0, sticky='w', pady=5)
        exp_entry = tk.Entry(form_frame, width=30)
        exp_entry.grid(row=6, column=1, pady=5)
        
        def save():
            try:
                # Create user
                self.cursor.execute(
                    "INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                    (username_entry.get(), 
                     hashlib.sha256(password_entry.get().encode()).hexdigest(),
                     'teacher', name_entry.get())
                )
                user_id = self.cursor.lastrowid
                
                # Create teacher
                self.cursor.execute(
                    "INSERT INTO teachers (user_id, employee_id, qualification, subjects, experience) VALUES (?, ?, ?, ?, ?)",
                    (user_id, emp_entry.get(), qual_entry.get(), subjects_entry.get(), int(exp_entry.get()))
                )
                
                self.conn.commit()
                messagebox.showinfo("Success", "Teacher added successfully!")
                dialog.destroy()
                self.show_teacher_management()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add teacher: {str(e)}")
        
        tk.Button(form_frame, text="Save", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=7, column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=7, column=1, pady=20)
    
    def show_subjects(self):
        """Show subjects and syllabus"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Subjects & Syllabus", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Subject list
        list_frame = tk.Frame(self.content_area, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tree = ttk.Treeview(list_frame, columns=('ID', 'Subject', 'Class', 'Chapters'), 
                           show='headings', height=15)
        
        for col in ('ID', 'Subject', 'Class', 'Chapters'):
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        self.cursor.execute("SELECT subject_id, subject_name, class, chapters FROM subjects")
        for subject in self.cursor.fetchall():
            tree.insert('', 'end', values=subject)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Action buttons
        action_frame = tk.Frame(self.content_area, bg='white')
        action_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(action_frame, text="Add Subject", 
                 command=self.add_subject, bg=self.colors['success'], 
                 fg='white').pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="View Syllabus", 
                 command=self.view_syllabus, bg=self.colors['info'], 
                 fg='white').pack(side=tk.LEFT, padx=5)
    
    def add_subject(self):
        """Add new subject"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Subject")
        dialog.geometry("400x400")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Subject Name:").grid(row=0, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=30)
        name_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame, text="Class:").grid(row=1, column=0, sticky='w', pady=5)
        class_combo = ttk.Combobox(form_frame, values=self.classes, width=27)
        class_combo.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Syllabus:").grid(row=2, column=0, sticky='w', pady=5)
        syllabus_text = tk.Text(form_frame, width=30, height=5)
        syllabus_text.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="Chapters:").grid(row=3, column=0, sticky='w', pady=5)
        chapters_entry = tk.Entry(form_frame, width=30)
        chapters_entry.grid(row=3, column=1, pady=5)
        
        def save():
            self.cursor.execute(
                "INSERT INTO subjects (subject_name, class, syllabus, chapters) VALUES (?, ?, ?, ?)",
                (name_entry.get(), class_combo.get(), 
                 syllabus_text.get("1.0", "end-1c"), chapters_entry.get())
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Subject added!")
            dialog.destroy()
            self.show_subjects()
        
        tk.Button(form_frame, text="Save", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=4, column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=4, column=1, pady=20)
    
    def view_syllabus(self):
        """View syllabus for selected subject"""
        # This would open a detailed view of the syllabus
        messagebox.showinfo("Info", "Would show detailed syllabus view")
    
    def show_exams(self):
        """Show exams and marks"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Exams & Marks Management", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Notebook for tabs
        notebook = ttk.Notebook(self.content_area)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Tab 1: Exams
        exams_tab = tk.Frame(notebook, bg='white')
        notebook.add(exams_tab, text="Exams")
        
        # Tab 2: Marks Entry
        marks_tab = tk.Frame(notebook, bg='white')
        notebook.add(marks_tab, text="Marks Entry")
        
        # Tab 3: Results
        results_tab = tk.Frame(notebook, bg='white')
        notebook.add(results_tab, text="Results")
        
        # Load content for each tab
        self.load_exams_tab(exams_tab)
        self.load_marks_tab(marks_tab)
        self.load_results_tab(results_tab)
    
    def load_exams_tab(self, parent):
        """Load exams tab content"""
        tk.Button(parent, text="➕ Schedule New Exam", 
                 command=self.schedule_exam, bg=self.colors['success'], 
                 fg='white', font=('Arial', 12)).pack(pady=20)
        
        # Exams list
        list_frame = tk.Frame(parent, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tree = ttk.Treeview(list_frame, columns=('ID', 'Exam', 'Subject', 'Class', 'Date', 'Max Marks'), 
                           show='headings', height=10)
        
        for col in ('ID', 'Exam', 'Subject', 'Class', 'Date', 'Max Marks'):
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        self.cursor.execute('''
            SELECT e.exam_id, e.exam_name, s.subject_name, e.class, e.exam_date, e.max_marks
            FROM exams e
            JOIN subjects s ON e.subject_id = s.subject_id
            ORDER BY e.exam_date DESC
        ''')
        
        for exam in self.cursor.fetchall():
            tree.insert('', 'end', values=exam)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def schedule_exam(self):
        """Schedule new exam"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Schedule Exam")
        dialog.geometry("400x400")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Exam Name:").grid(row=0, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=30)
        name_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame, text="Subject:").grid(row=1, column=0, sticky='w', pady=5)
        self.cursor.execute("SELECT subject_name FROM subjects")
        subjects = [row[0] for row in self.cursor.fetchall()]
        subject_combo = ttk.Combobox(form_frame, values=subjects, width=27)
        subject_combo.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Class:").grid(row=2, column=0, sticky='w', pady=5)
        class_combo = ttk.Combobox(form_frame, values=self.classes, width=27)
        class_combo.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="Max Marks:").grid(row=3, column=0, sticky='w', pady=5)
        marks_entry = tk.Entry(form_frame, width=30)
        marks_entry.grid(row=3, column=1, pady=5)
        
        tk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(row=4, column=0, sticky='w', pady=5)
        date_entry = tk.Entry(form_frame, width=30)
        date_entry.grid(row=4, column=1, pady=5)
        
        def save():
            # Get subject_id
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject_combo.get(),))
            subject_id = self.cursor.fetchone()[0]
            
            self.cursor.execute(
                "INSERT INTO exams (exam_name, subject_id, class, max_marks, exam_date, created_by) VALUES (?, ?, ?, ?, ?, ?)",
                (name_entry.get(), subject_id, class_combo.get(), 
                 int(marks_entry.get()), date_entry.get(), self.current_user['id'])
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Exam scheduled!")
            dialog.destroy()
            self.show_exams()
        
        tk.Button(form_frame, text="Save", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=5, column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=5, column=1, pady=20)
    
    def load_marks_tab(self, parent):
        """Load marks entry tab"""
        tk.Label(parent, text="Select Exam:", bg='white', font=('Arial', 12)).pack(pady=10)
        
        self.cursor.execute("SELECT exam_id, exam_name FROM exams")
        exams = self.cursor.fetchall()
        
        if not exams:
            tk.Label(parent, text="No exams scheduled yet", bg='white').pack(pady=20)
            return
        
        exam_dict = {row[1]: row[0] for row in exams}
        
        self.exam_var = tk.StringVar()
        exam_combo = ttk.Combobox(parent, textvariable=self.exam_var, 
                                 values=list(exam_dict.keys()), width=40, state='readonly')
        exam_combo.pack(pady=5)
        
        tk.Button(parent, text="Load Students for Marks Entry", 
                 command=lambda: self.load_students_for_marks(exam_dict[self.exam_var.get()] if self.exam_var.get() in exam_dict else None), 
                 bg=self.colors['primary'], fg='white').pack(pady=20)
        
        # Marks entry frame
        self.marks_entry_frame = tk.Frame(parent, bg='white')
        self.marks_entry_frame.pack(fill=tk.BOTH, expand=True, padx=20)
    
    def load_students_for_marks(self, exam_id):
        """Load students for marks entry"""
        if not exam_id:
            messagebox.showerror("Error", "Please select an exam!")
            return
            
        for widget in self.marks_entry_frame.winfo_children():
            widget.destroy()
        
        # Get exam details
        self.cursor.execute('''
            SELECT e.class, s.subject_name, e.max_marks 
            FROM exams e 
            JOIN subjects s ON e.subject_id = s.subject_id 
            WHERE e.exam_id=?
        ''', (exam_id,))
        
        result = self.cursor.fetchone()
        if not result:
            messagebox.showerror("Error", "Exam not found!")
            return
            
        class_name, subject_name, max_marks = result
        
        # Get students
        self.cursor.execute('''
            SELECT s.student_id, u.full_name, s.roll_no
            FROM students s
            JOIN users u ON s.user_id = u.id
            WHERE s.class=?
            ORDER BY s.roll_no
        ''', (class_name,))
        
        students = self.cursor.fetchall()
        
        if not students:
            tk.Label(self.marks_entry_frame, text="No students found in this class", 
                    bg='white').pack(pady=20)
            return
        
        # Create marks entry table
        tk.Label(self.marks_entry_frame, 
                text=f"Enter Marks for {subject_name} (Max: {max_marks})", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        # Scrollable frame
        canvas = tk.Canvas(self.marks_entry_frame, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.marks_entry_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create entry fields
        self.marks_entries = {}
        for i, (student_id, name, roll_no) in enumerate(students):
            row = tk.Frame(scrollable_frame, bg='white')
            row.pack(fill=tk.X, pady=2)
            
            tk.Label(row, text=f"{roll_no}. {name}", width=30, 
                    bg='white').pack(side=tk.LEFT, padx=5)
            
            marks_var = tk.StringVar()
            entry = tk.Entry(row, textvariable=marks_var, width=10)
            entry.pack(side=tk.LEFT, padx=5)
            
            self.marks_entries[student_id] = marks_var
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Save button
        def save_marks():
            # Get subject_id
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject_name,))
            subject_id = self.cursor.fetchone()[0]
            
            for student_id, marks_var in self.marks_entries.items():
                try:
                    marks = float(marks_var.get() or 0)
                    
                    # Calculate grade
                    percentage = (marks / max_marks) * 100
                    if percentage >= 90:
                        grade = 'A+'
                    elif percentage >= 80:
                        grade = 'A'
                    elif percentage >= 70:
                        grade = 'B'
                    elif percentage >= 60:
                        grade = 'C'
                    elif percentage >= 50:
                        grade = 'D'
                    else:
                        grade = 'F'
                    
                    # Check if marks exist
                    self.cursor.execute('''
                        SELECT mark_id FROM marks 
                        WHERE exam_id=? AND student_id=? AND subject_id=?
                    ''', (exam_id, student_id, subject_id))
                    
                    existing = self.cursor.fetchone()
                    
                    if existing:
                        # Update
                        self.cursor.execute('''
                            UPDATE marks SET marks_obtained=?, grade=?, remarks=?
                            WHERE mark_id=?
                        ''', (marks, grade, '', existing[0]))
                    else:
                        # Insert
                        self.cursor.execute('''
                            INSERT INTO marks (exam_id, student_id, subject_id, marks_obtained, grade, remarks, entered_by)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (exam_id, student_id, subject_id, marks, grade, '', self.current_user['id']))
                        
                except ValueError:
                    continue
            
            self.conn.commit()
            messagebox.showinfo("Success", "Marks saved successfully!")
        
        tk.Button(self.marks_entry_frame, text="💾 Save All Marks", 
                 command=save_marks, bg=self.colors['success'], 
                 fg='white', font=('Arial', 12, 'bold')).pack(pady=20)
    
    def load_results_tab(self, parent):
        """Load results tab"""
        tk.Label(parent, text="Exam Results", font=('Arial', 16, 'bold'), 
                bg='white').pack(pady=10)
        
        # Get all exams
        self.cursor.execute('''
            SELECT e.exam_id, e.exam_name, s.subject_name, e.class, e.exam_date
            FROM exams e
            JOIN subjects s ON e.subject_id = s.subject_id
            ORDER BY e.exam_date DESC
        ''')
        
        exams = self.cursor.fetchall()
        
        if not exams:
            tk.Label(parent, text="No exams found", bg='white').pack(pady=20)
            return
        
        # Create treeview for results
        tree_frame = tk.Frame(parent, bg='white')
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tree = ttk.Treeview(tree_frame, columns=('Exam', 'Subject', 'Class', 'Date', 'Actions'), 
                           show='headings', height=10)
        
        for col in ('Exam', 'Subject', 'Class', 'Date', 'Actions'):
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        for exam_id, exam_name, subject, class_, date in exams:
            tree.insert('', 'end', values=(exam_name, subject, class_, date, "View Results"), 
                       tags=(exam_id,))
        
        def view_results(event):
            item = tree.selection()[0]
            exam_id = tree.item(item, 'tags')[0]
            self.show_exam_results(exam_id)
        
        tree.bind('<Double-1>', view_results)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def show_exam_results(self, exam_id):
        """Show exam results"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Exam Results")
        dialog.geometry("800x500")
        
        # Get exam details
        self.cursor.execute('''
            SELECT e.exam_name, s.subject_name, e.class, e.max_marks
            FROM exams e
            JOIN subjects s ON e.subject_id = s.subject_id
            WHERE e.exam_id=?
        ''', (exam_id,))
        
        exam_name, subject, class_, max_marks = self.cursor.fetchone()
        
        tk.Label(dialog, text=f"Results: {exam_name} - {subject} (Class {class_})", 
                font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Get results
        self.cursor.execute('''
            SELECT u.full_name, s.roll_no, m.marks_obtained, m.grade
            FROM marks m
            JOIN students st ON m.student_id = st.student_id
            JOIN users u ON st.user_id = u.id
            WHERE m.exam_id=?
            ORDER BY s.roll_no
        ''', (exam_id,))
        
        results = self.cursor.fetchall()
        
        if results:
            # Create treeview
            tree_frame = tk.Frame(dialog)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(tree_frame, columns=('Roll No', 'Name', 'Marks', 'Grade', 'Percentage'), 
                               show='headings', height=15)
            
            for col in ('Roll No', 'Name', 'Marks', 'Grade', 'Percentage'):
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            for name, roll_no, marks, grade in results:
                percentage = (marks / max_marks) * 100 if max_marks > 0 else 0
                tree.insert('', 'end', values=(roll_no, name, f"{marks}/{max_marks}", grade, f"{percentage:.1f}%"))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Export button
            tk.Button(dialog, text="Export to CSV", 
                     command=lambda: self.export_results_to_csv(exam_id, results, exam_name, max_marks),
                     bg=self.colors['primary'], fg='white').pack(pady=10)
        else:
            tk.Label(dialog, text="No results available for this exam", 
                    font=('Arial', 14)).pack(pady=50)
    
    def export_results_to_csv(self, exam_id, results, exam_name, max_marks):
        """Export results to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"Results_{exam_name}.csv"
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    import csv
                    writer = csv.writer(f)
                    writer.writerow(['Roll No', 'Name', 'Marks', 'Max Marks', 'Grade', 'Percentage'])
                    
                    for name, roll_no, marks, grade in results:
                        percentage = (marks / max_marks) * 100 if max_marks > 0 else 0
                        writer.writerow([roll_no, name, marks, max_marks, grade, f"{percentage:.1f}%"])
                
                messagebox.showinfo("Success", f"Results exported to {filename}")
                webbrowser.open(filename)
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def show_study_materials(self):
        """Show study materials"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Study Materials", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Upload button
        if self.user_role in ['admin', 'teacher']:
            tk.Button(self.content_area, text="📤 Upload Material", 
                     command=self.upload_material_dialog, bg=self.colors['success'], 
                     fg='white', font=('Arial', 12)).pack(pady=10)
        
        # Materials grid
        materials_frame = tk.Frame(self.content_area, bg='white')
        materials_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Load materials
        self.cursor.execute('''
            SELECT sm.title, sm.type, sm.upload_date, s.subject_name, u.full_name
            FROM study_materials sm
            LEFT JOIN subjects s ON sm.subject_id = s.subject_id
            JOIN users u ON sm.uploaded_by = u.id
            ORDER BY sm.upload_date DESC
            LIMIT 12
        ''')
        
        materials = self.cursor.fetchall()
        
        # Display in grid
        row, col = 0, 0
        for title, type_, date, subject, uploader in materials:
            card = tk.Frame(materials_frame, bg='white', relief=tk.RAISED, bd=1)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Icon based on type
            icons = {'pdf': '📕', 'doc': '📝', 'video': '🎬', 'presentation': '📊'}
            icon = icons.get(type_, '📄')
            
            tk.Label(card, text=icon, font=('Arial', 24), bg='white').pack(pady=(10,5))
            tk.Label(card, text=title[:20] + ('...' if len(title) > 20 else ''), 
                    font=('Arial', 10, 'bold'), bg='white').pack(pady=5)
            
            if subject:
                tk.Label(card, text=subject, font=('Arial', 9), 
                        bg='white', fg='gray').pack()
            
            tk.Label(card, text=f"By: {uploader}", font=('Arial', 8), 
                    bg='white', fg='gray').pack()
            tk.Label(card, text=date[:10], font=('Arial', 8), 
                    bg='white', fg='gray').pack(pady=(0,10))
            
            tk.Button(card, text="Download", 
                     command=lambda t=title: self.download_material(t),
                     bg=self.colors['primary'], fg='white', font=('Arial', 9)).pack(pady=5)
            
            col += 1
            if col > 3:
                col = 0
                row += 1
        
        for i in range(4):
            materials_frame.grid_columnconfigure(i, weight=1)
    
    def upload_material_dialog(self):
        """Upload study material dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Upload Study Material")
        dialog.geometry("400x400")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Title:").grid(row=0, column=0, sticky='w', pady=5)
        title_entry = tk.Entry(form_frame, width=30)
        title_entry.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame, text="Subject:").grid(row=1, column=0, sticky='w', pady=5)
        self.cursor.execute("SELECT subject_name FROM subjects")
        subjects = [row[0] for row in self.cursor.fetchall()]
        subject_combo = ttk.Combobox(form_frame, values=subjects, width=27)
        subject_combo.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Type:").grid(row=2, column=0, sticky='w', pady=5)
        type_combo = ttk.Combobox(form_frame, values=['pdf', 'doc', 'video', 'presentation'], 
                                 width=27, state='readonly')
        type_combo.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="File:").grid(row=3, column=0, sticky='w', pady=5)
        file_frame = tk.Frame(form_frame)
        file_frame.grid(row=3, column=1, pady=5, sticky='w')
        
        file_var = tk.StringVar()
        file_entry = tk.Entry(file_frame, textvariable=file_var, width=25)
        file_entry.pack(side=tk.LEFT)
        
        def browse():
            filename = filedialog.askopenfilename()
            if filename:
                file_var.set(filename)
        
        tk.Button(file_frame, text="Browse", command=browse).pack(side=tk.LEFT, padx=5)
        
        def save():
            # Get subject_id
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject_combo.get(),))
            result = self.cursor.fetchone()
            subject_id = result[0] if result else None
            
            self.cursor.execute(
                "INSERT INTO study_materials (subject_id, title, type, file_path, uploaded_by) VALUES (?, ?, ?, ?, ?)",
                (subject_id, title_entry.get(), type_combo.get(), 
                 file_var.get(), self.current_user['id'])
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Material uploaded!")
            dialog.destroy()
            self.show_study_materials()
        
        tk.Button(form_frame, text="Upload", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=4, column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=4, column=1, pady=20)
    
    def download_material(self, title):
        """Download material (simulated)"""
        messagebox.showinfo("Download", f"Would download: {title}")
    
    def show_questions(self):
        """Show questions bank"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Questions Bank", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Add question button
        if self.user_role in ['admin', 'teacher']:
            tk.Button(self.content_area, text="➕ Add Question", 
                     command=self.add_question_dialog, bg=self.colors['success'], 
                     fg='white').pack(pady=10)
        
        # Questions list
        list_frame = tk.Frame(self.content_area, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tree = ttk.Treeview(list_frame, columns=('ID', 'Question', 'Subject', 'Chapter', 'Marks', 'Difficulty'), 
                           show='headings', height=15)
        
        for col in ('ID', 'Question', 'Subject', 'Chapter', 'Marks', 'Difficulty'):
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        self.cursor.execute('''
            SELECT q.question_id, q.question, s.subject_name, q.chapter, q.marks, q.difficulty
            FROM questions q
            LEFT JOIN subjects s ON q.subject_id = s.subject_id
            ORDER BY q.question_id DESC
            LIMIT 50
        ''')
        
        for q in self.cursor.fetchall():
            # Truncate long questions
            question = q[1]
            if len(question) > 50:
                question = question[:50] + "..."
            tree.insert('', 'end', values=(q[0], question, q[2], q[3], q[4], q[5]))
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def add_question_dialog(self):
        """Add question dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Question")
        dialog.geometry("500x500")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Subject:").grid(row=0, column=0, sticky='w', pady=5)
        self.cursor.execute("SELECT subject_name FROM subjects")
        subjects = [row[0] for row in self.cursor.fetchall()]
        subject_combo = ttk.Combobox(form_frame, values=subjects, width=40)
        subject_combo.grid(row=0, column=1, pady=5)
        
        tk.Label(form_frame, text="Chapter:").grid(row=1, column=0, sticky='w', pady=5)
        chapter_entry = tk.Entry(form_frame, width=40)
        chapter_entry.grid(row=1, column=1, pady=5)
        
        tk.Label(form_frame, text="Question:").grid(row=2, column=0, sticky='w', pady=5)
        question_text = tk.Text(form_frame, width=40, height=5)
        question_text.grid(row=2, column=1, pady=5)
        
        tk.Label(form_frame, text="Options (for MCQ, comma separated):").grid(row=3, column=0, sticky='w', pady=5)
        options_entry = tk.Entry(form_frame, width=40)
        options_entry.grid(row=3, column=1, pady=5)
        
        tk.Label(form_frame, text="Correct Answer:").grid(row=4, column=0, sticky='w', pady=5)
        answer_entry = tk.Entry(form_frame, width=40)
        answer_entry.grid(row=4, column=1, pady=5)
        
        tk.Label(form_frame, text="Marks:").grid(row=5, column=0, sticky='w', pady=5)
        marks_entry = tk.Entry(form_frame, width=40)
        marks_entry.grid(row=5, column=1, pady=5)
        
        tk.Label(form_frame, text="Difficulty:").grid(row=6, column=0, sticky='w', pady=5)
        difficulty_combo = ttk.Combobox(form_frame, values=['Easy', 'Medium', 'Hard'], 
                                       width=37, state='readonly')
        difficulty_combo.grid(row=6, column=1, pady=5)
        
        def save():
            # Get subject_id
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject_combo.get(),))
            result = self.cursor.fetchone()
            if not result:
                messagebox.showerror("Error", "Please select a subject!")
                return
                
            subject_id = result[0]
            
            self.cursor.execute(
                """INSERT INTO questions (subject_id, chapter, question, options, 
                   correct_answer, marks, difficulty, created_by) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (subject_id, chapter_entry.get(), question_text.get("1.0", "end-1c"),
                 options_entry.get(), answer_entry.get(), int(marks_entry.get()),
                 difficulty_combo.get(), self.current_user['id'])
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Question added!")
            dialog.destroy()
            self.show_questions()
        
        tk.Button(form_frame, text="Save", command=save, 
                 bg=self.colors['success'], fg='white').grid(row=7, column=0, pady=20)
        tk.Button(form_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white').grid(row=7, column=1, pady=20)
    
    def show_attendance(self):
        """Show attendance management"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Attendance Management", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Date selection
        date_frame = tk.Frame(self.content_area, bg='white')
        date_frame.pack(pady=10)
        
        tk.Label(date_frame, text="Date (YYYY-MM-DD):", bg='white').pack(side=tk.LEFT)
        date_entry = tk.Entry(date_entry, width=15)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        date_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(date_frame, text="Class:", bg='white').pack(side=tk.LEFT, padx=(20,5))
        class_combo = ttk.Combobox(date_frame, values=self.classes, width=10, state='readonly')
        class_combo.pack(side=tk.LEFT)
        
        tk.Label(date_frame, text="Section:", bg='white').pack(side=tk.LEFT, padx=(20,5))
        section_combo = ttk.Combobox(date_frame, values=self.sections, width=5, state='readonly')
        section_combo.pack(side=tk.LEFT)
        
        def load():
            self.load_attendance_for_class(date_entry.get(), class_combo.get(), section_combo.get())
        
        tk.Button(date_frame, text="Load Students", command=load, 
                 bg=self.colors['primary'], fg='white').pack(side=tk.LEFT, padx=20)
        
        # Attendance frame
        self.attendance_frame = tk.Frame(self.content_area, bg='white')
        self.attendance_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    
    def load_attendance_for_class(self, date, class_, section):
        """Load students for attendance"""
        for widget in self.attendance_frame.winfo_children():
            widget.destroy()
        
        if not all([date, class_, section]):
            messagebox.showerror("Error", "Please fill all fields!")
            return
        
        # Get students
        self.cursor.execute('''
            SELECT s.student_id, u.full_name, s.roll_no
            FROM students s
            JOIN users u ON s.user_id = u.id
            WHERE s.class=? AND s.section=?
            ORDER BY s.roll_no
        ''', (class_, section))
        
        students = self.cursor.fetchall()
        
        if not students:
            tk.Label(self.attendance_frame, text="No students found", 
                    bg='white').pack(pady=20)
            return
        
        tk.Label(self.attendance_frame, text=f"Mark Attendance for {date}", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        # Scrollable frame
        canvas = tk.Canvas(self.attendance_frame, bg='white', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.attendance_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create attendance widgets
        self.attendance_vars = {}
        for i, (student_id, name, roll_no) in enumerate(students):
            row = tk.Frame(scrollable_frame, bg='white')
            row.pack(fill=tk.X, pady=2)
            
            tk.Label(row, text=f"{roll_no}. {name}", width=30, 
                    bg='white').pack(side=tk.LEFT, padx=5)
            
            status_var = tk.StringVar(value='Present')
            tk.Radiobutton(row, text="Present", variable=status_var, 
                          value='Present', bg='white').pack(side=tk.LEFT, padx=5)
            tk.Radiobutton(row, text="Absent", variable=status_var, 
                          value='Absent', bg='white').pack(side=tk.LEFT, padx=5)
            tk.Radiobutton(row, text="Late", variable=status_var, 
                          value='Late', bg='white').pack(side=tk.LEFT, padx=5)
            
            self.attendance_vars[student_id] = status_var
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def save_attendance():
            for student_id, status_var in self.attendance_vars.items():
                # Check if attendance already marked
                self.cursor.execute('''
                    SELECT attendance_id FROM attendance 
                    WHERE student_id=? AND date=?
                ''', (student_id, date))
                
                existing = self.cursor.fetchone()
                
                if existing:
                    # Update
                    self.cursor.execute('''
                        UPDATE attendance SET status=?, marked_by=?
                        WHERE attendance_id=?
                    ''', (status_var.get(), self.current_user['id'], existing[0]))
                else:
                    # Insert
                    self.cursor.execute('''
                        INSERT INTO attendance (student_id, date, status, marked_by)
                        VALUES (?, ?, ?, ?)
                    ''', (student_id, date, status_var.get(), self.current_user['id']))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Attendance saved successfully!")
        
        tk.Button(self.attendance_frame, text="💾 Save Attendance", 
                 command=save_attendance, bg=self.colors['success'], 
                 fg='white', font=('Arial', 12, 'bold')).pack(pady=20)
    
    def show_practice_tests(self):
        """Show practice tests for students"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Practice Tests", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Get student_id
        self.cursor.execute("SELECT student_id FROM students WHERE user_id=?", 
                          (self.current_user['id'],))
        result = self.cursor.fetchone()
        if not result:
            tk.Label(self.content_area, text="Student record not found", 
                    bg='white').pack(pady=50)
            return
            
        student_id = result[0]
        
        # Previous test results
        tk.Label(self.content_area, text="Previous Test Results", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        self.cursor.execute('''
            SELECT pt.score, pt.total_questions, pt.date, s.subject_name
            FROM practice_tests pt
            JOIN subjects s ON pt.subject_id = s.subject_id
            WHERE pt.student_id=?
            ORDER BY pt.date DESC
            LIMIT 5
        ''', (student_id,))
        
        results = self.cursor.fetchall()
        
        if results:
            for score, total, date, subject in results:
                percentage = (score / total * 100) if total > 0 else 0
                result_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=1)
                result_frame.pack(fill=tk.X, padx=50, pady=2)
                
                tk.Label(result_frame, text=f"{subject}: {score}/{total} ({percentage:.1f}%)", 
                        bg='white', font=('Arial', 11)).pack(side=tk.LEFT, padx=10, pady=5)
                tk.Label(result_frame, text=date[:10], bg='white', 
                        font=('Arial', 9), fg='gray').pack(side=tk.RIGHT, padx=10)
        else:
            tk.Label(self.content_area, text="No test results yet", 
                    bg='white', fg='gray').pack(pady=10)
        
        # Start new test button
        tk.Button(self.content_area, text="🧪 Start New Practice Test", 
                 command=self.start_practice_test_dialog, bg=self.colors['success'], 
                 fg='white', font=('Arial', 14, 'bold'), height=2).pack(pady=30)
    
    def start_practice_test_dialog(self):
        """Start practice test dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Practice Test Configuration")
        dialog.geometry("400x300")
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Subject:").pack(pady=5)
        self.cursor.execute("SELECT subject_name FROM subjects")
        subjects = [row[0] for row in self.cursor.fetchall()]
        subject_combo = ttk.Combobox(form_frame, values=subjects, width=30, state='readonly')
        subject_combo.pack(pady=5)
        
        tk.Label(form_frame, text="Number of Questions:").pack(pady=5)
        questions_var = tk.StringVar(value="10")
        questions_spin = tk.Spinbox(form_frame, from_=5, to=50, textvariable=questions_var, width=10)
        questions_spin.pack(pady=5)
        
        tk.Label(form_frame, text="Difficulty:").pack(pady=5)
        difficulty_combo = ttk.Combobox(form_frame, values=['Easy', 'Medium', 'Hard', 'Mixed'], 
                                       width=15, state='readonly')
        difficulty_combo.set('Mixed')
        difficulty_combo.pack(pady=5)
        
        def start():
            subject = subject_combo.get()
            num_questions = int(questions_var.get())
            difficulty = difficulty_combo.get()
            
            if not subject:
                messagebox.showerror("Error", "Please select a subject!")
                return
            
            # Get questions
            query = '''
                SELECT question_id, question, options, correct_answer, marks
                FROM questions q
                JOIN subjects s ON q.subject_id = s.subject_id
                WHERE s.subject_name=?
            '''
            params = [subject]
            
            if difficulty != 'Mixed':
                query += " AND q.difficulty=?"
                params.append(difficulty)
            
            query += " ORDER BY RANDOM() LIMIT ?"
            params.append(num_questions)
            
            self.cursor.execute(query, params)
            questions = self.cursor.fetchall()
            
            if len(questions) < num_questions:
                messagebox.showwarning("Warning", 
                                     f"Only {len(questions)} questions available. Starting with available questions.")
            
            if questions:
                dialog.destroy()
                self.take_practice_test(subject, questions)
            else:
                messagebox.showerror("Error", "No questions available for this subject!")
        
        tk.Button(form_frame, text="Start Test", command=start, 
                 bg=self.colors['success'], fg='white').pack(pady=20)
    
    def take_practice_test(self, subject, questions):
        """Take practice test"""
        test_window = tk.Toplevel(self.root)
        test_window.title(f"Practice Test - {subject}")
        test_window.geometry("800x600")
        
        # Timer (5 minutes)
        time_left = 300  # 5 minutes in seconds
        timer_label = tk.Label(test_window, text=f"Time: 05:00", 
                              font=('Arial', 14, 'bold'), fg='red')
        timer_label.pack(pady=10)
        
        # Update timer
        def update_timer():
            nonlocal time_left
            if time_left > 0:
                time_left -= 1
                minutes = time_left // 60
                seconds = time_left % 60
                timer_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
                test_window.after(1000, update_timer)
            else:
                messagebox.showinfo("Time's Up", "Time is up! Submitting your test.")
                submit_test()
        
        # Start timer
        update_timer()
        
        # Questions notebook
        notebook = ttk.Notebook(test_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        answers = {}
        
        for i, (q_id, question, options, correct_answer, marks) in enumerate(questions):
            tab = tk.Frame(notebook)
            notebook.add(tab, text=f"Q{i+1}")
            
            tk.Label(tab, text=f"Question {i+1} ({marks} marks):", 
                    font=('Arial', 12, 'bold')).pack(anchor='w', pady=10)
            
            tk.Label(tab, text=question, font=('Arial', 11), 
                    wraplength=700, justify='left').pack(anchor='w', pady=5)
            
            if options:
                # MCQ
                options_list = options.split(',')
                answer_var = tk.StringVar()
                for opt in options_list:
                    tk.Radiobutton(tab, text=opt, variable=answer_var, 
                                  value=opt).pack(anchor='w', pady=2)
                answers[q_id] = answer_var
            else:
                # Short answer
                answer_entry = tk.Entry(tab, width=50)
                answer_entry.pack(pady=10)
                answers[q_id] = answer_entry
        
        def submit_test():
            # Calculate score
            correct = 0
            total_marks = 0
            
            for q_id, (_, _, _, correct_answer, marks) in enumerate(questions):
                user_input = answers.get(q_id)
                
                if isinstance(user_input, tk.StringVar):
                    user_answer = user_input.get()
                elif isinstance(user_input, tk.Entry):
                    user_answer = user_input.get()
                else:
                    user_answer = ""
                
                # Simple exact match for demo
                if user_answer.strip().lower() == correct_answer.strip().lower():
                    correct += 1
                    total_marks += marks
            
            # Save result
            self.cursor.execute("SELECT student_id FROM students WHERE user_id=?", 
                              (self.current_user['id'],))
            student_id = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject,))
            subject_id = self.cursor.fetchone()[0]
            
            elapsed_time = 300 - time_left
            
            self.cursor.execute(
                "INSERT INTO practice_tests (student_id, subject_id, score, total_questions, time_taken) VALUES (?, ?, ?, ?, ?)",
                (student_id, subject_id, total_marks, len(questions), elapsed_time)
            )
            self.conn.commit()
            
            # Show results
            test_window.destroy()
            
            result_window = tk.Toplevel(self.root)
            result_window.title("Test Results")
            result_window.geometry("400x300")
            
            percentage = (total_marks / sum(q[4] for q in questions) * 100) if questions else 0
            
            tk.Label(result_window, text="Test Results", 
                    font=('Arial', 20, 'bold')).pack(pady=20)
            
            tk.Label(result_window, text=f"Subject: {subject}", 
                    font=('Arial', 14)).pack(pady=5)
            
            tk.Label(result_window, text=f"Score: {total_marks}/{sum(q[4] for q in questions)}", 
                    font=('Arial', 16)).pack(pady=5)
            
            tk.Label(result_window, text=f"Percentage: {percentage:.1f}%", 
                    font=('Arial', 16, 'bold'), 
                    fg='green' if percentage >= 50 else 'red').pack(pady=10)
            
            tk.Button(result_window, text="Close", command=result_window.destroy,
                     bg=self.colors['primary'], fg='white').pack(pady=20)
        
        tk.Button(test_window, text="Submit Test", command=submit_test, 
                 bg=self.colors['success'], fg='white', 
                 font=('Arial', 12, 'bold')).pack(pady=20)
    
    def track_progress(self):
        """Track study progress"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Study Progress Tracking", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Get student_id
        self.cursor.execute("SELECT student_id FROM students WHERE user_id=?", 
                          (self.current_user['id'],))
        result = self.cursor.fetchone()
        if not result:
            tk.Label(self.content_area, text="Student record not found", 
                    bg='white').pack(pady=50)
            return
            
        student_id = result[0]
        
        # Add progress entry
        add_frame = tk.Frame(self.content_area, bg='white', relief=tk.GROOVE, bd=2)
        add_frame.pack(pady=10, padx=50, fill=tk.X)
        
        tk.Label(add_frame, text="Add Progress Entry", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        tk.Label(add_frame, text="Subject:", bg='white').pack(pady=5)
        self.cursor.execute("SELECT subject_name FROM subjects")
        subjects = [row[0] for row in self.cursor.fetchall()]
        subject_combo = ttk.Combobox(add_frame, values=subjects, width=30)
        subject_combo.pack(pady=5)
        
        tk.Label(add_frame, text="Date (YYYY-MM-DD):", bg='white').pack(pady=5)
        date_entry = tk.Entry(add_frame, width=30)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        date_entry.pack(pady=5)
        
        tk.Label(add_frame, text="Hours Studied:", bg='white').pack(pady=5)
        hours_entry = tk.Entry(add_frame, width=30)
        hours_entry.pack(pady=5)
        
        tk.Label(add_frame, text="Topics Covered:", bg='white').pack(pady=5)
        topics_entry = tk.Entry(add_frame, width=30)
        topics_entry.pack(pady=5)
        
        tk.Label(add_frame, text="Notes:", bg='white').pack(pady=5)
        notes_entry = tk.Text(add_frame, width=40, height=3)
        notes_entry.pack(pady=5)
        
        def save_progress():
            # Get subject_id
            self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name=?", 
                              (subject_combo.get(),))
            result = self.cursor.fetchone()
            
            if not result:
                messagebox.showerror("Error", "Please select a subject!")
                return
            
            subject_id = result[0]
            
            self.cursor.execute(
                "INSERT INTO progress (student_id, subject_id, date, hours_studied, topics_covered, notes) VALUES (?, ?, ?, ?, ?, ?)",
                (student_id, subject_id, date_entry.get(), float(hours_entry.get() or 0),
                 topics_entry.get(), notes_entry.get("1.0", "end-1c"))
            )
            self.conn.commit()
            messagebox.showinfo("Success", "Progress saved!")
            
            # Clear form
            hours_entry.delete(0, tk.END)
            topics_entry.delete(0, tk.END)
            notes_entry.delete("1.0", tk.END)
            
            # Refresh progress display
            self.show_progress_chart(student_id)
        
        tk.Button(add_frame, text="Save Progress", command=save_progress, 
                 bg=self.colors['success'], fg='white').pack(pady=10)
        
        # Progress chart
        chart_frame = tk.Frame(self.content_area, bg='white')
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.show_progress_chart(student_id, chart_frame)
    
    def show_progress_chart(self, student_id, parent):
        """Show progress chart"""
        # Get progress data
        self.cursor.execute('''
            SELECT s.subject_name, SUM(p.hours_studied) as total_hours
            FROM progress p
            JOIN subjects s ON p.subject_id = s.subject_id
            WHERE p.student_id=?
            GROUP BY s.subject_name
            ORDER BY total_hours DESC
            LIMIT 5
        ''', (student_id,))
        
        data = self.cursor.fetchall()
        
        if data:
            subjects = [row[0] for row in data]
            hours = [row[1] for row in data]
            
            # Create chart
            fig, ax = plt.subplots(figsize=(8, 5))
            bars = ax.bar(subjects, hours, color=plt.cm.Set3(range(len(subjects))))
            
            ax.set_xlabel('Subjects')
            ax.set_ylabel('Hours Studied')
            ax.set_title('Study Progress by Subject')
            
            # Add value labels
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{height:.1f}', ha='center', va='bottom')
            
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            # Embed in tkinter
            canvas = FigureCanvasTkAgg(fig, parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            tk.Label(parent, text="No progress data yet. Start tracking your study!", 
                    bg='white', font=('Arial', 14)).pack(pady=50)
    
    def show_reports(self):
        """Show reports"""
        self.clear_content()
        
        tk.Label(self.content_area, text="Reports & Analytics", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Report options
        options_frame = tk.Frame(self.content_area, bg='white')
        options_frame.pack(pady=20, padx=50)
        
        reports = [
            ("📊 Student Performance Report", self.generate_student_report),
            ("📈 Class Performance Analysis", self.generate_class_report),
            ("📋 Attendance Report", self.generate_attendance_report),
            ("🎯 Progress Report", self.generate_progress_report),
            ("📄 Exam Result Sheet", self.generate_exam_report)
        ]
        
        for text, command in reports:
            btn = tk.Button(options_frame, text=text, command=command,
                          bg=self.colors['light'], fg=self.colors['dark'],
                          font=('Arial', 12), width=30, height=2)
            btn.pack(pady=5)
    
    def generate_student_report(self):
        """Generate student report"""
        # Select student
        self.cursor.execute('''
            SELECT s.student_id, u.full_name, s.class, s.section 
            FROM students s
            JOIN users u ON s.user_id = u.id
            ORDER BY s.class, s.roll_no
        ''')
        
        students = self.cursor.fetchall()
        
        if not students:
            messagebox.showinfo("Info", "No students found!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Generate Student Report")
        dialog.geometry("300x200")
        
        tk.Label(dialog, text="Select Student:").pack(pady=10)
        
        student_dict = {f"{name} - {class_}{section}": sid for sid, name, class_, section in students}
        student_var = tk.StringVar()
        student_combo = ttk.Combobox(dialog, textvariable=student_var, 
                                    values=list(student_dict.keys()), width=30)
        student_combo.pack(pady=10)
        
        def generate():
            student_key = student_var.get()
            if not student_key:
                return
            
            student_id = student_dict[student_key]
            
            # Get student details
            self.cursor.execute('''
                SELECT u.full_name, s.class, s.section, s.roll_no, 
                       s.father_name, s.mother_name, s.phone
                FROM students s
                JOIN users u ON s.user_id = u.id
                WHERE s.student_id=?
            ''', (student_id,))
            
            student = self.cursor.fetchone()
            
            # Get marks
            self.cursor.execute('''
                SELECT s.subject_name, m.marks_obtained, e.max_marks, m.grade, e.exam_name
                FROM marks m
                JOIN subjects s ON m.subject_id = s.subject_id
                JOIN exams e ON m.exam_id = e.exam_id
                WHERE m.student_id=?
                ORDER BY e.exam_date DESC
            ''', (student_id,))
            
            marks = self.cursor.fetchall()
            
            # Create PDF report
            self.create_pdf_report(student, marks)
            dialog.destroy()
        
        tk.Button(dialog, text="Generate PDF Report", command=generate,
                 bg=self.colors['success'], fg='white').pack(pady=20)
    
    def create_pdf_report(self, student, marks):
        """Create PDF report"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Student_Report_{student[0]}.pdf"
            )
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title = Paragraph(f"Student Report Card", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # Student info
            info = f"""
            <b>Student Name:</b> {student[0]}<br/>
            <b>Class/Section:</b> {student[1]}-{student[2]}<br/>
            <b>Roll No:</b> {student[3]}<br/>
            <b>Father's Name:</b> {student[4]}<br/>
            <b>Mother's Name:</b> {student[5]}<br/>
            <b>Contact:</b> {student[6]}<br/>
            <b>Date:</b> {datetime.now().strftime('%Y-%m-%d')}
            """
            
            story.append(Paragraph(info, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Marks section
            if marks:
                marks_title = Paragraph("<b>Exam Results</b>", styles['Heading2'])
                story.append(marks_title)
                story.append(Spacer(1, 12))
                
                for subject, obtained, max_marks, grade, exam in marks:
                    mark_info = f"""
                    <b>{subject}</b> ({exam})<br/>
                    Marks: {obtained}/{max_marks} | Grade: {grade} | Percentage: {(obtained/max_marks*100):.1f}%<br/>
                    """
                    story.append(Paragraph(mark_info, styles['Normal']))
                    story.append(Spacer(1, 8))
            else:
                story.append(Paragraph("No marks available", styles['Normal']))
            
            # Build PDF
            doc.build(story)
            messagebox.showinfo("Success", f"Report generated: {filename}")
            webbrowser.open(filename)
            
        except ImportError:
            messagebox.showwarning("Warning", "ReportLab not installed. Install with: pip install reportlab")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    # Placeholder methods for other features
    def show_my_students(self):
        self.clear_content()
        tk.Label(self.content_area, text="My Students", font=('Arial', 24, 'bold'), bg='white').pack(pady=50)
    
    def enter_marks(self):
        self.show_exams()
        # Switch to marks tab
        pass
    
    def mark_attendance(self):
        self.show_attendance()
    
    def generate_student_reports(self):
        self.generate_student_report()
    
    def show_student_dashboard(self):
        self.show_dashboard_content()
    
    def show_my_subjects(self):
        self.clear_content()
        tk.Label(self.content_area, text="My Subjects", font=('Arial', 24, 'bold'), bg='white').pack(pady=50)
    
    def show_my_marks(self):
        self.clear_content()
        tk.Label(self.content_area, text="My Marks", font=('Arial', 24, 'bold'), bg='white').pack(pady=50)
    
    def show_available_materials(self):
        self.show_study_materials()
    
    def take_practice_test(self):
        self.show_practice_tests()
    
    def show_my_attendance(self):
        self.clear_content()
        tk.Label(self.content_area, text="My Attendance", font=('Arial', 24, 'bold'), bg='white').pack(pady=50)
    
    def show_settings(self):
        self.clear_content()
        tk.Label(self.content_area, text="Settings", font=('Arial', 24, 'bold'), bg='white').pack(pady=50)
    
    def generate_class_report(self):
        messagebox.showinfo("Info", "Class report generation would be implemented here")
    
    def generate_attendance_report(self):
        messagebox.showinfo("Info", "Attendance report generation would be implemented here")
    
    def generate_progress_report(self):
        messagebox.showinfo("Info", "Progress report generation would be implemented here")
    
    def generate_exam_report(self):
        messagebox.showinfo("Info", "Exam report generation would be implemented here")
    
    def generate_report(self):
        self.show_reports()
    
    def upload_material(self):
        self.upload_material_dialog()
    
    def add_question(self):
        self.add_question_dialog()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = CompleteEducationalSystem(root)
    app.run()