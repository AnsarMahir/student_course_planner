import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pyswip import Prolog

class StudentCoursePlannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Course Planner System")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize Prolog
        self.prolog = Prolog()
        try:
            self.prolog.consult("student_course_planner.pl")
            self.prolog_loaded = True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load Prolog file: {e}")
            self.prolog_loaded = False
            return
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel', font=('Helvetica', 16, 'bold'), background='#f0f0f0')
        style.configure('Header.TLabel', font=('Helvetica', 12, 'bold'), background='#f0f0f0')
        style.configure('Info.TLabel', font=('Helvetica', 10), background='#f0f0f0')
        style.configure('TButton', font=('Helvetica', 10))
        
        self.setup_ui()
        self.refresh_student_list()
        
        # Load all courses initially
        self.refresh_available_courses()
        
        # Initialize with first student if available
        if self.student_listbox.size() > 0:
            self.student_listbox.selection_set(0)
            self.student_listbox.event_generate("<<ListboxSelect>>")
        
    def setup_ui(self):
        # Main title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill='x', pady=(0, 10))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="🎓 Student Course Planner System", 
                              font=('Helvetica', 18, 'bold'), 
                              bg='#2c3e50', fg='white')
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left Panel - Student List
        left_panel = tk.Frame(main_container, bg='white', relief='raised', bd=2)
        left_panel.pack(side='left', fill='both', padx=(0, 5), pady=5)
        
        tk.Label(left_panel, text="📋 Students", font=('Helvetica', 14, 'bold'), 
                bg='white', fg='#2c3e50').pack(pady=10)
        
        # Student listbox with scrollbar
        list_frame = tk.Frame(left_panel, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.student_listbox = tk.Listbox(list_frame, font=('Helvetica', 11),
                                         yscrollcommand=scrollbar.set,
                                         height=25, width=20,
                                         selectmode='single',
                                         bg='#ecf0f1', selectbackground='#3498db')
        self.student_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.student_listbox.yview)
        
        self.student_listbox.bind('<<ListboxSelect>>', self.on_student_select)
        
        # Middle Panel - Student Details
        middle_panel = tk.Frame(main_container, bg='white', relief='raised', bd=2)
        middle_panel.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        # Student Info Section
        info_frame = tk.Frame(middle_panel, bg='white')
        info_frame.pack(fill='x', padx=15, pady=10)
        
        self.student_name_label = tk.Label(info_frame, text="Select a student", 
                                          font=('Helvetica', 16, 'bold'),
                                          bg='white', fg='#2c3e50')
        self.student_name_label.pack(anchor='w')
        
        self.credits_label = tk.Label(info_frame, text="Total Credits: 0 / 5", 
                                     font=('Helvetica', 12),
                                     bg='white', fg='#27ae60')
        self.credits_label.pack(anchor='w', pady=(5, 0))
        
        # Progress bar for credits
        self.credit_progress = ttk.Progressbar(info_frame, length=300, mode='determinate')
        self.credit_progress.pack(anchor='w', pady=5)
        
        # Enrolled Courses Section
        tk.Label(middle_panel, text="📚 Enrolled Courses", 
                font=('Helvetica', 12, 'bold'),
                bg='white', fg='#2c3e50').pack(anchor='w', padx=15, pady=(10, 5))
        
        enrolled_frame = tk.Frame(middle_panel, bg='white')
        enrolled_frame.pack(fill='both', expand=True, padx=15, pady=5)
        
        # Treeview for enrolled courses
        columns = ('Course', 'Credits')
        self.enrolled_tree = ttk.Treeview(enrolled_frame, columns=columns, 
                                         show='headings', height=8)
        self.enrolled_tree.heading('Course', text='Course Name')
        self.enrolled_tree.heading('Credits', text='Credits')
        self.enrolled_tree.column('Course', width=200)
        self.enrolled_tree.column('Credits', width=80)
        
        enrolled_scrollbar = tk.Scrollbar(enrolled_frame, command=self.enrolled_tree.yview)
        self.enrolled_tree.configure(yscrollcommand=enrolled_scrollbar.set)
        
        self.enrolled_tree.pack(side='left', fill='both', expand=True)
        enrolled_scrollbar.pack(side='right', fill='y')
        
        # Unregister button
        tk.Button(middle_panel, text="❌ Unregister Selected Course", 
                 command=self.unregister_course,
                 font=('Helvetica', 10, 'bold'),
                 bg='#e74c3c', fg='white',
                 activebackground='#c0392b',
                 cursor='hand2', relief='raised', bd=2).pack(pady=10)
        
        # Right Panel - Available Courses
        right_panel = tk.Frame(main_container, bg='white', relief='raised', bd=2)
        right_panel.pack(side='left', fill='both', expand=True, padx=(5, 0), pady=5)
        
        tk.Label(right_panel, text="🔍 Available Courses", 
                font=('Helvetica', 14, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=10)
        
        # Search box
        search_frame = tk.Frame(right_panel, bg='white')
        search_frame.pack(fill='x', padx=15, pady=5)
        
        tk.Label(search_frame, text="Search:", bg='white', 
                font=('Helvetica', 10)).pack(side='left', padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_courses)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                               font=('Helvetica', 10), width=25)
        search_entry.pack(side='left', fill='x', expand=True)
        
        # Available courses treeview
        courses_frame = tk.Frame(right_panel, bg='white')
        courses_frame.pack(fill='both', expand=True, padx=15, pady=5)
        
        columns = ('Course', 'Credits', 'Prerequisites')
        self.courses_tree = ttk.Treeview(courses_frame, columns=columns, 
                                        show='headings', height=15)
        self.courses_tree.heading('Course', text='Course Name')
        self.courses_tree.heading('Credits', text='Credits')
        self.courses_tree.heading('Prerequisites', text='Prerequisites')
        self.courses_tree.column('Course', width=150)
        self.courses_tree.column('Credits', width=70)
        self.courses_tree.column('Prerequisites', width=200)
        
        courses_scrollbar = tk.Scrollbar(courses_frame, command=self.courses_tree.yview)
        self.courses_tree.configure(yscrollcommand=courses_scrollbar.set)
        
        self.courses_tree.pack(side='left', fill='both', expand=True)
        courses_scrollbar.pack(side='right', fill='y')
        
        # Register button
        tk.Button(right_panel, text="✅ Register for Selected Course", 
                 command=self.register_course,
                 font=('Helvetica', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 activebackground='#229954',
                 cursor='hand2', relief='raised', bd=2).pack(pady=10)
        
        # Bottom Panel - Messages/Logs
        bottom_panel = tk.Frame(self.root, bg='white', relief='raised', bd=2)
        bottom_panel.pack(fill='x', padx=10, pady=(0, 10))
        
        tk.Label(bottom_panel, text="📝 System Messages", 
                font=('Helvetica', 12, 'bold'),
                bg='white', fg='#2c3e50').pack(anchor='w', padx=10, pady=(5, 0))
        
        self.message_text = scrolledtext.ScrolledText(bottom_panel, height=6, 
                                                     font=('Courier', 9),
                                                     bg='#2c3e50', fg='#ecf0f1',
                                                     wrap='word')
        self.message_text.pack(fill='both', padx=10, pady=10)
        
        self.log_message("System initialized successfully!", "SUCCESS")
    
    def log_message(self, message, msg_type="INFO"):
        """Add message to the log with timestamp and type"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        colors = {
            "INFO": "#3498db",
            "SUCCESS": "#27ae60",
            "ERROR": "#e74c3c",
            "WARNING": "#f39c12"
        }
        
        self.message_text.insert('end', f"[{timestamp}] ", 'timestamp')
        self.message_text.insert('end', f"[{msg_type}] ", msg_type)
        self.message_text.insert('end', f"{message}\n")
        
        self.message_text.tag_config('timestamp', foreground='#95a5a6')
        self.message_text.tag_config(msg_type, foreground=colors.get(msg_type, 'white'))
        
        self.message_text.see('end')
        self.root.update_idletasks()
    
    def refresh_student_list(self):
        """Load all students into the listbox"""
        self.student_listbox.delete(0, 'end')
        try:
            for result in self.prolog.query("student(X)"):
                self.student_listbox.insert('end', result['X'])
        except Exception as e:
            self.log_message(f"Error loading students: {e}", "ERROR")
    
    def on_student_select(self, event):
        """Handle student selection"""
        selection = self.student_listbox.curselection()
        if not selection:
            return
        
        student = self.student_listbox.get(selection[0])
        self.current_student = student
        
        self.student_name_label.config(text=f"👤 Student: {student.upper()}")
        self.log_message(f"Selected student: {student}", "INFO")
        
        # Update student info first
        self.update_student_info(student)
        
        # Then refresh available courses
        self.refresh_available_courses()
    
    def update_student_info(self, student):
        """Update enrolled courses and credit information"""
        # Get total credits
        try:
            total_credits = 0
            credit_results = list(self.prolog.query(f"total_credits({student}, X)"))
            if credit_results:
                total_credits = credit_results[0]['X']
                self.log_message(f"Total credits for {student}: {total_credits}", "INFO")
            else:
                self.log_message(f"No credit data found for {student}", "WARNING")
            
            self.credits_label.config(text=f"Total Credits: {total_credits} / 5")
            self.credit_progress['value'] = (total_credits / 5) * 100
            
            # Change color based on credit usage
            if total_credits >= 5:
                self.credits_label.config(fg='#e74c3c')  # Red
            elif total_credits >= 4:
                self.credits_label.config(fg='#f39c12')  # Orange
            else:
                self.credits_label.config(fg='#27ae60')  # Green
        except Exception as e:
            self.log_message(f"Error calculating credits: {str(e)}", "ERROR")
            print(f"DEBUG - Credit calculation error: {e}")
        
        # Update enrolled courses
        self.enrolled_tree.delete(*self.enrolled_tree.get_children())
        try:
            enrolled_query = f"enrolled({student}, X)"
            self.log_message(f"Querying: {enrolled_query}", "INFO")
            
            enrolled_results = list(self.prolog.query(enrolled_query))
            self.log_message(f"Found {len(enrolled_results)} enrolled courses", "INFO")
            
            for result in enrolled_results:
                course = result['X']
                # Get credits for this course
                credits = 0
                course_query = f"course({course}, C)"
                credit_results = list(self.prolog.query(course_query))
                if credit_results:
                    credits = credit_results[0]['C']
                
                self.enrolled_tree.insert('', 'end', values=(course, credits))
                self.log_message(f"  - {course}: {credits} credits", "SUCCESS")
        except Exception as e:
            self.log_message(f"Error loading enrolled courses: {str(e)}", "ERROR")
            print(f"DEBUG - Enrolled courses error: {e}")
    
    def refresh_available_courses(self):
        """Refresh the list of available courses"""
        self.courses_tree.delete(*self.courses_tree.get_children())
        
        try:
            self.log_message("Loading available courses...", "INFO")
            course_results = list(self.prolog.query("course(X, C)"))
            self.log_message(f"Found {len(course_results)} total courses", "INFO")
            
            for result in course_results:
                course = result['X']
                credits = result['C']
                
                # Get prerequisites
                prereqs = []
                prereq_query = f"prereq(P, {course})"
                prereq_results = list(self.prolog.query(prereq_query))
                
                for p_result in prereq_results:
                    prereqs.append(p_result['P'])
                
                prereq_str = ", ".join(prereqs) if prereqs else "None"
                
                self.courses_tree.insert('', 'end', values=(course, credits, prereq_str))
            
            self.log_message("Available courses loaded successfully", "SUCCESS")
        except Exception as e:
            self.log_message(f"Error loading courses: {str(e)}", "ERROR")
            print(f"DEBUG - Available courses error: {e}")
            import traceback
            traceback.print_exc()
    
    def filter_courses(self, *args):
        """Filter courses based on search text"""
        search_text = self.search_var.get().lower()
        self.courses_tree.delete(*self.courses_tree.get_children())
        
        try:
            course_results = list(self.prolog.query("course(X, C)"))
            
            for result in course_results:
                course = result['X']
                if search_text in course.lower():
                    credits = result['C']
                    
                    prereqs = []
                    prereq_results = list(self.prolog.query(f"prereq(P, {course})"))
                    for p_result in prereq_results:
                        prereqs.append(p_result['P'])
                    
                    prereq_str = ", ".join(prereqs) if prereqs else "None"
                    self.courses_tree.insert('', 'end', values=(course, credits, prereq_str))
        except Exception as e:
            self.log_message(f"Error filtering courses: {str(e)}", "ERROR")
            print(f"DEBUG - Filter error: {e}")
    
    def register_course(self):
        """Register student for selected course"""
        if not hasattr(self, 'current_student'):
            messagebox.showwarning("Warning", "Please select a student first!")
            return
        
        selection = self.courses_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a course to register!")
            return
        
        course = self.courses_tree.item(selection[0])['values'][0]
        student = self.current_student
        
        # Check specific reasons why registration might fail
        error_message = self.check_registration_requirements(student, course)
        
        if error_message:
            # Show specific error message
            self.log_message(f"❌ {error_message}", "ERROR")
            messagebox.showerror("Cannot Register", error_message)
            return
        
        # If all checks pass, register the student
        try:
            register_query = f"assert(enrolled({student}, {course}))"
            list(self.prolog.query(register_query))
            
            self.log_message(f"✅ Successfully registered {student} for {course}!", "SUCCESS")
            messagebox.showinfo("Success", f"Successfully registered {student} for {course}!")
            self.update_student_info(student)
            
        except Exception as e:
            error_msg = str(e)
            self.log_message(f"❌ Error during registration: {error_msg}", "ERROR")
            messagebox.showerror("Error", f"Registration error: {error_msg}")
    
    def check_registration_requirements(self, student, course):
        """Check all registration requirements and return error message if any"""
        
        # Check 1: Already enrolled?
        enrolled_query = f"enrolled({student}, {course})"
        if list(self.prolog.query(enrolled_query)):
            return f"{student} cannot register for {course} because already enrolled."
        
        # Check 2: Prerequisites met?
        prereq_query = f"prereq(X, {course})"
        prereqs = list(self.prolog.query(prereq_query))
        
        for prereq in prereqs:
            prereq_course = prereq['X']
            enrolled_prereq_query = f"enrolled({student}, {prereq_course})"
            if not list(self.prolog.query(enrolled_prereq_query)):
                return f"{student} cannot register for {course} because they have not completed the prerequisite course {prereq_course}."
        
        # Check 3: Credit limit
        # Get current credits
        total_credits = 0
        credit_query = f"total_credits({student}, X)"
        credit_results = list(self.prolog.query(credit_query))
        if credit_results:
            total_credits = credit_results[0]['X']
        
        # Get credits for the course to be added
        course_credits = 0
        course_query = f"course({course}, C)"
        course_results = list(self.prolog.query(course_query))
        if course_results:
            course_credits = course_results[0]['C']
        
        if total_credits + course_credits > 5:
            return f"{student} cannot register for {course} because the credit limit exceeds. Current: {total_credits}, Course: {course_credits}, Max: 5"
        
        # All checks passed
        return None
    
    def unregister_course(self):
        """Unregister student from selected course"""
        if not hasattr(self, 'current_student'):
            messagebox.showwarning("Warning", "Please select a student first!")
            return
        
        selection = self.enrolled_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a course to unregister!")
            return
        
        course = self.enrolled_tree.item(selection[0])['values'][0]
        student = self.current_student
        
        # Confirm unregistration
        if messagebox.askyesno("Confirm", f"Unregister {student} from {course}?"):
            try:
                query = f"unregister({student}, {course})"
                list(self.prolog.query(query))
                self.log_message(f"✅ Successfully unregistered {student} from {course}", "SUCCESS")
                messagebox.showinfo("Success", f"Successfully unregistered from {course}!")
                self.update_student_info(student)
            except Exception as e:
                self.log_message(f"Error during unregistration: {e}", "ERROR")
                messagebox.showerror("Error", f"Unregistration error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = StudentCoursePlannerGUI(root)
    root.mainloop()