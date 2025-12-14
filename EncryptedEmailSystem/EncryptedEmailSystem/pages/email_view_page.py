import tkinter as tk
from tkinter import messagebox
from pages.compose_page import ComposePage
from utils.crypto_utils import decrypt_message, hash_key, password_to_key
import binascii

class EmailViewPage:
    def __init__(self, root, email_data, current_user_email):
        """
        current_user_email: The email of the person currently logged in (needed for replying)
        """
        self.root = root
        self.current_user_email = current_user_email
        
        self.root.title("View Email")
        self.root.geometry("700x550")
        self.root.configure(bg="white")
        
        # Assets
        try:
            self.img_open_raw = tk.PhotoImage(file="assets/open_eye.png")
            self.img_closed_raw = tk.PhotoImage(file="assets/closed_eye.png")
            self.img_open = self.img_open_raw.subsample(15, 15)
            self.img_closed = self.img_closed_raw.subsample(15, 15)
            self.use_icons = True
        except:
            self.use_icons = False

        # email_data: (sender, subject, body, timestamp, encrypted, key_hash)
        self.sender = email_data[0]
        self.subject = email_data[1]
        self.raw_body = email_data[2]
        self.timestamp = email_data[3]
        self.is_encrypted = email_data[4]
        self.key_hash = email_data[5]

        # --- HEADER ---
        header = tk.Frame(root, bg="white", pady=15, padx=20)
        header.pack(fill=tk.X)
        
        # Subject
        icon = "🔒 " if self.is_encrypted else ""
        tk.Label(header, text=f"{icon}{self.subject}", font=("Google Sans", 16), bg="white", fg="#202124", anchor="w").pack(fill=tk.X)
        
        # Meta Info
        meta_frame = tk.Frame(header, bg="white")
        meta_frame.pack(fill=tk.X, pady=(10, 0))
        tk.Label(meta_frame, text=f"From: {self.sender}", font=("Segoe UI", 10, "bold"), bg="white", fg="#202124").pack(side=tk.LEFT)
        tk.Label(meta_frame, text=f"  •  {self.timestamp}", font=("Segoe UI", 9), bg="white", fg="#5f6368").pack(side=tk.LEFT)

        # --- REPLY BUTTON (NEW) ---
        # Only show reply if we are not the sender (optional, but makes sense)
        if self.sender != self.current_user_email:
            reply_btn = tk.Button(header, text="↩ Reply", font=("Segoe UI", 10), bg="white", fg="#5f6368", 
                                  bd=1, relief="solid", cursor="hand2", padx=10,
                                  command=self.open_reply_compose)
            reply_btn.pack(side=tk.RIGHT)

        tk.Frame(root, bg="#e0e0e0", height=1).pack(fill=tk.X, padx=20, pady=(10,0))

        # --- BODY ---
        self.body_frame = tk.Frame(root, bg="white", padx=20, pady=20)
        self.body_frame.pack(fill=tk.BOTH, expand=True)

        if self.is_encrypted:
            self.show_encrypted_placeholder()
        else:
            self.show_body_text(self.raw_body)

    def open_reply_compose(self):
        """Opens Compose Page with Pre-filled Reply Data"""
        compose_root = tk.Toplevel(self.root)
        # We pass reply_data=(Original Sender, Original Subject)
        ComposePage(compose_root, self.current_user_email, reply_data=(self.sender, self.subject))

    def show_encrypted_placeholder(self):
        msg_lbl = tk.Label(self.body_frame, text="🔒 This message is encrypted.", font=("Segoe UI", 12), fg="#d93025", bg="white")
        msg_lbl.pack(pady=20)
        
        decrypt_btn = tk.Button(self.body_frame, text="Decrypt Message", bg="#1a73e8", fg="white", 
                                font=("Segoe UI", 10, "bold"), padx=15, pady=8, bd=0, cursor="hand2",
                                command=self.open_decrypt_dialog)
        decrypt_btn.pack()

    def show_body_text(self, text):
        for widget in self.body_frame.winfo_children(): widget.destroy()
        txt = tk.Text(self.body_frame, font=("Segoe UI", 11), bg="white", bd=0, wrap="word")
        txt.insert("1.0", text); txt.config(state="disabled")
        txt.pack(fill=tk.BOTH, expand=True)

    def open_decrypt_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Decryption"); dialog.geometry("400x200"); dialog.configure(bg="white"); dialog.grab_set()
        
        tk.Label(dialog, text="Enter the Password for this message:", bg="white", font=("Segoe UI", 10)).pack(pady=(20, 5))
        input_frame = tk.Frame(dialog, bg="white", relief="solid", bd=1); input_frame.pack(padx=20, pady=5, fill=tk.X)
        
        self.pass_entry = tk.Entry(input_frame, font=("Consolas", 10), show="*", relief="flat", bd=0)
        self.pass_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=5)
        
        self.show_pass = False
        self.toggle_btn = tk.Button(input_frame, image=self.img_closed if self.use_icons else "", bg="white", bd=0, cursor="hand2", command=self.toggle_visibility)
        self.toggle_btn.pack(side=tk.RIGHT, padx=5)
        
        btn_frame = tk.Frame(dialog, bg="white"); btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Decrypt", bg="#1a73e8", fg="white", command=lambda: self.perform_decryption(dialog)).pack(side=tk.LEFT, padx=10)

    def toggle_visibility(self):
        if self.show_pass: self.pass_entry.config(show="*"); self.toggle_btn.config(image=self.img_closed) if self.use_icons else None; self.show_pass = False
        else: self.pass_entry.config(show=""); self.toggle_btn.config(image=self.img_open) if self.use_icons else None; self.show_pass = True

    def perform_decryption(self, dialog):
        password = self.pass_entry.get().strip()
        if not password: return
        try:
            key_bytes = password_to_key(password)
            if hash_key(key_bytes) != self.key_hash: messagebox.showerror("Error", "Incorrect Password!"); return
            decrypted_text = decrypt_message(self.raw_body, key_bytes)
            if decrypted_text: self.show_body_text(decrypted_text); dialog.destroy()
            else: messagebox.showerror("Error", "Decryption failed (Corrupted data).")
        except Exception as e: messagebox.showerror("Error", f"Error: {e}")