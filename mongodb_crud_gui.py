import tkinter as tk
from tkinter import messagebox, ttk, font
from pymongo import MongoClient
import re


class EmployeeManager:
    def __init__(self, root):
        self.root = root
        self.setup_database()
        self.setup_gui()

    def setup_database(self):
        """Initialize MongoDB connection"""
        try:
            self.client = MongoClient("mongodb://localhost:27017/")
            self.db = self.client["EmployeesData"]
            self.collection = self.db["Employee"]
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to MongoDB: {str(e)}")

    def setup_gui(self):
        """Setup the main GUI"""
        self.root.title("Employee Management System")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        self.root.resizable(True, True)

        # Configure styles
        self.setup_styles()

        # Create main frames
        self.create_header()
        self.create_input_frame()
        self.create_buttons_frame()
        self.create_display_frame()
        self.create_status_bar()

        # Load initial data
        self.read_data()

    def setup_styles(self):
        """Configure custom styles"""
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        self.label_font = font.Font(family="Arial", size=10, weight="bold")
        self.button_font = font.Font(family="Arial", size=9, weight="bold")

        # Configure ttk styles
        style = ttk.Style()
        style.theme_use('clam')

        # Custom button style
        style.configure('Custom.TButton',
                        font=self.button_font,
                        padding=(10, 5))

        # Custom entry style
        style.configure('Custom.TEntry',
                        fieldbackground='white',
                        borderwidth=2,
                        relief='solid')

    def create_header(self):
        """Create header section"""
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                               text="🏢 Employee Management System",
                               font=self.title_font,
                               fg='white',
                               bg='#2c3e50')
        title_label.pack(expand=True)

    def create_input_frame(self):
        """Create input fields section"""
        input_frame = tk.LabelFrame(self.root,
                                    text="Employee Information",
                                    font=self.label_font,
                                    bg='#ecf0f1',
                                    fg='#2c3e50',
                                    padx=20,
                                    pady=15)
        input_frame.pack(fill='x', padx=20, pady=10)

        # Employee ID
        tk.Label(input_frame, text="Employee ID:", font=self.label_font, bg='#ecf0f1').grid(row=0, column=0, sticky='w',
                                                                                            pady=5)
        self.entry_id = ttk.Entry(input_frame, style='Custom.TEntry', width=25)
        self.entry_id.grid(row=0, column=1, padx=10, pady=5, sticky='ew')

        # Name
        tk.Label(input_frame, text="Full Name:", font=self.label_font, bg='#ecf0f1').grid(row=1, column=0, sticky='w',
                                                                                          pady=5)
        self.entry_name = ttk.Entry(input_frame, style='Custom.TEntry', width=25)
        self.entry_name.grid(row=1, column=1, padx=10, pady=5, sticky='ew')

        # Department
        tk.Label(input_frame, text="Department:", font=self.label_font, bg='#ecf0f1').grid(row=2, column=0, sticky='w',
                                                                                           pady=5)
        self.entry_dept = ttk.Combobox(input_frame,
                                       values=['HR', 'IT', 'Finance', 'Marketing', 'Operations', 'Sales'],
                                       width=23)
        self.entry_dept.grid(row=2, column=1, padx=10, pady=5, sticky='ew')

        # Search
        tk.Label(input_frame, text="Search by ID:", font=self.label_font, bg='#ecf0f1').grid(row=0, column=2,
                                                                                             sticky='w', padx=(20, 0),
                                                                                             pady=5)
        self.search_entry = ttk.Entry(input_frame, style='Custom.TEntry', width=20)
        self.search_entry.grid(row=0, column=3, padx=10, pady=5, sticky='ew')
        self.search_entry.bind('<KeyRelease>', self.search_employee)

        # Configure grid weights
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)

    def create_buttons_frame(self):
        """Create buttons section"""
        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(fill='x', padx=20, pady=10)

        # Button configurations
        button_configs = [
            ("➕ Insert", self.insert_data, '#27ae60'),
            ("📖 Refresh", self.read_data, '#3498db'),
            ("✏️ Update", self.update_data, '#f39c12'),
            ("🗑️ Delete", self.delete_data, '#e74c3c'),
            ("🧹 Clear", self.clear_fields, '#95a5a6')
        ]

        for i, (text, command, color) in enumerate(button_configs):
            btn = tk.Button(buttons_frame,
                            text=text,
                            command=command,
                            font=self.button_font,
                            bg=color,
                            fg='white',
                            relief='flat',
                            padx=15,
                            pady=8,
                            cursor='hand2')
            btn.pack(side='left', padx=5, expand=True, fill='x')

            # Hover effects
            btn.bind('<Enter>', lambda e, b=btn, c=color: b.configure(bg=self.darken_color(c)))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))

    def create_display_frame(self):
        """Create data display section"""
        display_frame = tk.LabelFrame(self.root,
                                      text="Employee Records",
                                      font=self.label_font,
                                      bg='#ecf0f1',
                                      fg='#2c3e50',
                                      padx=10,
                                      pady=10)
        display_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Create Treeview for better data display
        columns = ('ID', 'Name', 'Department')
        self.tree = ttk.Treeview(display_frame, columns=columns, show='headings', height=12)

        # Configure columns
        self.tree.heading('ID', text='Employee ID')
        self.tree.heading('Name', text='Full Name')
        self.tree.heading('Department', text='Department')

        self.tree.column('ID', width=120, anchor='center')
        self.tree.column('Name', width=200, anchor='w')
        self.tree.column('Department', width=150, anchor='center')

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(display_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(display_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack treeview and scrollbars
        self.tree.pack(side='left', fill='both', expand=True)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')

        # Bind double-click to populate fields
        self.tree.bind('<Double-1>', self.on_item_select)

    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = tk.Label(self.root,
                                   text="Ready",
                                   relief='sunken',
                                   anchor='w',
                                   bg='#34495e',
                                   fg='white',
                                   font=('Arial', 9))
        self.status_bar.pack(side='bottom', fill='x')

    def darken_color(self, color):
        """Darken a hex color for hover effect"""
        color_map = {
            '#27ae60': '#229954',
            '#3498db': '#2980b9',
            '#f39c12': '#e67e22',
            '#e74c3c': '#c0392b',
            '#95a5a6': '#7f8c8d'
        }
        return color_map.get(color, color)

    def validate_input(self, emp_id, name, dept):
        """Validate input data"""
        if not emp_id or not name or not dept:
            messagebox.showwarning("Input Error", "Please fill all fields")
            return False

        if not re.match("^[A-Za-z0-9]+$", emp_id):
            messagebox.showwarning("Input Error", "Employee ID should contain only letters and numbers")
            return False

        if not re.match("^[A-Za-z ]+$", name):
            messagebox.showwarning("Input Error", "Name should contain only letters and spaces")
            return False

        return True

    def insert_data(self):
        """Insert new employee record"""
        emp_id = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        dept = self.entry_dept.get().strip()

        if not self.validate_input(emp_id, name, dept):
            return

        try:
            # Check if employee ID already exists
            if self.collection.find_one({"emp_id": emp_id}):
                messagebox.showwarning("Duplicate Entry", "Employee ID already exists")
                return

            self.collection.insert_one({"emp_id": emp_id, "name": name, "department": dept})
            messagebox.showinfo("Success", "Employee record inserted successfully!")
            self.clear_fields()
            self.read_data()
            self.update_status(f"Inserted employee: {name}")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to insert record: {str(e)}")

    def read_data(self):
        """Read and display all employee records"""
        try:
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)

            records = self.collection.find().sort("emp_id")
            count = 0
            for record in records:
                self.tree.insert('', 'end', values=(record['emp_id'], record['name'], record['department']))
                count += 1

            self.update_status(f"Loaded {count} employee records")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to read records: {str(e)}")

    def update_data(self):
        """Update existing employee record"""
        emp_id = self.entry_id.get().strip()
        new_name = self.entry_name.get().strip()
        new_dept = self.entry_dept.get().strip()

        if not emp_id:
            messagebox.showwarning("Input Error", "Enter Employee ID to update")
            return

        if not self.validate_input(emp_id, new_name, new_dept):
            return

        try:
            result = self.collection.update_one(
                {"emp_id": emp_id},
                {"$set": {"name": new_name, "department": new_dept}}
            )

            if result.modified_count > 0:
                messagebox.showinfo("Success", "Employee record updated successfully!")
                self.clear_fields()
                self.read_data()
                self.update_status(f"Updated employee: {emp_id}")
            else:
                messagebox.showwarning("Not Found", "Employee ID not found")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to update record: {str(e)}")

    def delete_data(self):
        """Delete employee record"""
        emp_id = self.entry_id.get().strip()

        if not emp_id:
            messagebox.showwarning("Input Error", "Enter Employee ID to delete")
            return

        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete employee {emp_id}?"):
            return

        try:
            result = self.collection.delete_one({"emp_id": emp_id})

            if result.deleted_count > 0:
                messagebox.showinfo("Success", "Employee record deleted successfully!")
                self.clear_fields()
                self.read_data()
                self.update_status(f"Deleted employee: {emp_id}")
            else:
                messagebox.showwarning("Not Found", "Employee ID not found")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to delete record: {str(e)}")

    def clear_fields(self):
        """Clear all input fields"""
        self.entry_id.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)
        self.entry_dept.set('')
        self.search_entry.delete(0, tk.END)
        self.update_status("Fields cleared")

    def search_employee(self, event=None):
        """Search employee by ID"""
        search_id = self.search_entry.get().strip()

        if not search_id:
            self.read_data()
            return

        try:
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)

            records = self.collection.find({"emp_id": {"$regex": search_id, "$options": "i"}})
            count = 0
            for record in records:
                self.tree.insert('', 'end', values=(record['emp_id'], record['name'], record['department']))
                count += 1

            self.update_status(f"Found {count} matching records")
        except Exception as e:
            messagebox.showerror("Search Error", f"Failed to search: {str(e)}")

    def on_item_select(self, event):
        """Handle item selection in treeview"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']

            # Populate fields with selected data
            self.clear_fields()
            self.entry_id.insert(0, values[0])
            self.entry_name.insert(0, values[1])
            self.entry_dept.set(values[2])

    def update_status(self, message):
        """Update status bar message"""
        self.status_bar.config(text=message)
        self.root.after(3000, lambda: self.status_bar.config(text="Ready"))


def main():
    root = tk.Tk()
    app = EmployeeManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
import tkinter as tk
from tkinter import messagebox, ttk, font
from pymongo import MongoClient
import re


class EmployeeManager:
    def __init__(self, root):
        self.root = root
        self.setup_database()
        self.setup_gui()

    def setup_database(self):
        """Initialize MongoDB connection"""
        try:
            self.client = MongoClient("mongodb://localhost:27017/")
            self.db = self.client["EmployeesData"]
            self.collection = self.db["Employee"]
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to MongoDB: {str(e)}")

    def setup_gui(self):
        """Setup the main GUI"""
        self.root.title("Employee Management System")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        self.root.resizable(True, True)

        # Configure styles
        self.setup_styles()

        # Create main frames
        self.create_header()
        self.create_input_frame()
        self.create_buttons_frame()
        self.create_display_frame()
        self.create_status_bar()

        # Load initial data
        self.read_data()

    def setup_styles(self):
        """Configure custom styles"""
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        self.label_font = font.Font(family="Arial", size=10, weight="bold")
        self.button_font = font.Font(family="Arial", size=9, weight="bold")

        # Configure ttk styles
        style = ttk.Style()
        style.theme_use('clam')

        # Custom button style
        style.configure('Custom.TButton',
                        font=self.button_font,
                        padding=(10, 5))

        # Custom entry style
        style.configure('Custom.TEntry',
                        fieldbackground='white',
                        borderwidth=2,
                        relief='solid')

    def create_header(self):
        """Create header section"""
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                               text="🏢 Employee Management System",
                               font=self.title_font,
                               fg='white',
                               bg='#2c3e50')
        title_label.pack(expand=True)

    def create_input_frame(self):
        """Create input fields section"""
        input_frame = tk.LabelFrame(self.root,
                                    text="Employee Information",
                                    font=self.label_font,
                                    bg='#ecf0f1',
                                    fg='#2c3e50',
                                    padx=20,
                                    pady=15)
        input_frame.pack(fill='x', padx=20, pady=10)

        # Employee ID
        tk.Label(input_frame, text="Employee ID:", font=self.label_font, bg='#ecf0f1').grid(row=0, column=0, sticky='w',
                                                                                            pady=5)
        self.entry_id = ttk.Entry(input_frame, style='Custom.TEntry', width=25)
        self.entry_id.grid(row=0, column=1, padx=10, pady=5, sticky='ew')

        # Name
        tk.Label(input_frame, text="Full Name:", font=self.label_font, bg='#ecf0f1').grid(row=1, column=0, sticky='w',
                                                                                          pady=5)
        self.entry_name = ttk.Entry(input_frame, style='Custom.TEntry', width=25)
        self.entry_name.grid(row=1, column=1, padx=10, pady=5, sticky='ew')

        # Department
        tk.Label(input_frame, text="Department:", font=self.label_font, bg='#ecf0f1').grid(row=2, column=0, sticky='w',
                                                                                           pady=5)
        self.entry_dept = ttk.Combobox(input_frame,
                                       values=['HR', 'IT', 'Finance', 'Marketing', 'Operations', 'Sales'],
                                       width=23)
        self.entry_dept.grid(row=2, column=1, padx=10, pady=5, sticky='ew')

        # Search
        tk.Label(input_frame, text="Search by ID:", font=self.label_font, bg='#ecf0f1').grid(row=0, column=2,
                                                                                             sticky='w', padx=(20, 0),
                                                                                             pady=5)
        self.search_entry = ttk.Entry(input_frame, style='Custom.TEntry', width=20)
        self.search_entry.grid(row=0, column=3, padx=10, pady=5, sticky='ew')
        self.search_entry.bind('<KeyRelease>', self.search_employee)

        # Configure grid weights
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)

    def create_buttons_frame(self):
        """Create buttons section"""
        buttons_frame = tk.Frame(self.root, bg='#f0f0f0')
        buttons_frame.pack(fill='x', padx=20, pady=10)

        # Button configurations
        button_configs = [
            ("➕ Insert", self.insert_data, '#27ae60'),
            ("📖 Refresh", self.read_data, '#3498db'),
            ("✏️ Update", self.update_data, '#f39c12'),
            ("🗑️ Delete", self.delete_data, '#e74c3c'),
            ("🧹 Clear", self.clear_fields, '#95a5a6')
        ]

        for i, (text, command, color) in enumerate(button_configs):
            btn = tk.Button(buttons_frame,
                            text=text,
                            command=command,
                            font=self.button_font,
                            bg=color,
                            fg='white',
                            relief='flat',
                            padx=15,
                            pady=8,
                            cursor='hand2')
            btn.pack(side='left', padx=5, expand=True, fill='x')

            # Hover effects
            btn.bind('<Enter>', lambda e, b=btn, c=color: b.configure(bg=self.darken_color(c)))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))

    def create_display_frame(self):
        """Create data display section"""
        display_frame = tk.LabelFrame(self.root,
                                      text="Employee Records",
                                      font=self.label_font,
                                      bg='#ecf0f1',
                                      fg='#2c3e50',
                                      padx=10,
                                      pady=10)
        display_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Create Treeview for better data display
        columns = ('ID', 'Name', 'Department')
        self.tree = ttk.Treeview(display_frame, columns=columns, show='headings', height=12)

        # Configure columns
        self.tree.heading('ID', text='Employee ID')
        self.tree.heading('Name', text='Full Name')
        self.tree.heading('Department', text='Department')

        self.tree.column('ID', width=120, anchor='center')
        self.tree.column('Name', width=200, anchor='w')
        self.tree.column('Department', width=150, anchor='center')

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(display_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(display_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Pack treeview and scrollbars
        self.tree.pack(side='left', fill='both', expand=True)
        v_scrollbar.pack(side='right', fill='y')
        h_scrollbar.pack(side='bottom', fill='x')

        # Bind double-click to populate fields
        self.tree.bind('<Double-1>', self.on_item_select)

    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = tk.Label(self.root,
                                   text="Ready",
                                   relief='sunken',
                                   anchor='w',
                                   bg='#34495e',
                                   fg='white',
                                   font=('Arial', 9))
        self.status_bar.pack(side='bottom', fill='x')

    def darken_color(self, color):
        """Darken a hex color for hover effect"""
        color_map = {
            '#27ae60': '#229954',
            '#3498db': '#2980b9',
            '#f39c12': '#e67e22',
            '#e74c3c': '#c0392b',
            '#95a5a6': '#7f8c8d'
        }
        return color_map.get(color, color)

    def validate_input(self, emp_id, name, dept):
        """Validate input data"""
        if not emp_id or not name or not dept:
            messagebox.showwarning("Input Error", "Please fill all fields")
            return False

        if not re.match("^[A-Za-z0-9]+$", emp_id):
            messagebox.showwarning("Input Error", "Employee ID should contain only letters and numbers")
            return False

        if not re.match("^[A-Za-z ]+$", name):
            messagebox.showwarning("Input Error", "Name should contain only letters and spaces")
            return False

        return True

    def insert_data(self):
        """Insert new employee record"""
        emp_id = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        dept = self.entry_dept.get().strip()

        if not self.validate_input(emp_id, name, dept):
            return

        try:
            # Check if employee ID already exists
            if self.collection.find_one({"emp_id": emp_id}):
                messagebox.showwarning("Duplicate Entry", "Employee ID already exists")
                return

            self.collection.insert_one({"emp_id": emp_id, "name": name, "department": dept})
            messagebox.showinfo("Success", "Employee record inserted successfully!")
            self.clear_fields()
            self.read_data()
            self.update_status(f"Inserted employee: {name}")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to insert record: {str(e)}")

    def read_data(self):
        """Read and display all employee records"""
        try:
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)

            records = self.collection.find().sort("emp_id")
            count = 0
            for record in records:
                self.tree.insert('', 'end', values=(record['emp_id'], record['name'], record['department']))
                count += 1

            self.update_status(f"Loaded {count} employee records")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to read records: {str(e)}")

    def update_data(self):
        """Update existing employee record"""
        emp_id = self.entry_id.get().strip()
        new_name = self.entry_name.get().strip()
        new_dept = self.entry_dept.get().strip()

        if not emp_id:
            messagebox.showwarning("Input Error", "Enter Employee ID to update")
            return

        if not self.validate_input(emp_id, new_name, new_dept):
            return

        try:
            result = self.collection.update_one(
                {"emp_id": emp_id},
                {"$set": {"name": new_name, "department": new_dept}}
            )

            if result.modified_count > 0:
                messagebox.showinfo("Success", "Employee record updated successfully!")
                self.clear_fields()
                self.read_data()
                self.update_status(f"Updated employee: {emp_id}")
            else:
                messagebox.showwarning("Not Found", "Employee ID not found")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to update record: {str(e)}")

    def delete_data(self):
        """Delete employee record"""
        emp_id = self.entry_id.get().strip()

        if not emp_id:
            messagebox.showwarning("Input Error", "Enter Employee ID to delete")
            return

        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete employee {emp_id}?"):
            return

        try:
            result = self.collection.delete_one({"emp_id": emp_id})

            if result.deleted_count > 0:
                messagebox.showinfo("Success", "Employee record deleted successfully!")
                self.clear_fields()
                self.read_data()
                self.update_status(f"Deleted employee: {emp_id}")
            else:
                messagebox.showwarning("Not Found", "Employee ID not found")
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to delete record: {str(e)}")

    def clear_fields(self):
        """Clear all input fields"""
        self.entry_id.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)
        self.entry_dept.set('')
        self.search_entry.delete(0, tk.END)
        self.update_status("Fields cleared")

    def search_employee(self, event=None):
        """Search employee by ID"""
        search_id = self.search_entry.get().strip()

        if not search_id:
            self.read_data()
            return

        try:
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)

            records = self.collection.find({"emp_id": {"$regex": search_id, "$options": "i"}})
            count = 0
            for record in records:
                self.tree.insert('', 'end', values=(record['emp_id'], record['name'], record['department']))
                count += 1

            self.update_status(f"Found {count} matching records")
        except Exception as e:
            messagebox.showerror("Search Error", f"Failed to search: {str(e)}")

    def on_item_select(self, event):
        """Handle item selection in treeview"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']

            # Populate fields with selected data
            self.clear_fields()
            self.entry_id.insert(0, values[0])
            self.entry_name.insert(0, values[1])
            self.entry_dept.set(values[2])

    def update_status(self, message):
        """Update status bar message"""
        self.status_bar.config(text=message)
        self.root.after(3000, lambda: self.status_bar.config(text="Ready"))

def main():
    root = tk.Tk()
    app = EmployeeManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
