import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
import csv
import math
import sqlite3
import hashlib
import uuid
import calendar
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from PIL import Image as PILImage, ImageDraw, ImageFont, ImageTk
import matplotlib
matplotlib.use('Agg')
import io
import base64
import webbrowser
import threading
import time
from collections import defaultdict, Counter
import statistics

class CompleteEducationalSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Complete Educational Management System")
        self.root.geometry("1600x900")
        
        # Set application icon
        try:
            self.root.iconbitmap('edu_icon.ico')
        except:
            pass
        
        # Database connection
        self.db_path = 'educational_system.db'
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Create all tables
        self.create_database_tables()
        
        # Application data structures
        self.current_user = None
        self.user_role = None  # admin, teacher, student
        
        # Subjects configuration
        self.subjects = {
            'Mathematics': ['Algebra', 'Geometry', 'Calculus', 'Statistics'],
            'Science': ['Physics', 'Chemistry', 'Biology', 'Environmental Science'],
            'English': ['Grammar', 'Literature', 'Writing', 'Comprehension'],
            'Social Studies': ['History', 'Geography', 'Civics', 'Economics'],
            'Computer Science': ['Programming', 'Database', 'Networking', 'Web Development'],
            'Languages': ['Hindi', 'French', 'Spanish', 'Sanskrit']
        }
        
        # Grading system
        self.grading_scale = {
            'A+': {'min': 95, 'max': 100, 'grade_point': 10.0, 'remark': 'Outstanding'},
            'A': {'min': 90, 'max': 94, 'grade_point': 9.0, 'remark': 'Excellent'},
            'A-': {'min': 85, 'max': 89, 'grade_point': 8.5, 'remark': 'Very Good'},
            'B+': {'min': 80, 'max': 84, 'grade_point': 8.0, 'remark': 'Good'},
            'B': {'min': 75, 'max': 79, 'grade_point': 7.5, 'remark': 'Above Average'},
            'B-': {'min': 70, 'max': 74, 'grade_point': 7.0, 'remark': 'Average'},
            'C+': {'min': 65, 'max': 69, 'grade_point': 6.5, 'remark': 'Below Average'},
            'C': {'min': 60, 'max': 64, 'grade_point': 6.0, 'remark': 'Satisfactory'},
            'D': {'min': 50, 'max': 59, 'grade_point': 5.0, 'remark': 'Needs Improvement'},
            'F': {'min': 0, 'max': 49, 'grade_point': 0.0, 'remark': 'Fail'}
        }
        
        # Exam types
        self.exam_types = ['Unit Test', 'Mid-Term', 'Final Exam', 'Quiz', 'Assignment', 'Project']
        
        # Academic terms
        self.academic_terms = ['2024-25 Term 1', '2024-25 Term 2', '2024-25 Term 3']
        
        # Colors for UI
        self.colors = {
            'primary': '#1a237e',
            'secondary': '#283593',
            'accent': '#3949ab',
            'success': '#2e7d32',
            'warning': '#f57c00',
            'danger': '#c62828',
            'info': '#0277bd',
            'light': '#f5f5f5',
            'dark': '#212121',
            'background': '#ffffff'
        }
        
        # Load initial data
        self.load_initial_data()
        
        # Setup UI
        self.setup_ui()
        
    def create_database_tables(self):
        """Create all necessary database tables"""
        
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'teacher', 'student', 'parent')),
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active INTEGER DEFAULT 1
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
                emergency_contact TEXT,
                blood_group TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Teachers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                employee_id TEXT UNIQUE,
                qualification TEXT,
                specialization TEXT,
                joining_date DATE,
                subjects TEXT,  -- JSON string of subjects taught
                experience_years INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Subjects table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_code TEXT UNIQUE,
                subject_name TEXT NOT NULL,
                department TEXT,
                credits INTEGER DEFAULT 3,
                syllabus_file TEXT,
                description TEXT
            )
        ''')
        
        # Syllabus table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS syllabus (
                syllabus_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                class TEXT,
                term TEXT,
                chapter_no INTEGER,
                chapter_title TEXT,
                topics TEXT,  -- JSON array of topics
                learning_objectives TEXT,
                duration_weeks INTEGER,
                weightage_percent INTEGER,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Study Materials table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_materials (
                material_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                title TEXT NOT NULL,
                material_type TEXT CHECK(material_type IN ('textbook', 'notes', 'video', 'presentation', 'question_paper', 'solution')),
                file_path TEXT,
                file_type TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                uploaded_by INTEGER,
                description TEXT,
                tags TEXT,  -- JSON array
                download_count INTEGER DEFAULT 0,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
                FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
            )
        ''')
        
        # Questions Bank table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions_bank (
                question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                chapter_id INTEGER,
                question_text TEXT NOT NULL,
                question_type TEXT CHECK(question_type IN ('mcq', 'short', 'long', 'true_false', 'fill_blanks')),
                options TEXT,  -- JSON array for MCQ
                correct_answer TEXT,
                marks INTEGER,
                difficulty TEXT CHECK(difficulty IN ('easy', 'medium', 'hard')),
                created_by INTEGER,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        ''')
        
        # Exams table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exams (
                exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_name TEXT NOT NULL,
                exam_type TEXT,
                subject_id INTEGER,
                class TEXT,
                max_marks INTEGER,
                passing_marks INTEGER,
                exam_date DATE,
                duration_minutes INTEGER,
                syllabus_coverage TEXT,
                conducted_by INTEGER,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
                FOREIGN KEY (conducted_by) REFERENCES users(user_id)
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
                total_marks REAL,
                percentage REAL,
                grade TEXT,
                remarks TEXT,
                entered_by INTEGER,
                entry_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (exam_id) REFERENCES exams(exam_id),
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
                FOREIGN KEY (entered_by) REFERENCES users(user_id)
            )
        ''')
        
        # Attendance table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date DATE,
                subject_id INTEGER,
                status TEXT CHECK(status IN ('present', 'absent', 'late', 'half_day')),
                remark TEXT,
                marked_by INTEGER,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
                FOREIGN KEY (marked_by) REFERENCES users(user_id)
            )
        ''')
        
        # Practice Tests table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS practice_tests (
                practice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                subject_id INTEGER,
                test_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_questions INTEGER,
                correct_answers INTEGER,
                score REAL,
                time_taken_seconds INTEGER,
                topics_covered TEXT,  -- JSON array
                weak_areas TEXT,  -- JSON array
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Progress tracking table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS progress_tracking (
                progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                subject_id INTEGER,
                date DATE,
                hours_studied REAL,
                topics_covered TEXT,
                self_assessment_score INTEGER,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
            )
        ''')
        
        # Reports table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                term TEXT,
                generated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                report_type TEXT,
                file_path TEXT,
                overall_percentage REAL,
                overall_grade TEXT,
                teacher_remarks TEXT,
                principal_remarks TEXT,
                generated_by INTEGER,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (generated_by) REFERENCES users(user_id)
            )
        ''')
        
        self.conn.commit()
        
        # Create default admin user
        self.create_default_admin()
    
    def create_default_admin(self):
        """Create default admin user if not exists"""
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if self.cursor.fetchone()[0] == 0:
            password_hash = self.hash_password('admin123')
            self.cursor.execute('''
                INSERT INTO users (username, password_hash, role, full_name, email)
                VALUES (?, ?, 'admin', 'System Administrator', 'admin@school.edu')
            ''', ('admin', password_hash))
            self.conn.commit()
    
    def hash_password(self, password):
        """Hash password for storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_initial_data(self):
        """Load initial sample data"""
        # Load sample subjects
        for subject_name, chapters in self.subjects.items():
            self.cursor.execute('''
                INSERT OR IGNORE INTO subjects (subject_code, subject_name, department)
                VALUES (?, ?, ?)
            ''', (subject_name[:3].upper(), subject_name, 'General'))
        
        self.conn.commit()
    
    def setup_ui(self):
        """Setup the main user interface"""
        
        # Login Screen
        self.show_login_screen()
    
    def show_login_screen(self):
        """Display login screen"""
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Login frame
        login_frame = tk.Frame(self.root, bg=self.colors['light'])
        login_frame.pack(fill=tk.BOTH, expand=True)
        
        # Center container
        center_frame = tk.Frame(login_frame, bg='white', relief=tk.RAISED, bd=2)
        center_frame.place(relx=0.5, rely=0.5, anchor='center', width=400, height=450)
        
        # Title
        tk.Label(center_frame, text="Educational System", font=('Arial', 24, 'bold'), 
                bg='white', fg=self.colors['primary']).pack(pady=30)
        
        # Login form
        form_frame = tk.Frame(center_frame, bg='white')
        form_frame.pack(pady=20, padx=30, fill=tk.BOTH)
        
        tk.Label(form_frame, text="Username", bg='white', anchor='w').pack(fill=tk.X, pady=(10, 5))
        self.username_entry = tk.Entry(form_frame, font=('Arial', 12))
        self.username_entry.pack(fill=tk.X, pady=(0, 15))
        self.username_entry.insert(0, 'admin')
        
        tk.Label(form_frame, text="Password", bg='white', anchor='w').pack(fill=tk.X, pady=(0, 5))
        self.password_entry = tk.Entry(form_frame, show='*', font=('Arial', 12))
        self.password_entry.pack(fill=tk.X, pady=(0, 20))
        self.password_entry.insert(0, 'admin123')
        
        # Role selection
        tk.Label(form_frame, text="Login As", bg='white', anchor='w').pack(fill=tk.X, pady=(0, 5))
        self.role_var = tk.StringVar(value='admin')
        role_combo = ttk.Combobox(form_frame, textvariable=self.role_var, 
                                 values=['admin', 'teacher', 'student'], state='readonly')
        role_combo.pack(fill=tk.X, pady=(0, 20))
        
        # Login button
        login_btn = tk.Button(form_frame, text="Login", command=self.authenticate_user,
                             bg=self.colors['primary'], fg='white', font=('Arial', 12, 'bold'),
                             height=2, cursor='hand2')
        login_btn.pack(fill=tk.X, pady=10)
        
        # Demo credentials
        demo_frame = tk.Frame(center_frame, bg='white')
        demo_frame.pack(pady=10)
        tk.Label(demo_frame, text="Demo: admin / admin123", bg='white', 
                fg=self.colors['dark'], font=('Arial', 9)).pack()
    
    def authenticate_user(self):
        """Authenticate user credentials"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get()
        
        password_hash = self.hash_password(password)
        
        self.cursor.execute('''
            SELECT user_id, role, full_name FROM users 
            WHERE username = ? AND password_hash = ? AND role = ? AND is_active = 1
        ''', (username, password_hash, role))
        
        user = self.cursor.fetchone()
        
        if user:
            self.current_user = {
                'user_id': user[0],
                'username': username,
                'role': user[1],
                'full_name': user[2]
            }
            self.user_role = role
            
            # Update last login
            self.cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE user_id = ?
            ''', (user[0],))
            self.conn.commit()
            
            # Show main dashboard based on role
            self.show_main_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid username, password, or role!")
    
    def show_main_dashboard(self):
        """Show main dashboard based on user role"""
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create main container
        main_container = tk.Frame(self.root, bg=self.colors['light'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Create header
        header = tk.Frame(main_container, bg=self.colors['primary'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # App title
        tk.Label(header, text="Educational Management System", 
                font=('Arial', 20, 'bold'), bg=self.colors['primary'], 
                fg='white').pack(side=tk.LEFT, padx=20)
        
        # User info
        user_info = tk.Frame(header, bg=self.colors['primary'])
        user_info.pack(side=tk.RIGHT, padx=20)
        tk.Label(user_info, text=f"Welcome, {self.current_user['full_name']}",
                font=('Arial', 11), bg=self.colors['primary'], fg='white').pack(side=tk.LEFT, padx=10)
        
        # Logout button
        logout_btn = tk.Button(user_info, text="Logout", command=self.show_login_screen,
                              bg=self.colors['accent'], fg='white', font=('Arial', 10))
        logout_btn.pack(side=tk.LEFT)
        
        # Create sidebar and main area
        content_frame = tk.Frame(main_container, bg=self.colors['light'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Sidebar
        sidebar = tk.Frame(content_frame, bg=self.colors['dark'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Main content area
        self.main_content = tk.Frame(content_frame, bg='white')
        self.main_content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Add sidebar buttons based on role
        self.setup_sidebar(sidebar)
        
        # Show default dashboard
        self.show_dashboard()
    
    def setup_sidebar(self, sidebar):
        """Setup sidebar navigation based on user role"""
        tk.Label(sidebar, text="Navigation", font=('Arial', 14, 'bold'),
                bg=self.colors['dark'], fg='white').pack(pady=20)
        
        # Common buttons
        buttons = [
            ("📊 Dashboard", self.show_dashboard),
            ("👤 Profile", self.show_profile),
        ]
        
        # Role-specific buttons
        if self.user_role == 'admin':
            admin_buttons = [
                ("📋 Student Management", self.show_student_management),
                ("👨‍🏫 Teacher Management", self.show_teacher_management),
                ("📚 Subject Management", self.show_subject_management),
                ("📝 Exam Management", self.show_exam_management),
                ("📈 Reports & Analytics", self.show_analytics),
                ("⚙️ System Settings", self.show_settings)
            ]
            buttons.extend(admin_buttons)
        
        elif self.user_role == 'teacher':
            teacher_buttons = [
                ("📋 My Students", self.show_my_students),
                ("📝 Enter Marks", self.show_marks_entry),
                ("📊 Student Performance", self.show_student_performance),
                ("📚 Study Materials", self.show_study_materials),
                ("❓ Questions Bank", self.show_questions_bank),
                ("📅 Attendance", self.show_attendance)
            ]
            buttons.extend(teacher_buttons)
        
        elif self.user_role == 'student':
            student_buttons = [
                ("📖 My Subjects", self.show_my_subjects),
                ("📊 My Performance", self.show_my_performance),
                ("📚 Study Materials", self.show_available_materials),
                ("🧪 Practice Tests", self.show_practice_tests),
                ("📅 My Attendance", self.show_my_attendance),
                ("🎯 Progress Tracking", self.show_progress_tracking)
            ]
            buttons.extend(student_buttons)
        
        # Create buttons
        for text, command in buttons:
            btn = tk.Button(sidebar, text=text, command=command,
                          bg=self.colors['dark'], fg='white',
                          font=('Arial', 11), anchor='w',
                          relief=tk.FLAT, cursor='hand2')
            btn.pack(fill=tk.X, padx=10, pady=5)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.colors['accent']))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors['dark']))
    
    def show_dashboard(self):
        """Show main dashboard"""
        self.clear_main_content()
        
        # Dashboard title
        title_frame = tk.Frame(self.main_content, bg='white')
        title_frame.pack(fill=tk.X, padx=20, pady=20)
        tk.Label(title_frame, text="Dashboard", font=('Arial', 24, 'bold'),
                bg='white').pack(anchor='w')
        
        # Statistics cards
        stats_frame = tk.Frame(self.main_content, bg='white')
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        stats = self.get_dashboard_statistics()
        
        # Create statistic cards
        for i, (title, value, color) in enumerate([
            ("Total Students", stats['total_students'], self.colors['primary']),
            ("Total Teachers", stats['total_teachers'], self.colors['success']),
            ("Active Exams", stats['active_exams'], self.colors['warning']),
            ("Study Materials", stats['study_materials'], self.colors['info'])
        ]):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            
            tk.Label(card, text=str(value), font=('Arial', 28, 'bold'),
                    bg=color, fg='white').pack(pady=(20, 5))
            tk.Label(card, text=title, font=('Arial', 11),
                    bg=color, fg='white').pack(pady=(0, 20))
            
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Recent activity
        activity_frame = tk.Frame(self.main_content, bg='white')
        activity_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left column - Quick Actions
        left_frame = tk.Frame(activity_frame, bg='white')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="Quick Actions", font=('Arial', 16, 'bold'),
                bg='white').pack(anchor='w', pady=(0, 10))
        
        # Quick action buttons based on role
        if self.user_role == 'admin':
            actions = [
                ("➕ Add New Student", self.show_student_management),
                ("📝 Schedule Exam", self.show_exam_management),
                ("📊 Generate Reports", self.generate_bulk_reports),
                ("📚 Upload Materials", self.upload_study_material)
            ]
        elif self.user_role == 'teacher':
            actions = [
                ("📝 Enter Marks", self.show_marks_entry),
                ("📅 Mark Attendance", self.show_attendance),
                ("📚 Add Study Material", self.upload_study_material),
                ("❓ Add Questions", self.add_question)
            ]
        else:  # student
            actions = [
                ("🧪 Take Practice Test", self.start_practice_test),
                ("📖 View Materials", self.show_available_materials),
                ("📊 View Performance", self.show_my_performance),
                ("🎯 Track Progress", self.show_progress_tracking)
            ]
        
        for action_text, action_command in actions:
            btn = tk.Button(left_frame, text=action_text, command=action_command,
                          bg=self.colors['light'], fg=self.colors['dark'],
                          font=('Arial', 11), anchor='w', relief=tk.RAISED,
                          cursor='hand2')
            btn.pack(fill=tk.X, pady=5)
        
        # Right column - Notifications
        right_frame = tk.Frame(activity_frame, bg='white')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(right_frame, text="Notifications", font=('Arial', 16, 'bold'),
                bg='white').pack(anchor='w', pady=(0, 10))
        
        # Notification list
        notifications = self.get_notifications()
        if notifications:
            for notification in notifications[:5]:  # Show only 5
                notif_frame = tk.Frame(right_frame, bg='white', relief=tk.GROOVE, bd=1)
                notif_frame.pack(fill=tk.X, pady=2)
                
                tk.Label(notif_frame, text=notification['message'], 
                        bg='white', font=('Arial', 10), wraplength=300,
                        justify='left').pack(padx=10, pady=5, anchor='w')
                
                tk.Label(notif_frame, text=notification['time'], 
                        bg='white', font=('Arial', 8), fg='gray').pack(padx=10, pady=(0, 5), anchor='w')
        else:
            tk.Label(right_frame, text="No new notifications", 
                    bg='white', fg='gray').pack(pady=20)
    
    def get_dashboard_statistics(self):
        """Get dashboard statistics"""
        stats = {}
        
        # Get total students
        self.cursor.execute("SELECT COUNT(*) FROM students")
        stats['total_students'] = self.cursor.fetchone()[0]
        
        # Get total teachers
        self.cursor.execute("SELECT COUNT(*) FROM teachers")
        stats['total_teachers'] = self.cursor.fetchone()[0]
        
        # Get active exams (within next 30 days)
        self.cursor.execute('''
            SELECT COUNT(*) FROM exams 
            WHERE exam_date >= date('now') AND exam_date <= date('now', '+30 days')
        ''')
        stats['active_exams'] = self.cursor.fetchone()[0]
        
        # Get study materials count
        self.cursor.execute("SELECT COUNT(*) FROM study_materials")
        stats['study_materials'] = self.cursor.fetchone()[0]
        
        return stats
    
    def get_notifications(self):
        """Get user notifications"""
        notifications = []
        
        if self.user_role == 'student':
            # Get upcoming exams
            self.cursor.execute('''
                SELECT e.exam_name, e.exam_date 
                FROM exams e
                JOIN marks m ON e.exam_id = m.exam_id
                WHERE m.student_id = (
                    SELECT student_id FROM students WHERE user_id = ?
                )
                AND e.exam_date >= date('now')
                ORDER BY e.exam_date
                LIMIT 3
            ''', (self.current_user['user_id'],))
            
            for exam_name, exam_date in self.cursor.fetchall():
                notifications.append({
                    'message': f"Upcoming exam: {exam_name} on {exam_date}",
                    'time': 'Upcoming'
                })
        
        elif self.user_role == 'teacher':
            # Get pending marks entry
            self.cursor.execute('''
                SELECT COUNT(DISTINCT e.exam_id) 
                FROM exams e
                LEFT JOIN marks m ON e.exam_id = m.exam_id AND m.entered_by = ?
                WHERE m.mark_id IS NULL AND e.exam_date < date('now')
            ''', (self.current_user['user_id'],))
            
            pending_exams = self.cursor.fetchone()[0]
            if pending_exams > 0:
                notifications.append({
                    'message': f"You have {pending_exams} exams pending marks entry",
                    'time': 'Pending'
                })
        
        # Add timestamp
        for notification in notifications:
            notification['time'] = datetime.now().strftime("%H:%M")
        
        return notifications
    
    def show_student_management(self):
        """Show student management interface"""
        self.clear_main_content()
        
        # Title and controls
        title_frame = tk.Frame(self.main_content, bg='white')
        title_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(title_frame, text="Student Management", 
                font=('Arial', 24, 'bold'), bg='white').pack(side=tk.LEFT)
        
        # Add student button
        add_btn = tk.Button(title_frame, text="➕ Add New Student", 
                          command=self.add_new_student,
                          bg=self.colors['success'], fg='white',
                          font=('Arial', 11, 'bold'))
        add_btn.pack(side=tk.RIGHT)
        
        # Search and filter
        filter_frame = tk.Frame(self.main_content, bg='white')
        filter_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        tk.Label(filter_frame, text="Search:", bg='white').pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(filter_frame, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(filter_frame, text="Class:", bg='white').pack(side=tk.LEFT, padx=(20, 5))
        class_combo = ttk.Combobox(filter_frame, values=['All', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12'], 
                                  width=10, state='readonly')
        class_combo.set('All')
        class_combo.pack(side=tk.LEFT, padx=5)
        
        search_btn = tk.Button(filter_frame, text="Search", 
                             command=lambda: self.search_students(search_entry.get(), class_combo.get()),
                             bg=self.colors['primary'], fg='white')
        search_btn.pack(side=tk.LEFT, padx=10)
        
        # Student list with scrollbar
        list_frame = tk.Frame(self.main_content, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview for student list
        columns = ('ID', 'Name', 'Class', 'Section', 'Roll No', 'Gender', 'Contact')
        self.student_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100)
        
        # Add scrollbars
        scrollbar_y = ttk.Scrollbar(list_frame, orient='vertical', command=self.student_tree.yview)
        scrollbar_x = ttk.Scrollbar(list_frame, orient='horizontal', command=self.student_tree.xview)
        self.student_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.student_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')
        
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # Load students
        self.load_students_list()
        
        # Action buttons
        action_frame = tk.Frame(self.main_content, bg='white')
        action_frame.pack(fill=tk.X, padx=20, pady=10)
        
        actions = [
            ("📊 View Performance", self.view_student_performance),
            ("📝 Edit Student", self.edit_student),
            ("🗑️ Delete Student", self.delete_student),
            ("📄 Generate Report", self.generate_student_report)
        ]
        
        for text, command in actions:
            btn = tk.Button(action_frame, text=text, command=command,
                          bg=self.colors['light'], fg=self.colors['dark'])
            btn.pack(side=tk.LEFT, padx=5)
    
    def load_students_list(self):
        """Load students into the treeview"""
        # Clear existing items
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        # Fetch students from database
        self.cursor.execute('''
            SELECT s.student_id, s.admission_no, s.roll_no, s.class, s.section,
                   u.full_name, s.gender, s.emergency_contact
            FROM students s
            JOIN users u ON s.user_id = u.user_id
            ORDER BY s.class, s.roll_no
        ''')
        
        students = self.cursor.fetchall()
        
        # Insert into treeview
        for student in students:
            self.student_tree.insert('', 'end', values=student)
    
    def add_new_student(self):
        """Open dialog to add new student"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Student")
        dialog.geometry("600x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Create form
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Form fields
        fields = [
            ("Admission Number", "admission_no", "entry"),
            ("Full Name", "full_name", "entry"),
            ("Date of Birth (YYYY-MM-DD)", "dob", "entry"),
            ("Gender", "gender", "combo", ["Male", "Female", "Other"]),
            ("Class", "class", "combo", list(map(str, range(1, 13)))),
            ("Section", "section", "entry"),
            ("Roll Number", "roll_no", "entry"),
            ("Father's Name", "father_name", "entry"),
            ("Mother's Name", "mother_name", "entry"),
            ("Address", "address", "text"),
            ("Emergency Contact", "emergency_contact", "entry"),
            ("Blood Group", "blood_group", "combo", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]),
            ("Email", "email", "entry"),
            ("Phone", "phone", "entry"),
            ("Username", "username", "entry"),
            ("Password", "password", "entry")
        ]
        
        entries = {}
        row = 0
        
        for label_text, field_name, field_type, *options in fields:
            tk.Label(form_frame, text=label_text + ":", anchor='w').grid(row=row, column=0, sticky='w', pady=5)
            
            if field_type == "entry":
                entry = tk.Entry(form_frame, width=40)
                entry.grid(row=row, column=1, pady=5, padx=(10, 0))
                if field_name == "password":
                    entry.config(show="*")
                entries[field_name] = entry
                
            elif field_type == "combo":
                combo = ttk.Combobox(form_frame, values=options[0], width=37, state='readonly')
                combo.grid(row=row, column=1, pady=5, padx=(10, 0))
                entries[field_name] = combo
                
            elif field_type == "text":
                text_widget = tk.Text(form_frame, width=40, height=3)
                text_widget.grid(row=row, column=1, pady=5, padx=(10, 0))
                entries[field_name] = text_widget
            
            row += 1
        
        def save_student():
            try:
                # Create user account first
                username = entries['username'].get()
                password = entries['password'].get()
                full_name = entries['full_name'].get()
                email = entries.get('email', tk.Entry()).get()
                phone = entries.get('phone', tk.Entry()).get()
                
                if not all([username, password, full_name]):
                    messagebox.showerror("Error", "Username, password, and full name are required!")
                    return
                
                password_hash = self.hash_password(password)
                
                # Insert user
                self.cursor.execute('''
                    INSERT INTO users (username, password_hash, role, full_name, email, phone)
                    VALUES (?, ?, 'student', ?, ?, ?)
                ''', (username, password_hash, full_name, email, phone))
                
                user_id = self.cursor.lastrowid
                
                # Insert student details
                self.cursor.execute('''
                    INSERT INTO students (
                        user_id, admission_no, roll_no, class, section, dob, gender,
                        father_name, mother_name, address, emergency_contact, blood_group
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    user_id,
                    entries['admission_no'].get(),
                    entries['roll_no'].get(),
                    entries['class'].get(),
                    entries['section'].get(),
                    entries['dob'].get(),
                    entries['gender'].get(),
                    entries['father_name'].get(),
                    entries['mother_name'].get(),
                    entries['address'].get("1.0", "end-1c") if isinstance(entries['address'], tk.Text) else entries['address'].get(),
                    entries['emergency_contact'].get(),
                    entries['blood_group'].get()
                ))
                
                self.conn.commit()
                
                messagebox.showinfo("Success", "Student added successfully!")
                dialog.destroy()
                self.load_students_list()
                
            except sqlite3.IntegrityError as e:
                messagebox.showerror("Error", f"Student already exists or invalid data: {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add student: {str(e)}")
        
        # Buttons
        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Save", command=save_student,
                 bg=self.colors['success'], fg='white', width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white', width=10).pack(side=tk.LEFT, padx=5)
    
    def show_marks_entry(self):
        """Show marks entry interface"""
        self.clear_main_content()
        
        # Title
        tk.Label(self.main_content, text="Marks Entry System", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Selection frame
        selection_frame = tk.Frame(self.main_content, bg='white')
        selection_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Exam selection
        tk.Label(selection_frame, text="Select Exam:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        
        self.cursor.execute("SELECT exam_id, exam_name FROM exams ORDER BY exam_date DESC")
        exams = self.cursor.fetchall()
        exam_dict = {name: eid for eid, name in exams}
        
        self.exam_var = tk.StringVar()
        exam_combo = ttk.Combobox(selection_frame, textvariable=self.exam_var, 
                                 values=list(exam_dict.keys()), state='readonly', width=40)
        exam_combo.grid(row=0, column=1, padx=10, pady=5)
        exam_combo.bind('<<ComboboxSelected>>', self.load_exam_details)
        
        # Subject selection
        tk.Label(selection_frame, text="Select Subject:", bg='white').grid(row=1, column=0, sticky='w', pady=5)
        
        self.cursor.execute("SELECT subject_id, subject_name FROM subjects")
        subjects = self.cursor.fetchall()
        subject_dict = {name: sid for sid, name in subjects}
        
        self.subject_var = tk.StringVar()
        subject_combo = ttk.Combobox(selection_frame, textvariable=self.subject_var,
                                    values=list(subject_dict.keys()), state='readonly', width=40)
        subject_combo.grid(row=1, column=1, padx=10, pady=5)
        
        # Class selection
        tk.Label(selection_frame, text="Select Class:", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.class_var = tk.StringVar()
        class_combo = ttk.Combobox(selection_frame, textvariable=self.class_var,
                                  values=list(map(str, range(1, 13))), state='readonly', width=10)
        class_combo.grid(row=2, column=1, padx=10, pady=5, sticky='w')
        
        # Load button
        load_btn = tk.Button(selection_frame, text="Load Students", 
                           command=self.load_students_for_marks,
                           bg=self.colors['primary'], fg='white')
        load_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Marks entry frame
        self.marks_frame = tk.Frame(self.main_content, bg='white')
        self.marks_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Initially hide marks frame
        self.marks_frame.pack_forget()
    
    def load_exam_details(self, event=None):
        """Load exam details when exam is selected"""
        exam_name = self.exam_var.get()
        if not exam_name:
            return
        
        self.cursor.execute('''
            SELECT e.class, s.subject_name 
            FROM exams e
            LEFT JOIN subjects s ON e.subject_id = s.subject_id
            WHERE e.exam_name = ?
        ''', (exam_name,))
        
        result = self.cursor.fetchone()
        if result:
            class_name, subject_name = result
            self.class_var.set(class_name)
            self.subject_var.set(subject_name)
    
    def load_students_for_marks(self):
        """Load students for marks entry"""
        exam_name = self.exam_var.get()
        subject_name = self.subject_var.get()
        class_name = self.class_var.get()
        
        if not all([exam_name, subject_name, class_name]):
            messagebox.showerror("Error", "Please select exam, subject, and class!")
            return
        
        # Show marks frame
        self.marks_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Clear previous content
        for widget in self.marks_frame.winfo_children():
            widget.destroy()
        
        # Get exam_id and subject_id
        self.cursor.execute("SELECT exam_id FROM exams WHERE exam_name = ?", (exam_name,))
        exam_id = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name = ?", (subject_name,))
        subject_id = self.cursor.fetchone()[0]
        
        # Get students
        self.cursor.execute('''
            SELECT s.student_id, u.full_name, s.roll_no, s.section,
                   COALESCE(m.marks_obtained, 0) as existing_marks
            FROM students s
            JOIN users u ON s.user_id = u.user_id
            LEFT JOIN marks m ON s.student_id = m.student_id 
                AND m.exam_id = ? AND m.subject_id = ?
            WHERE s.class = ?
            ORDER BY s.roll_no
        ''', (exam_id, subject_id, class_name))
        
        students = self.cursor.fetchall()
        
        if not students:
            tk.Label(self.marks_frame, text="No students found in this class",
                    bg='white', fg='red').pack(pady=20)
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.marks_frame, bg='white')
        scrollbar = tk.Scrollbar(self.marks_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header
        header_frame = tk.Frame(scrollable_frame, bg='white')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        headers = ["Roll No", "Name", "Section", "Marks Obtained", "Max Marks", "Percentage", "Grade"]
        for i, header in enumerate(headers):
            tk.Label(header_frame, text=header, font=('Arial', 10, 'bold'),
                    bg='white', width=15 if i < 3 else 12).grid(row=0, column=i, padx=2)
        
        # Get max marks for this exam
        self.cursor.execute("SELECT max_marks FROM exams WHERE exam_id = ?", (exam_id,))
        max_marks = self.cursor.fetchone()[0]
        
        # Create entry fields for each student
        self.marks_entries = {}
        for idx, (student_id, name, roll_no, section, existing_marks) in enumerate(students, 1):
            row_frame = tk.Frame(scrollable_frame, bg='white')
            row_frame.pack(fill=tk.X, pady=2)
            
            # Roll No
            tk.Label(row_frame, text=roll_no, bg='white', width=15).grid(row=0, column=0, padx=2)
            
            # Name
            tk.Label(row_frame, text=name, bg='white', width=15).grid(row=0, column=1, padx=2)
            
            # Section
            tk.Label(row_frame, text=section, bg='white', width=15).grid(row=0, column=2, padx=2)
            
            # Marks entry
            marks_var = tk.StringVar(value=str(existing_marks))
            marks_entry = tk.Entry(row_frame, textvariable=marks_var, width=12)
            marks_entry.grid(row=0, column=3, padx=2)
            self.marks_entries[student_id] = marks_var
            
            # Max marks
            tk.Label(row_frame, text=str(max_marks), bg='white', width=12).grid(row=0, column=4, padx=2)
            
            # Percentage (calculated)
            perc_var = tk.StringVar()
            perc_label = tk.Label(row_frame, textvariable=perc_var, bg='white', width=12)
            perc_label.grid(row=0, column=5, padx=2)
            
            # Grade (calculated)
            grade_var = tk.StringVar()
            grade_label = tk.Label(row_frame, textvariable=grade_var, bg='white', width=12)
            grade_label.grid(row=0, column=6, padx=2)
            
            # Update calculation when marks change
            def update_calc(var=marks_var, perc=perc_var, grade=grade_var, mm=max_marks):
                try:
                    marks = float(var.get() or 0)
                    percentage = (marks / mm) * 100
                    perc.set(f"{percentage:.1f}%")
                    
                    # Calculate grade
                    for grade_name, info in self.grading_scale.items():
                        if info['min'] <= percentage <= info['max']:
                            grade.set(grade_name)
                            break
                    else:
                        grade.set("F")
                except:
                    perc.set("0.0%")
                    grade.set("F")
            
            marks_var.trace('w', lambda *args, v=marks_var: update_calc(v))
            update_calc()  # Initial calculation
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Save button
        save_btn = tk.Button(self.marks_frame, text="💾 Save All Marks",
                           command=lambda: self.save_all_marks(exam_id, subject_id, max_marks),
                           bg=self.colors['success'], fg='white',
                           font=('Arial', 12, 'bold'), height=2)
        save_btn.pack(pady=20)
    
    def save_all_marks(self, exam_id, subject_id, max_marks):
        """Save all entered marks"""
        try:
            for student_id, marks_var in self.marks_entries.items():
                try:
                    marks_obtained = float(marks_var.get() or 0)
                    percentage = (marks_obtained / max_marks) * 100
                    
                    # Calculate grade
                    grade = "F"
                    for grade_name, info in self.grading_scale.items():
                        if info['min'] <= percentage <= info['max']:
                            grade = grade_name
                            break
                    
                    # Check if marks already exist
                    self.cursor.execute('''
                        SELECT mark_id FROM marks 
                        WHERE exam_id = ? AND student_id = ? AND subject_id = ?
                    ''', (exam_id, student_id, subject_id))
                    
                    existing = self.cursor.fetchone()
                    
                    if existing:
                        # Update existing marks
                        self.cursor.execute('''
                            UPDATE marks SET 
                                marks_obtained = ?,
                                total_marks = ?,
                                percentage = ?,
                                grade = ?,
                                entered_by = ?,
                                entry_date = CURRENT_TIMESTAMP
                            WHERE mark_id = ?
                        ''', (marks_obtained, max_marks, percentage, grade, 
                              self.current_user['user_id'], existing[0]))
                    else:
                        # Insert new marks
                        self.cursor.execute('''
                            INSERT INTO marks (
                                exam_id, student_id, subject_id, marks_obtained,
                                total_marks, percentage, grade, entered_by
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (exam_id, student_id, subject_id, marks_obtained,
                              max_marks, percentage, grade, self.current_user['user_id']))
                
                except ValueError:
                    continue  # Skip invalid entries
            
            self.conn.commit()
            messagebox.showinfo("Success", "All marks saved successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save marks: {str(e)}")
    
    def show_analytics(self):
        """Show analytics dashboard"""
        self.clear_main_content()
        
        # Title
        tk.Label(self.main_content, text="Analytics Dashboard", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Tab control for different analytics
        notebook = ttk.Notebook(self.main_content)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Tab 1: Overall Performance
        overall_tab = tk.Frame(notebook, bg='white')
        notebook.add(overall_tab, text="📊 Overall Performance")
        
        # Tab 2: Subject-wise Analysis
        subject_tab = tk.Frame(notebook, bg='white')
        notebook.add(subject_tab, text="📚 Subject Analysis")
        
        # Tab 3: Student Progress
        progress_tab = tk.Frame(notebook, bg='white')
        notebook.add(progress_tab, text="📈 Student Progress")
        
        # Tab 4: Exam Statistics
        exam_tab = tk.Frame(notebook, bg='white')
        notebook.add(exam_tab, text="📝 Exam Statistics")
        
        # Load data for each tab
        self.load_overall_performance(overall_tab)
        self.load_subject_analysis(subject_tab)
        self.load_student_progress(progress_tab)
        self.load_exam_statistics(exam_tab)
    
    def load_overall_performance(self, parent):
        """Load overall performance analytics"""
        # Fetch data
        self.cursor.execute('''
            SELECT 
                COUNT(*) as total_students,
                AVG(m.percentage) as avg_percentage,
                COUNT(CASE WHEN m.grade IN ('A+', 'A', 'A-') THEN 1 END) * 100.0 / COUNT(*) as top_performers,
                COUNT(CASE WHEN m.grade = 'F' THEN 1 END) * 100.0 / COUNT(*) as failure_rate
            FROM marks m
            JOIN (
                SELECT student_id, MAX(entry_date) as latest_date
                FROM marks
                GROUP BY student_id
            ) latest ON m.student_id = latest.student_id AND m.entry_date = latest.latest_date
        ''')
        
        stats = self.cursor.fetchone()
        
        if stats:
            total_students, avg_percentage, top_performers, failure_rate = stats
            
            # Create metrics display
            metrics_frame = tk.Frame(parent, bg='white')
            metrics_frame.pack(pady=20, padx=20, fill=tk.X)
            
            metrics = [
                ("Total Students", f"{total_students:,}", self.colors['primary']),
                ("Average Percentage", f"{avg_percentage:.1f}%", self.colors['success']),
                ("Top Performers", f"{top_performers:.1f}%", self.colors['warning']),
                ("Failure Rate", f"{failure_rate:.1f}%", self.colors['danger'])
            ]
            
            for i, (label, value, color) in enumerate(metrics):
                metric_frame = tk.Frame(metrics_frame, bg=color, relief=tk.RAISED, bd=2)
                metric_frame.grid(row=0, column=i, padx=10, sticky='nsew')
                
                tk.Label(metric_frame, text=value, font=('Arial', 24, 'bold'),
                        bg=color, fg='white').pack(pady=(15, 5))
                tk.Label(metric_frame, text=label, font=('Arial', 11),
                        bg=color, fg='white').pack(pady=(0, 15))
                
                metrics_frame.grid_columnconfigure(i, weight=1)
        
        # Create grade distribution chart
        self.cursor.execute('''
            SELECT grade, COUNT(*) as count
            FROM marks
            WHERE entry_date >= date('now', '-3 months')
            GROUP BY grade
            ORDER BY 
                CASE grade
                    WHEN 'A+' THEN 1
                    WHEN 'A' THEN 2
                    WHEN 'A-' THEN 3
                    WHEN 'B+' THEN 4
                    WHEN 'B' THEN 5
                    WHEN 'B-' THEN 6
                    WHEN 'C+' THEN 7
                    WHEN 'C' THEN 8
                    WHEN 'D' THEN 9
                    WHEN 'F' THEN 10
                END
        ''')
        
        grade_data = self.cursor.fetchall()
        
        if grade_data:
            chart_frame = tk.Frame(parent, bg='white')
            chart_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
            
            tk.Label(chart_frame, text="Grade Distribution (Last 3 Months)", 
                    font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 10))
            
            # Create matplotlib figure
            fig, ax = plt.subplots(figsize=(10, 6))
            
            grades = [row[0] for row in grade_data]
            counts = [row[1] for row in grade_data]
            
            colors = ['#2e7d32', '#4caf50', '#8bc34a', '#cddc39', '#ffeb3b',
                     '#ffc107', '#ff9800', '#ff5722', '#795548', '#f44336']
            
            bars = ax.bar(grades, counts, color=colors[:len(grades)])
            ax.set_xlabel('Grades')
            ax.set_ylabel('Number of Students')
            ax.set_title('Grade Distribution')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                       f'{int(height)}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Embed in tkinter
            canvas = FigureCanvasTkAgg(fig, chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def show_study_materials(self):
        """Show study materials interface"""
        self.clear_main_content()
        
        # Title and controls
        title_frame = tk.Frame(self.main_content, bg='white')
        title_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(title_frame, text="Study Materials Library", 
                font=('Arial', 24, 'bold'), bg='white').pack(side=tk.LEFT)
        
        # Upload button for teachers/admins
        if self.user_role in ['admin', 'teacher']:
            upload_btn = tk.Button(title_frame, text="📤 Upload Material", 
                                 command=self.upload_study_material,
                                 bg=self.colors['success'], fg='white',
                                 font=('Arial', 11, 'bold'))
            upload_btn.pack(side=tk.RIGHT, padx=5)
        
        # Search and filter
        filter_frame = tk.Frame(self.main_content, bg='white')
        filter_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        tk.Label(filter_frame, text="Search:", bg='white').pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(filter_frame, width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(filter_frame, text="Subject:", bg='white').pack(side=tk.LEFT, padx=(20, 5))
        subject_combo = ttk.Combobox(filter_frame, width=20)
        subject_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(filter_frame, text="Type:", bg='white').pack(side=tk.LEFT, padx=(20, 5))
        type_combo = ttk.Combobox(filter_frame, values=['All', 'textbook', 'notes', 'video', 
                                                       'presentation', 'question_paper', 'solution'],
                                 width=15, state='readonly')
        type_combo.set('All')
        type_combo.pack(side=tk.LEFT, padx=5)
        
        search_btn = tk.Button(filter_frame, text="Search", 
                             command=lambda: self.search_materials(search_entry.get(),
                                                                  subject_combo.get(),
                                                                  type_combo.get()),
                             bg=self.colors['primary'], fg='white')
        search_btn.pack(side=tk.LEFT, padx=10)
        
        # Materials grid
        self.materials_frame = tk.Frame(self.main_content, bg='white')
        self.materials_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Load materials
        self.load_study_materials()
    
    def load_study_materials(self):
        """Load study materials"""
        # Clear existing materials
        for widget in self.materials_frame.winfo_children():
            widget.destroy()
        
        # Fetch materials
        self.cursor.execute('''
            SELECT sm.material_id, sm.title, sm.material_type, sm.description,
                   sm.upload_date, sm.download_count, s.subject_name, u.full_name
            FROM study_materials sm
            LEFT JOIN subjects s ON sm.subject_id = s.subject_id
            LEFT JOIN users u ON sm.uploaded_by = u.user_id
            ORDER BY sm.upload_date DESC
        ''')
        
        materials = self.cursor.fetchall()
        
        if not materials:
            tk.Label(self.materials_frame, text="No study materials available.",
                    bg='white', font=('Arial', 14)).pack(pady=50)
            return
        
        # Create scrollable canvas
        canvas = tk.Canvas(self.materials_frame, bg='white')
        scrollbar = tk.Scrollbar(self.materials_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Display materials in grid
        row, col = 0, 0
        max_cols = 3
        
        for material in materials:
            material_id, title, material_type, description, upload_date, downloads, subject, uploaded_by = material
            
            # Create material card
            card = tk.Frame(scrollable_frame, bg='white', relief=tk.RAISED, bd=1)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Type icon
            icons = {
                'textbook': '📕', 'notes': '📝', 'video': '🎬',
                'presentation': '📊', 'question_paper': '📄', 'solution': '✅'
            }
            
            tk.Label(card, text=icons.get(material_type, '📁'), 
                    font=('Arial', 24), bg='white').pack(pady=(10, 5))
            
            # Title
            title_label = tk.Label(card, text=title, font=('Arial', 12, 'bold'),
                                 bg='white', wraplength=200)
            title_label.pack(padx=10, pady=5)
            
            # Subject
            if subject:
                tk.Label(card, text=f"Subject: {subject}", bg='white',
                        font=('Arial', 9)).pack(pady=2)
            
            # Description (truncated)
            if description and len(description) > 60:
                desc = description[:60] + "..."
            else:
                desc = description or "No description"
            
            tk.Label(card, text=desc, bg='white', font=('Arial', 9),
                    wraplength=200, justify='left').pack(padx=10, pady=5)
            
            # Metadata
            meta_frame = tk.Frame(card, bg='white')
            meta_frame.pack(fill=tk.X, padx=10, pady=5)
            
            tk.Label(meta_frame, text=f"📥 {downloads}", bg='white',
                    font=('Arial', 8)).pack(side=tk.LEFT)
            tk.Label(meta_frame, text=f"📅 {upload_date[:10]}", bg='white',
                    font=('Arial', 8)).pack(side=tk.RIGHT)
            
            # Action buttons
            btn_frame = tk.Frame(card, bg='white')
            btn_frame.pack(pady=10)
            
            tk.Button(btn_frame, text="Download", 
                     command=lambda mid=material_id: self.download_material(mid),
                     bg=self.colors['primary'], fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
            
            if self.user_role in ['admin', 'teacher']:
                tk.Button(btn_frame, text="Delete", 
                         command=lambda mid=material_id: self.delete_material(mid),
                         bg=self.colors['danger'], fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
            
            # Update grid position
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # Configure grid columns
        for i in range(max_cols):
            scrollable_frame.grid_columnconfigure(i, weight=1)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def upload_study_material(self):
        """Upload study material"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Upload Study Material")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Form fields
        fields = [
            ("Title *", "title", "entry"),
            ("Subject", "subject", "combo", list(self.subjects.keys())),
            ("Material Type", "material_type", "combo", 
             ["textbook", "notes", "video", "presentation", "question_paper", "solution"]),
            ("Description", "description", "text"),
            ("Tags (comma separated)", "tags", "entry"),
            ("File Path", "file_path", "file")
        ]
        
        entries = {}
        row = 0
        
        for label_text, field_name, field_type, *options in fields:
            tk.Label(form_frame, text=label_text + ":", anchor='w').grid(row=row, column=0, 
                                                                       sticky='w', pady=5)
            
            if field_type == "entry":
                entry = tk.Entry(form_frame, width=40)
                entry.grid(row=row, column=1, pady=5, padx=(10, 0))
                entries[field_name] = entry
                
            elif field_type == "combo":
                combo = ttk.Combobox(form_frame, values=options[0], width=37, state='readonly')
                combo.grid(row=row, column=1, pady=5, padx=(10, 0))
                entries[field_name] = combo
                
            elif field_type == "text":
                text_widget = tk.Text(form_frame, width=40, height=4)
                text_widget.grid(row=row, column=1, pady=5, padx=(10, 0))
                entries[field_name] = text_widget
                
            elif field_type == "file":
                file_frame = tk.Frame(form_frame)
                file_frame.grid(row=row, column=1, pady=5, padx=(10, 0), sticky='w')
                
                file_var = tk.StringVar()
                file_entry = tk.Entry(file_frame, textvariable=file_var, width=30)
                file_entry.pack(side=tk.LEFT)
                
                browse_btn = tk.Button(file_frame, text="Browse",
                                     command=lambda e=file_var: self.browse_file(e))
                browse_btn.pack(side=tk.LEFT, padx=5)
                
                entries[field_name] = file_var
            
            row += 1
        
        def upload():
            try:
                # Validate required fields
                if not entries['title'].get():
                    messagebox.showerror("Error", "Title is required!")
                    return
                
                # Get subject_id
                subject_name = entries['subject'].get()
                subject_id = None
                if subject_name:
                    self.cursor.execute("SELECT subject_id FROM subjects WHERE subject_name = ?", 
                                       (subject_name,))
                    result = self.cursor.fetchone()
                    if result:
                        subject_id = result[0]
                
                # Insert into database
                self.cursor.execute('''
                    INSERT INTO study_materials (
                        subject_id, title, material_type, description,
                        file_path, uploaded_by, tags
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    subject_id,
                    entries['title'].get(),
                    entries['material_type'].get(),
                    entries['description'].get("1.0", "end-1c") if isinstance(entries['description'], tk.Text) 
                    else entries['description'].get(),
                    entries['file_path'].get(),
                    self.current_user['user_id'],
                    entries['tags'].get()
                ))
                
                self.conn.commit()
                
                messagebox.showinfo("Success", "Material uploaded successfully!")
                dialog.destroy()
                self.load_study_materials()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to upload material: {str(e)}")
        
        # Buttons
        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Upload", command=upload,
                 bg=self.colors['success'], fg='white', width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['danger'], fg='white', width=10).pack(side=tk.LEFT, padx=5)
    
    def browse_file(self, file_var):
        """Browse for file"""
        filename = filedialog.askopenfilename(
            title="Select file",
            filetypes=[
                ("PDF files", "*.pdf"),
                ("Word documents", "*.doc *.docx"),
                ("Text files", "*.txt"),
                ("Video files", "*.mp4 *.avi *.mov"),
                ("Presentation", "*.ppt *.pptx"),
                ("All files", "*.*")
            ]
        )
        if filename:
            file_var.set(filename)
    
    def show_questions_bank(self):
        """Show questions bank interface"""
        self.clear_main_content()
        
        # Title
        tk.Label(self.main_content, text="Questions Bank", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Control frame
        control_frame = tk.Frame(self.main_content, bg='white')
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Subject filter
        tk.Label(control_frame, text="Subject:", bg='white').pack(side=tk.LEFT, padx=5)
        self.subject_filter = ttk.Combobox(control_frame, values=list(self.subjects.keys()), 
                                          width=20, state='readonly')
        self.subject_filter.pack(side=tk.LEFT, padx=5)
        self.subject_filter.bind('<<ComboboxSelected>>', self.load_questions)
        
        # Question type filter
        tk.Label(control_frame, text="Type:", bg='white').pack(side=tk.LEFT, padx=(20, 5))
        self.type_filter = ttk.Combobox(control_frame, 
                                       values=['All', 'mcq', 'short', 'long', 'true_false', 'fill_blanks'],
                                       width=15, state='readonly')
        self.type_filter.set('All')
        self.type_filter.pack(side=tk.LEFT, padx=5)
        self.type_filter.bind('<<ComboboxSelected>>', self.load_questions)
        
        # Difficulty filter
        tk.Label(control_frame, text="Difficulty:", bg='white').pack(side=tk.LEFT, padx=(20, 5))
        self.difficulty_filter = ttk.Combobox(control_frame, 
                                             values=['All', 'easy', 'medium', 'hard'],
                                             width=10, state='readonly')
        self.difficulty_filter.set('All')
        self.difficulty_filter.pack(side=tk.LEFT, padx=5)
        self.difficulty_filter.bind('<<ComboboxSelected>>', self.load_questions)
        
        # Add question button (for teachers/admins)
        if self.user_role in ['admin', 'teacher']:
            add_btn = tk.Button(control_frame, text="➕ Add Question",
                              command=self.add_question,
                              bg=self.colors['success'], fg='white')
            add_btn.pack(side=tk.RIGHT, padx=5)
        
        # Questions display area
        self.questions_frame = tk.Frame(self.main_content, bg='white')
        self.questions_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Load questions
        self.load_questions()
    
    def load_questions(self, event=None):
        """Load questions from database"""
        # Clear existing questions
        for widget in self.questions_frame.winfo_children():
            widget.destroy()
        
        # Build query
        query = '''
            SELECT q.question_id, q.question_text, q.question_type, q.difficulty,
                   q.marks, s.subject_name, q.created_date
            FROM questions_bank q
            LEFT JOIN subjects s ON q.subject_id = s.subject_id
            WHERE 1=1
        '''
        params = []
        
        subject = self.subject_filter.get()
        if subject and subject != '':
            query += " AND s.subject_name = ?"
            params.append(subject)
        
        q_type = self.type_filter.get()
        if q_type and q_type != 'All':
            query += " AND q.question_type = ?"
            params.append(q_type)
        
        difficulty = self.difficulty_filter.get()
        if difficulty and difficulty != 'All':
            query += " AND q.difficulty = ?"
            params.append(difficulty)
        
        query += " ORDER BY q.created_date DESC"
        
        self.cursor.execute(query, params)
        questions = self.cursor.fetchall()
        
        if not questions:
            tk.Label(self.questions_frame, text="No questions found.", 
                    bg='white', font=('Arial', 14)).pack(pady=50)
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.questions_frame, bg='white')
        scrollbar = tk.Scrollbar(self.questions_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Display questions
        for idx, (q_id, question_text, q_type, difficulty, marks, subject, created_date) in enumerate(questions):
            # Question card
            card = tk.Frame(scrollable_frame, bg='white', relief=tk.GROOVE, bd=1)
            card.pack(fill=tk.X, padx=5, pady=5)
            
            # Question number and info
            info_frame = tk.Frame(card, bg='white')
            info_frame.pack(fill=tk.X, padx=10, pady=5)
            
            tk.Label(info_frame, text=f"Q{idx+1}.", font=('Arial', 11, 'bold'),
                    bg='white').pack(side=tk.LEFT)
            
            # Difficulty badge
            difficulty_colors = {'easy': '#4caf50', 'medium': '#ff9800', 'hard': '#f44336'}
            diff_frame = tk.Frame(info_frame, bg=difficulty_colors.get(difficulty, '#9e9e9e'),
                                 relief=tk.RAISED, bd=1)
            diff_frame.pack(side=tk.LEFT, padx=10)
            tk.Label(diff_frame, text=difficulty.upper(), font=('Arial', 8, 'bold'),
                    bg=difficulty_colors.get(difficulty, '#9e9e9e'), fg='white',
                    padx=5, pady=2).pack()
            
            # Marks
            tk.Label(info_frame, text=f"Marks: {marks}", font=('Arial', 10),
                    bg='white').pack(side=tk.LEFT, padx=10)
            
            # Subject
            if subject:
                tk.Label(info_frame, text=f"Subject: {subject}", font=('Arial', 10),
                        bg='white', fg='gray').pack(side=tk.LEFT, padx=10)
            
            # Question text
            text_frame = tk.Frame(card, bg='white')
            text_frame.pack(fill=tk.X, padx=10, pady=(0, 5))
            
            question_display = question_text
            if len(question_text) > 200:
                question_display = question_text[:200] + "..."
            
            tk.Label(text_frame, text=question_display, font=('Arial', 10),
                    bg='white', wraplength=800, justify='left', anchor='w').pack(fill=tk.X)
            
            # Action buttons
            if self.user_role in ['admin', 'teacher']:
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(padx=10, pady=(0, 5))
                
                tk.Button(action_frame, text="Edit", 
                         command=lambda qid=q_id: self.edit_question(qid),
                         bg=self.colors['primary'], fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
                
                tk.Button(action_frame, text="Delete", 
                         command=lambda qid=q_id: self.delete_question(qid),
                         bg=self.colors['danger'], fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def show_practice_tests(self):
        """Show practice tests interface"""
        self.clear_main_content()
        
        # Title
        tk.Label(self.main_content, text="Practice Tests", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # For students: Practice test interface
        if self.user_role == 'student':
            self.show_student_practice_tests()
        # For teachers/admins: View all practice tests
        else:
            self.show_all_practice_tests()
    
    def show_student_practice_tests(self):
        """Show practice tests for students"""
        # Test configuration frame
        config_frame = tk.Frame(self.main_content, bg='white', relief=tk.GROOVE, bd=2)
        config_frame.pack(pady=20, padx=40, fill=tk.X)
        
        tk.Label(config_frame, text="Configure Practice Test", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Subject selection
        tk.Label(config_frame, text="Select Subject:", bg='white').pack(pady=5)
        self.practice_subject = ttk.Combobox(config_frame, values=list(self.subjects.keys()),
                                           state='readonly', width=30)
        self.practice_subject.pack(pady=5)
        
        # Number of questions
        tk.Label(config_frame, text="Number of Questions:", bg='white').pack(pady=5)
        self.num_questions = tk.Spinbox(config_frame, from_=5, to=50, width=10)
        self.num_questions.pack(pady=5)
        
        # Difficulty
        tk.Label(config_frame, text="Difficulty Level:", bg='white').pack(pady=5)
        self.practice_difficulty = ttk.Combobox(config_frame, 
                                              values=['Mixed', 'Easy', 'Medium', 'Hard'],
                                              state='readonly', width=20)
        self.practice_difficulty.set('Mixed')
        self.practice_difficulty.pack(pady=5)
        
        # Time limit
        tk.Label(config_frame, text="Time Limit (minutes):", bg='white').pack(pady=5)
        self.time_limit = tk.Spinbox(config_frame, from_=5, to=120, width=10)
        self.time_limit.pack(pady=5)
        
        # Start button
        start_btn = tk.Button(config_frame, text="🚀 Start Practice Test",
                            command=self.start_practice_test,
                            bg=self.colors['success'], fg='white',
                            font=('Arial', 12, 'bold'), height=2)
        start_btn.pack(pady=20)
        
        # Previous test results
        results_frame = tk.Frame(self.main_content, bg='white')
        results_frame.pack(pady=20, padx=40, fill=tk.BOTH, expand=True)
        
        tk.Label(results_frame, text="Previous Test Results", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Load previous results
        self.load_previous_test_results(results_frame)
    
    def start_practice_test(self):
        """Start a practice test"""
        subject = self.practice_subject.get()
        num_q = int(self.num_questions.get())
        difficulty = self.practice_difficulty.get()
        time_limit = int(self.time_limit.get()) * 60  # Convert to seconds
        
        if not subject:
            messagebox.showerror("Error", "Please select a subject!")
            return
        
        # Get student_id
        self.cursor.execute('''
            SELECT student_id FROM students WHERE user_id = ?
        ''', (self.current_user['user_id'],))
        
        student = self.cursor.fetchone()
        if not student:
            messagebox.showerror("Error", "Student record not found!")
            return
        
        student_id = student[0]
        
        # Get subject_id
        self.cursor.execute('''
            SELECT subject_id FROM subjects WHERE subject_name = ?
        ''', (subject,))
        
        subject_result = self.cursor.fetchone()
        if not subject_result:
            messagebox.showerror("Error", "Subject not found!")
            return
        
        subject_id = subject_result[0]
        
        # Get questions
        query = '''
            SELECT question_id, question_text, question_type, options, correct_answer
            FROM questions_bank
            WHERE subject_id = ?
        '''
        params = [subject_id]
        
        if difficulty != 'Mixed':
            query += " AND difficulty = ?"
            params.append(difficulty.lower())
        
        query += " ORDER BY RANDOM() LIMIT ?"
        params.append(num_q)
        
        self.cursor.execute(query, params)
        questions = self.cursor.fetchall()
        
        if len(questions) < num_q:
            messagebox.showwarning("Warning", 
                                 f"Only {len(questions)} questions available. Starting test with available questions.")
            num_q = len(questions)
        
        if num_q == 0:
            messagebox.showerror("Error", "No questions available for this subject!")
            return
        
        # Start test window
        self.show_test_window(student_id, subject_id, questions, time_limit)
    
    def show_test_window(self, student_id, subject_id, questions, time_limit):
        """Show test window"""
        test_window = tk.Toplevel(self.root)
        test_window.title("Practice Test")
        test_window.geometry("900x700")
        test_window.transient(self.root)
        test_window.grab_set()
        
        # Timer
        time_left = time_limit
        timer_label = tk.Label(test_window, text=f"Time Left: {time_left//60}:{time_left%60:02d}", 
                              font=('Arial', 14, 'bold'), fg='red')
        timer_label.pack(pady=10)
        
        # Update timer
        def update_timer():
            nonlocal time_left
            if time_left > 0:
                time_left -= 1
                timer_label.config(text=f"Time Left: {time_left//60}:{time_left%60:02d}")
                test_window.after(1000, update_timer)
            else:
                messagebox.showinfo("Time's Up", "Time is up! Submitting your test.")
                submit_test()
        
        # Start timer
        update_timer()
        
        # Questions frame
        questions_frame = tk.Frame(test_window)
        questions_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create notebook for questions
        notebook = ttk.Notebook(questions_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        answers = {}
        
        for i, (q_id, question_text, q_type, options_json, correct_answer) in enumerate(questions):
            # Create tab for each question
            tab = tk.Frame(notebook)
            notebook.add(tab, text=f"Q{i+1}")
            
            # Question text
            tk.Label(tab, text=f"Question {i+1}:", font=('Arial', 12, 'bold'),
                    wraplength=800, justify='left').pack(anchor='w', pady=10)
            
            tk.Label(tab, text=question_text, font=('Arial', 11),
                    wraplength=800, justify='left').pack(anchor='w', pady=(0, 20))
            
            # Answer input based on question type
            if q_type == 'mcq' and options_json:
                try:
                    options = json.loads(options_json)
                    answer_var = tk.StringVar()
                    
                    for opt in options:
                        tk.Radiobutton(tab, text=opt, variable=answer_var,
                                     value=opt, font=('Arial', 10)).pack(anchor='w', pady=2)
                    
                    answers[q_id] = answer_var
                    
                except:
                    # Fallback to text entry
                    entry = tk.Entry(tab, width=50)
                    entry.pack(pady=10)
                    answers[q_id] = entry
            
            elif q_type == 'true_false':
                answer_var = tk.StringVar()
                tk.Radiobutton(tab, text="True", variable=answer_var,
                             value="True", font=('Arial', 10)).pack(anchor='w', pady=2)
                tk.Radiobutton(tab, text="False", variable=answer_var,
                             value="False", font=('Arial', 10)).pack(anchor='w', pady=2)
                answers[q_id] = answer_var
            
            else:
                # Text entry for short/long answers
                if q_type == 'short':
                    entry = tk.Entry(tab, width=50)
                    entry.pack(pady=10)
                else:  # long answer
                    entry = tk.Text(tab, width=80, height=10)
                    entry.pack(pady=10)
                
                answers[q_id] = entry
        
        def submit_test():
            # Calculate score
            correct = 0
            total = len(questions)
            
            for q_id, (_, _, q_type, _, correct_answer) in enumerate(questions):
                user_input = answers.get(q_id)
                
                if isinstance(user_input, tk.StringVar):
                    user_answer = user_input.get()
                elif isinstance(user_input, tk.Entry):
                    user_answer = user_input.get()
                elif isinstance(user_input, tk.Text):
                    user_answer = user_input.get("1.0", "end-1c")
                else:
                    user_answer = ""
                
                # Simple comparison (in real app, use more sophisticated checking)
                if user_answer.strip().lower() == correct_answer.strip().lower():
                    correct += 1
            
            score = (correct / total) * 100 if total > 0 else 0
            
            # Save test result
            elapsed_time = time_limit - time_left
            
            self.cursor.execute('''
                INSERT INTO practice_tests (
                    student_id, subject_id, total_questions, correct_answers,
                    score, time_taken_seconds
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, subject_id, total, correct, score, elapsed_time))
            
            self.conn.commit()
            
            # Show results
            test_window.destroy()
            
            result_window = tk.Toplevel(self.root)
            result_window.title("Test Results")
            result_window.geometry("400x300")
            result_window.transient(self.root)
            
            tk.Label(result_window, text="Test Results", 
                    font=('Arial', 20, 'bold')).pack(pady=20)
            
            tk.Label(result_window, text=f"Score: {score:.1f}%", 
                    font=('Arial', 24, 'bold'), 
                    fg='green' if score >= 50 else 'red').pack(pady=10)
            
            tk.Label(result_window, text=f"Correct: {correct}/{total}", 
                    font=('Arial', 16)).pack(pady=5)
            
            tk.Label(result_window, text=f"Time Taken: {elapsed_time//60}:{elapsed_time%60:02d}", 
                    font=('Arial', 16)).pack(pady=5)
            
            # Weak areas analysis (simplified)
            if score < 70:
                tk.Label(result_window, text="Areas to improve: Need more practice!", 
                        font=('Arial', 12), fg='orange').pack(pady=20)
            
            tk.Button(result_window, text="Close", command=result_window.destroy,
                     bg=self.colors['primary'], fg='white').pack(pady=20)
        
        # Submit button
        submit_btn = tk.Button(test_window, text="Submit Test", 
                              command=submit_test,
                              bg=self.colors['success'], fg='white',
                              font=('Arial', 12, 'bold'), height=2)
        submit_btn.pack(pady=20)
    
    def generate_report_card(self):
        """Generate report card for selected student"""
        # This would be a comprehensive report card generation
        # Similar to previous implementation but with more features
        
        # For now, show a simplified version
        self.clear_main_content()
        
        tk.Label(self.main_content, text="Report Card Generator", 
                font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
        
        # Student selection
        select_frame = tk.Frame(self.main_content, bg='white')
        select_frame.pack(pady=20, padx=40, fill=tk.X)
        
        tk.Label(select_frame, text="Select Student:", bg='white', 
                font=('Arial', 12)).pack(side=tk.LEFT)
        
        # Get students
        self.cursor.execute('''
            SELECT s.student_id, u.full_name, s.class, s.section 
            FROM students s
            JOIN users u ON s.user_id = u.user_id
            ORDER BY s.class, s.roll_no
        ''')
        
        students = self.cursor.fetchall()
        student_dict = {f"{name} - Class {class_} {section}": sid 
                       for sid, name, class_, section in students}
        
        student_var = tk.StringVar()
        student_combo = ttk.Combobox(select_frame, textvariable=student_var,
                                    values=list(student_dict.keys()), width=40)
        student_combo.pack(side=tk.LEFT, padx=10)
        
        # Term selection
        tk.Label(select_frame, text="Term:", bg='white', 
                font=('Arial', 12)).pack(side=tk.LEFT, padx=(20, 5))
        
        term_var = tk.StringVar(value=self.academic_terms[0])
        term_combo = ttk.Combobox(select_frame, textvariable=term_var,
                                 values=self.academic_terms, width=20)
        term_combo.pack(side=tk.LEFT)
        
        def generate():
            student_key = student_var.get()
            term = term_var.get()
            
            if not student_key or student_key not in student_dict:
                messagebox.showerror("Error", "Please select a student!")
                return
            
            student_id = student_dict[student_key]
            
            # Generate report card
            self.create_pdf_report_card(student_id, term)
        
        # Generate button
        gen_btn = tk.Button(self.main_content, text="Generate Report Card",
                           command=generate,
                           bg=self.colors['success'], fg='white',
                           font=('Arial', 12, 'bold'), height=2)
        gen_btn.pack(pady=20)
    
    def create_pdf_report_card(self, student_id, term):
        """Create PDF report card"""
        # Get student details
        self.cursor.execute('''
            SELECT u.full_name, s.class, s.section, s.roll_no, 
                   s.father_name, s.mother_name, s.dob
            FROM students s
            JOIN users u ON s.user_id = u.user_id
            WHERE s.student_id = ?
        ''', (student_id,))
        
        student = self.cursor.fetchone()
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        name, class_, section, roll_no, father, mother, dob = student
        
        # Get marks for the term
        self.cursor.execute('''
            SELECT s.subject_name, m.marks_obtained, m.total_marks, 
                   m.percentage, m.grade, e.exam_name
            FROM marks m
            JOIN subjects s ON m.subject_id = s.subject_id
            JOIN exams e ON m.exam_id = e.exam_id
            WHERE m.student_id = ? AND e.exam_type LIKE ?
            ORDER BY s.subject_name
        ''', (student_id, f"%{term}%"))
        
        marks = self.cursor.fetchall()
        
        # Create PDF
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"Report_Card_{name}_{term}.pdf"
        )
        
        if not filename:
            return
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=24,
                alignment=1,
                spaceAfter=30
            )
            
            # Title
            elements.append(Paragraph(f"REPORT CARD - {term}", title_style))
            
            # Student info table
            student_data = [
                ["Student Name:", name, "Class:", f"{class_} - {section}"],
                ["Roll Number:", roll_no, "Date of Birth:", dob],
                ["Father's Name:", father, "Mother's Name:", mother],
                ["Term:", term, "Date:", datetime.now().strftime("%Y-%m-%d")]
            ]
            
            student_table = Table(student_data, colWidths=[100, 150, 100, 150])
            student_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(student_table)
            elements.append(Spacer(1, 20))
            
            # Marks table
            if marks:
                marks_header = ["Subject", "Exam", "Marks Obtained", "Total Marks", "Percentage", "Grade"]
                marks_data = [marks_header]
                
                total_marks = 0
                total_max = 0
                
                for subject, obtained, total, percentage, grade, exam in marks:
                    marks_data.append([subject, exam, str(obtained), str(total), 
                                     f"{percentage:.1f}%", grade])
                    total_marks += obtained
                    total_max += total
                
                overall_percentage = (total_marks / total_max * 100) if total_max > 0 else 0
                
                # Calculate overall grade
                overall_grade = "F"
                for grade_name, info in self.grading_scale.items():
                    if info['min'] <= overall_percentage <= info['max']:
                        overall_grade = grade_name
                        break
                
                # Add summary row
                marks_data.append(["TOTAL", "", str(total_marks), str(total_max), 
                                 f"{overall_percentage:.1f}%", overall_grade])
                
                marks_table = Table(marks_data, colWidths=[120, 100, 80, 80, 80, 60])
                marks_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
                    ('BACKGROUND', (0, -1), (-1, -1), colors.lightgreen),
                    ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                elements.append(marks_table)
                elements.append(Spacer(1, 20))
                
                # Remarks
                remarks_text = f"Overall Performance: {overall_grade} ({overall_percentage:.1f}%)"
                elements.append(Paragraph(remarks_text, styles['Normal']))
                
                # Teacher and Principal remarks
                elements.append(Spacer(1, 20))
                elements.append(Paragraph("Teacher's Remarks: ________________________________", styles['Normal']))
                elements.append(Spacer(1, 10))
                elements.append(Paragraph("Principal's Remarks: _______________________________", styles['Normal']))
                elements.append(Spacer(1, 10))
                elements.append(Paragraph("Parent's Signature: _______________________________", styles['Normal']))
            
            else:
                elements.append(Paragraph("No marks available for this term.", styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            
            messagebox.showinfo("Success", f"Report card generated successfully!\nSaved to: {filename}")
            
            # Open the PDF
            webbrowser.open(filename)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    def clear_main_content(self):
        """Clear main content area"""
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    # Other methods - stubs for missing functionality
    def show_profile(self):
        """Show user profile"""
        self.clear_main_content()
        tk.Label(self.main_content, text="User Profile", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_teacher_management(self):
        """Show teacher management"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Teacher Management", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_subject_management(self):
        """Show subject management"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Subject Management", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_exam_management(self):
        """Show exam management"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Exam Management", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_settings(self):
        """Show settings"""
        self.clear_main_content()
        tk.Label(self.main_content, text="System Settings", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_my_students(self):
        """Show my students"""
        self.clear_main_content()
        tk.Label(self.main_content, text="My Students", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_student_performance(self):
        """Show student performance"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Student Performance", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_my_subjects(self):
        """Show my subjects"""
        self.clear_main_content()
        tk.Label(self.main_content, text="My Subjects", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_my_performance(self):
        """Show my performance"""
        self.clear_main_content()
        tk.Label(self.main_content, text="My Performance", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_available_materials(self):
        """Show available materials"""
        self.show_study_materials()
    
    def show_my_attendance(self):
        """Show my attendance"""
        self.clear_main_content()
        tk.Label(self.main_content, text="My Attendance", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_progress_tracking(self):
        """Show progress tracking"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Progress Tracking", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def show_attendance(self):
        """Show attendance marking"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Mark Attendance", font=('Arial', 24, 'bold'), bg='white').pack(pady=20)
    
    def search_students(self, query, class_filter):
        """Search students"""
        pass
    
    def view_student_performance(self):
        """View student performance"""
        pass
    
    def edit_student(self):
        """Edit student"""
        pass
    
    def delete_student(self):
        """Delete student"""
        pass
    
    def generate_student_report(self):
        """Generate student report"""
        pass
    
    def load_students_for_marks(self):
        """Load students for marks entry"""
        pass
    
    def load_exam_details(self, event=None):
        """Load exam details"""
        pass
    
    def save_all_marks(self, exam_id, subject_id, max_marks):
        """Save all marks"""
        pass
    
    def load_subject_analysis(self, parent):
        """Load subject analysis"""
        pass
    
    def load_student_progress(self, parent):
        """Load student progress"""
        pass
    
    def load_exam_statistics(self, parent):
        """Load exam statistics"""
        pass
    
    def search_materials(self, query, subject, material_type):
        """Search materials"""
        pass
    
    def browse_file(self, file_var):
        """Browse for file"""
        pass
    
    def add_question(self):
        """Add question"""
        pass
    
    def load_questions(self, event=None):
        """Load questions"""
        pass
    
    def load_previous_test_results(self, parent):
        """Load previous test results"""
        pass
    
    def start_practice_test(self):
        """Start practice test"""
        pass
    
    def generate_bulk_reports(self):
        """Generate bulk reports"""
        pass
    
    def generate_report_card(self):
        """Generate report card"""
        pass
    
    def create_pdf_report_card(self, student_id, term):
        """Create PDF report card"""
        pass
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = CompleteEducationalSystem(root)
    app.run()
