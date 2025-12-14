import tkinter as tk
from tkinter import messagebox
from pages.inbox_page import InboxPage
from utils.database import validate_login
import os

class LoginPage:
    def __init__(self, root):
        self.root = root
        self.root.title("EncryptedEmailSystem - Login")
        self.root.geometry("420x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#f1f3f4")

        # --- LOAD AND RESIZE ICONS ---
        try:
            # 1. Load the original images
            self.img_open_raw = tk.PhotoImage(file="assets/open_eye.png")
            self.img_closed_raw = tk.PhotoImage(file="assets/closed_eye.png")
            
            # 2. Resize them (Shrink by factor of 8)
            # NOTE: Change (8, 8) to (4, 4) to make bigger, or (12, 12) to make smaller.
            self.img_open = self.img_open_raw.subsample(8, 8)
            self.img_closed = self.img_closed_raw.subsample(8, 8)
            
            self.use_icons = True
        except Exception as e:
            print(f"Icon Load Error: {e}")
            print("Make sure 'assets/open_eye.png' and 'assets/closed_eye.png' exist.")
            self.use_icons = False

        # ---------- CENTER CARD ----------
        card = tk.Frame(root, bg="white")
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=460)

        # ---------- HEADER ----------
        tk.Label(
            card,
            text="EncryptedEmailSystem",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#202124"
        ).pack(pady=(35, 5))

        tk.Label(
            card,
            text="Sign in to continue",
            font=("Segoe UI", 11),
            bg="white",
            fg="#5f6368"
        ).pack(pady=(0, 30))

        # ---------- EMAIL ----------
        tk.Label(
            card,
            text="Email",
            font=("Segoe UI", 10),
            bg="white",
            fg="#5f6368",
            anchor="w"
        ).pack(fill="x", padx=35)

        self.email_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1
        )
        self.email_entry.pack(fill="x", padx=35, pady=(6, 18), ipady=6)

        # ---------- PASSWORD ----------
        tk.Label(
            card,
            text="Password",
            font=("Segoe UI", 10),
            bg="white",
            fg="#5f6368",
            anchor="w"
        ).pack(fill="x", padx=35)

        # --- Password Frame ---
        self.pass_frame = tk.Frame(card, bg="white", relief="solid", bd=1)
        self.pass_frame.pack(fill="x", padx=35, pady=(6, 28))

        self.password_entry = tk.Entry(
            self.pass_frame,
            font=("Segoe UI", 11),
            show="*",
            relief="flat",
            bd=0
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=5, ipady=6)

        # Toggle Button
        self.show_password = False
        
        self.toggle_btn = tk.Button(
            self.pass_frame,
            image=self.img_closed if self.use_icons else "",
            text="" if self.use_icons else "Show", # Fallback text
            bg="white",
            activebackground="white",
            bd=0,
            cursor="hand2",
            command=self.toggle_password_visibility
        )
        self.toggle_btn.pack(side="right", padx=5)

        # ---------- BUTTONS ----------
        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(fill="x", padx=35)

        register_btn = tk.Button(
            btn_frame,
            text="Create account",
            font=("Segoe UI", 10),
            bg="white",
            fg="#1a73e8",
            bd=0,
            cursor="hand2",
            command=self.register
        )
        register_btn.pack(side="left")

        login_btn = tk.Button(
            btn_frame,
            text="Login",
            font=("Segoe UI", 10, "bold"),
            bg="#1a73e8",
            fg="white",
            activebackground="#1558b0",
            activeforeground="white",
            bd=0,
            padx=22,
            pady=8,
            cursor="hand2",
            command=self.login
        )
        login_btn.pack(side="right")

    # ---------- TOGGLE LOGIC ----------
    def toggle_password_visibility(self):
        if self.show_password:
            # Hide Password
            self.password_entry.config(show="*")
            if self.use_icons:
                self.toggle_btn.config(image=self.img_closed)
            else:
                self.toggle_btn.config(text="Show")
            self.show_password = False
        else:
            # Show Password
            self.password_entry.config(show="")
            if self.use_icons:
                self.toggle_btn.config(image=self.img_open)
            else:
                self.toggle_btn.config(text="Hide")
            self.show_password = True

    # ---------- LOGIN ----------
    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if not email or not password:
            messagebox.showerror("Error", "Please enter both email and password")
            return

        user = validate_login(email, password)
        if user:
            messagebox.showinfo("Success", f"Welcome, {user[1]}!")
            self.root.destroy()
            inbox_root = tk.Tk()
            InboxPage(inbox_root, user_email=email)
            inbox_root.mainloop()
        else:
            messagebox.showerror("Error", "Invalid email or password")

    # ---------- REGISTER ----------
    def register(self):
        from pages.register_page import RegisterPage
        self.root.destroy()
        register_root = tk.Tk()
        RegisterPage(register_root)
        register_root.mainloop()

if __name__ == "__main__":
    from utils.database import setup_database
    setup_database()
    root = tk.Tk()
    LoginPage(root)
    root.mainloop()