import tkinter as tk
from tkinter import messagebox
from pages.login_page import LoginPage
from utils.database import create_user
from utils.helpers import is_valid_email
import os

class RegisterPage:
    def __init__(self, root):
        self.root = root
        self.root.title("EncryptedEmailSystem - Register")
        self.root.geometry("420x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#f1f3f4")

        # --- LOAD AND RESIZE ICONS ---
        try:
            self.img_open_raw = tk.PhotoImage(file="assets/open_eye.png")
            self.img_closed_raw = tk.PhotoImage(file="assets/closed_eye.png")
            
            # Login sayfasıyla aynı oran: 15
            self.img_open = self.img_open_raw.subsample(15, 15)
            self.img_closed = self.img_closed_raw.subsample(15, 15)
            
            self.use_icons = True
        except Exception as e:
            print(f"Icon Load Error: {e}")
            self.use_icons = False

        self.show_pass_1 = False
        self.show_pass_2 = False

        # ---------- CENTER CARD ----------
        card = tk.Frame(root, bg="white")
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=500)

        # ---------- HEADER ----------
        tk.Label(
            card,
            text="Create Account",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#202124"
        ).pack(pady=(30, 5))

        tk.Label(
            card,
            text="Register to get started",
            font=("Segoe UI", 11),
            bg="white",
            fg="#5f6368"
        ).pack(pady=(0, 25))

        # ---------- FULL NAME ----------
        self._label(card, "Full Name")
        self.name_entry = self._entry(card)

        # ---------- EMAIL ----------
        self._label(card, "Email")
        self.email_entry = self._entry(card)

        # ---------- PASSWORD ----------
        self._label(card, "Password")
        self.password_entry, self.lbl_pass_1 = self._password_entry_helper(card, 1)

        # ---------- CONFIRM PASSWORD ----------
        self._label(card, "Confirm Password")
        self.confirm_password_entry, self.lbl_pass_2 = self._password_entry_helper(card, 2)

        # ---------- BUTTONS ----------
        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(fill="x", padx=35, pady=(20, 0))

        back_btn = tk.Button(
            btn_frame,
            text="Back to Login",
            font=("Segoe UI", 10),
            bg="white",
            fg="#1a73e8",
            bd=0,
            cursor="hand2",
            command=self.back_to_login
        )
        back_btn.pack(side="left")

        create_btn = tk.Button(
            btn_frame,
            text="Create Account",
            font=("Segoe UI", 10, "bold"),
            bg="#1a73e8",
            fg="white",
            activebackground="#1558b0",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.create_account
        )
        create_btn.pack(side="right")

    # ---------- HELPERS ----------
    def _label(self, parent, text):
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10),
            bg="white",
            fg="#5f6368",
            anchor="w"
        ).pack(fill="x", padx=35)

    def _entry(self, parent):
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1
        )
        entry.pack(fill="x", padx=35, pady=(6, 16), ipady=6)
        return entry

    def _password_entry_helper(self, parent, field_id):
        frame = tk.Frame(parent, bg="white", relief="solid", bd=1)
        frame.pack(fill="x", padx=35, pady=(6, 16))

        entry = tk.Entry(
            frame,
            font=("Segoe UI", 11),
            show="*",
            relief="flat",
            bd=0
        )
        entry.pack(side="left", fill="x", expand=True, padx=5, ipady=6)

        # Button yerine Label kullanıyoruz (Gri kutu sorununu çözmek için)
        lbl = tk.Label(
            frame,
            image=self.img_closed if self.use_icons else "",
            text="Show" if not self.use_icons else "",
            bg="white",
            cursor="hand2"
        )
        lbl.pack(side="right", padx=10)
        
        # Tıklama özelliğini ekle
        lbl.bind("<Button-1>", lambda e: self.toggle_visibility(field_id, entry, lbl))
        
        return entry, lbl

    def toggle_visibility(self, field_id, entry_widget, lbl_widget):
        if field_id == 1:
            is_visible = self.show_pass_1
        else:
            is_visible = self.show_pass_2

        if is_visible:
            # Hide
            entry_widget.config(show="*")
            if self.use_icons:
                lbl_widget.config(image=self.img_closed)
            else:
                lbl_widget.config(text="Show")
            new_state = False
        else:
            # Show
            entry_widget.config(show="")
            if self.use_icons:
                lbl_widget.config(image=self.img_open)
            else:
                lbl_widget.config(text="Hide")
            new_state = True
        
        if field_id == 1:
            self.show_pass_1 = new_state
        else:
            self.show_pass_2 = new_state

    # ---------- ACTIONS ----------
    def create_account(self):
        full_name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()

        if not full_name or not email or not password or not confirm_password:
            messagebox.showerror("Error", "All fields are required")
            return

        if not is_valid_email(email):
            messagebox.showerror("Error", "Invalid email format")
            return

        if password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return

        success = create_user(full_name, email, password)
        if success:
            messagebox.showinfo("Success", "Account created successfully! Please login.")
            self.back_to_login()
        else:
            messagebox.showerror("Error", "Email already exists")

    def back_to_login(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginPage(login_root)
        login_root.mainloop()

if __name__ == "__main__":
    from utils.database import setup_database
    setup_database()
    root = tk.Tk()
    RegisterPage(root)
    root.mainloop()