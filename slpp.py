import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import sqlite3
import time
import datetime

class OnlineExam:
    def __init__(self, root):
        self.root = root
        self.root.title("Online Examination System")
        self.root.geometry("620x520")
        self.root.resizable(False, False)

        self.bg_color = "#f0f4f8"
        self.primary_color = "#004e98"
        self.secondary_color = "#8fe3f8"
        self.text_color = "#333333"
        self.timer_color = "#d9534f"
        self.root.config(bg=self.bg_color)
        self.style = ttk.Style(self.root)
        self.style.theme_use('clam')
        self.style.configure("TButton", font=("Calibri", 14, "bold"),
                             background=self.primary_color,
                             foreground="white")
        self.style.map("TButton", background=[('active', self.secondary_color)],
                       foreground=[('active', self.primary_color)])
        self.style.configure("TProgressbar", troughcolor="#cccccc",
                             background=self.primary_color, thickness=15)
        self.style.configure("TCheckbutton", background=self.bg_color,
                             foreground=self.text_color, font=("Calibri", 12))
        self.style.configure("TRadiobutton", background=self.bg_color,
                             foreground=self.text_color, font=("Calibri", 12))

        self.user_data = {}
        self.questions = [
            {
                "question": "The quadratic equation (62x)**2 + 5x - 3 = 0 has two roots?",
                "options": ["1/2 and -3", "-1/2 and 3", "1/2 and 3", "-1/2 and -3"],
                "answer": "1/2 and -3"
            },
            {
                "question": "What is the result of 1754/26?",
                "options": ["67", "49", "59", "65"],
                "answer": "67"
            },
            {
                "question": "How many types of Fourier series are there?",
                "options": ["2", "4", "7", "All of the above"],
                "answer": "4"
            },
            {
                "question": "How many types of probability distribution are there?",
                "options": ["2", "6", "10", "All of the above"],
                "answer": "2"
            }
        ]
        self.q_no = 0
        self.selected_answer = tk.StringVar()
        self.score = 0
        self.time_per_question = 15
        self.timer_id = None
        self.start_time = None
        self.end_time = None

        self.create_database()
        self.create_user_form()

    def create_database(self):
        self.conn = sqlite3.connect('exam_results.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                date TEXT NOT NULL,
                duration TEXT NOT NULL,
                score INTEGER NOT NULL
            )
        ''')
        self.conn.commit()

    def create_user_form(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        container = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        container.pack(fill="both", expand=True)

        tk.Label(container, text="🚀 Online Examination System 🚀",
                 font=("Calibri", 22, "bold"), bg=self.bg_color,
                 fg=self.primary_color).pack(pady=(0, 25))
        tk.Label(container, text="Enter Your Details",
                 font=("Calibri", 16, "italic"), bg=self.bg_color,
                 fg=self.text_color).pack(pady=(0, 10))

        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        tk.Label(container, text="Full Name:", font=("Calibri", 12),
                 bg=self.bg_color, anchor="w", fg=self.text_color).pack(fill='x')
        self.name_entry = tk.Entry(container, textvariable=self.name_var,
                                  font=("Calibri", 12), bd=1, relief="solid")
        self.name_entry.pack(fill='x', pady=(0, 15))

        tk.Label(container, text="Email Address:", font=("Calibri", 12),
                 bg=self.bg_color, anchor="w", fg=self.text_color).pack(fill='x')
        self.email_entry = tk.Entry(container, textvariable=self.email_var,
                                   font=("Calibri", 12), bd=1, relief="solid")
        self.email_entry.pack(fill='x', pady=(0, 15))

        tk.Label(container, text="Phone Number:", font=("Calibri", 12),
                 bg=self.bg_color, anchor="w", fg=self.text_color).pack(fill='x')
        self.phone_entry = tk.Entry(container, textvariable=self.phone_var,
                                   font=("Calibri", 12), bd=1, relief="solid")
        self.phone_entry.pack(fill='x', pady=(0, 25))

        start_btn = ttk.Button(container, text="Start Exam", command=self.submit_user_data)
        start_btn.pack(pady=10, ipady=5, ipadx=10)

    def submit_user_data(self):
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        phone = self.phone_var.get().strip()

        if not name or not email or not phone:
            messagebox.showwarning("Input Error", "Please fill all the fields!")
            return
        if "@" not in email or "." not in email:
            messagebox.showwarning("Input Error", "Please enter a valid email!")
            return
        if not phone.isdigit() or len(phone) < 7:
            messagebox.showwarning("Input Error", "Please enter a valid phone number!")
            return

        self.user_data = {
            "name": name,
            "email": email,
            "phone": phone
        }
        self.start_exam()

    def start_exam(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.selected_answer.set('')
        self.score = 0
        self.q_no = 0
        # Set the exam date and time automatically
        self.user_data['date'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.create_widgets()
        self.start_time = time.time()
        self.display_question()

    def create_widgets(self):
        self.container = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=20)
        self.container.pack(fill="both", expand=True)

        self.progress_label = tk.Label(self.container, text="", font=("Calibri", 12), bg=self.bg_color,
                                       fg=self.text_color)
        self.progress_label.pack(anchor="e")

        self.progress = ttk.Progressbar(self.container, orient="horizontal", length=550, mode="determinate")
        self.progress.pack(pady=(5, 20))
        self.progress["maximum"] = len(self.questions)
        self.progress["value"] = 0

        self.question_label = tk.Label(self.container, text="", font=("Calibri", 16, "bold"), wraplength=570,
                                       justify="left", bg=self.bg_color, fg=self.primary_color)
        self.question_label.pack(pady=(0, 15))

        self.radio_buttons = []
        for i in range(4):
            rb = ttk.Radiobutton(self.container, text="", variable=self.selected_answer, value="",
                                 style="TRadiobutton")
            rb.pack(fill="x", pady=5, padx=10, anchor="w")
            self.radio_buttons.append(rb)

        self.timer_label = tk.Label(self.container, text="", font=("Calibri", 14), bg=self.bg_color,
                                    fg=self.timer_color)
        self.timer_label.pack(pady=(20, 0))

        self.next_button = ttk.Button(self.container, text="Next", command=self.next_question)
        self.next_button.pack(pady=30, ipady=5, ipadx=10)

    def display_question(self):
        self.selected_answer.set('')
        q = self.questions[self.q_no]

        self.progress_label.config(text=f"Question {self.q_no + 1} of {len(self.questions)}")
        self.progress["value"] = self.q_no

        self.question_label.config(text=q['question'])

        for i, option in enumerate(q['options']):
            self.radio_buttons[i].config(text=option, value=option)

        if self.q_no == len(self.questions) - 1:
            self.next_button.config(text="Submit")
        else:
            self.next_button.config(text="Next")

        self.remaining_time = self.time_per_question
        self.update_timer()

    def update_timer(self):
        self.timer_label.config(text=f"Time Remaining: {self.remaining_time} seconds")
        if self.remaining_time > 0:
            self.remaining_time -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            messagebox.showinfo("Time's up!", "Time is over for this question. Moving to the next.")
            self.next_question()

    def next_question(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        selected = self.selected_answer.get()
        if not selected:
            messagebox.showwarning("Warning", "Please select an answer!")
            self.remaining_time = self.time_per_question
            self.update_timer()
            return

        if selected == self.questions[self.q_no]['answer']:
            self.score += 1

        self.q_no += 1

        if self.q_no == len(self.questions):
            self.show_result()
        else:
            self.display_question()

    def show_result(self):
        self.end_time = time.time()
        duration_sec = int(self.end_time - self.start_time)
        mins, secs = divmod(duration_sec, 60)
        self.user_data['duration'] = f"{mins:02d}:{secs:02d}"

        self.save_result_to_db()

        for widget in self.root.winfo_children():
            widget.destroy()

        result_frame = tk.Frame(self.root, bg=self.bg_color, padx=30, pady=30)
        result_frame.pack(fill="both", expand=True)

        tk.Label(result_frame, text="✅ Exam Completed! ✅", font=("Calibri", 22, "bold"),
                 bg=self.bg_color, fg=self.primary_color).pack(pady=(0, 20))

        tk.Label(result_frame, text="Your Result", font=("Calibri", 16, "italic"),
                 bg=self.bg_color, fg=self.text_color).pack(pady=(0, 10))

        result_text = (f"Name: {self.user_data['name']}\n"
                       f"Email: {self.user_data['email']}\n"
                       f"Phone: {self.user_data['phone']}\n"
                       f"Exam Date: {self.user_data['date']}\n"
                       f"Duration: {self.user_data['duration']}\n\n"
                       f"Your Score: {self.score} out of {len(self.questions)}")

        tk.Label(result_frame, text=result_text, justify="left", font=("Calibri", 14),
                 bg=self.bg_color, fg=self.text_color).pack(pady=(0, 20))

        close_btn = ttk.Button(result_frame, text="Close", command=self.root.destroy)
        close_btn.pack(pady=10, ipady=5, ipadx=10)

    def save_result_to_db(self):
        try:
            self.cursor.execute(
                "INSERT INTO results (name, email, phone, date, duration, score) VALUES (?, ?, ?, ?, ?, ?)",
                (self.user_data['name'], self.user_data['email'], self.user_data['phone'],
                 self.user_data['date'], self.user_data['duration'], self.score)
            )
            self.conn.commit()
            print("Results saved to database successfully!")
        except sqlite3.Error as e:
            print(f"Error saving to database: {e}")
        finally:
            self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = OnlineExam(root)
    root.mainloop()
