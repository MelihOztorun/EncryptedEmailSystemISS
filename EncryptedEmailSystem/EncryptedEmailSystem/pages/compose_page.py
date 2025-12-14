import tkinter as tk
from tkinter import messagebox
from utils.database import save_email, get_user_contacts, delete_emails_by_id
from utils.crypto_utils import password_to_key, encrypt_message, hash_key
import binascii

class ComposePage:
    def __init__(self, root, sender_email, draft_data=None, reply_data=None):
        """
        draft_data: (id, receiver, subject, body) -> Edits an existing draft
        reply_data: (original_sender, original_subject) -> Creates a reply
        """
        self.root = root
        self.sender_email = sender_email
        self.draft_data = draft_data 
        self.reply_data = reply_data
        
        # Determine Title
        if draft_data: title = "Edit Draft"
        elif reply_data: title = "Reply to Message"
        else: title = "New Message"
        
        self.root.title(title)
        self.root.geometry("600x550")
        self.root.configure(bg="white")
        
        # Security: Get contacts
        self.all_users = get_user_contacts(sender_email)
        self.custom_password = None 

        # --- ICONS ---
        try:
            self.img_open_raw = tk.PhotoImage(file="assets/open_eye.png")
            self.img_closed_raw = tk.PhotoImage(file="assets/closed_eye.png")
            self.img_open = self.img_open_raw.subsample(15, 15)
            self.img_closed = self.img_closed_raw.subsample(15, 15)
            self.use_icons = True
        except:
            self.use_icons = False

        # --- HEADER ---
        header = tk.Frame(root, bg="#f2f2f2", height=50)
        header.pack(fill=tk.X, side=tk.TOP)
        tk.Label(header, text=title, bg="#f2f2f2", font=("Segoe UI", 11, "bold")).pack(pady=10, padx=15, anchor="w")

        # --- BOTTOM BAR ---
        bottom_bar = tk.Frame(root, bg="white", height=60)
        bottom_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)

        self.encrypt_btn = tk.Button(bottom_bar, text="🔒 Set Encryption", bg="#f2f2f2", fg="black", 
                                     font=("Segoe UI", 10), padx=10, bd=0, cursor="hand2",
                                     command=self.open_encryption_dialog)
        self.encrypt_btn.pack(side=tk.LEFT)
        
        self.lbl_encrypt_status = tk.Label(bottom_bar, text="", bg="white", fg="#1e8e3e", font=("Segoe UI", 9))
        self.lbl_encrypt_status.pack(side=tk.LEFT, padx=10)

        # Send Button
        send_btn = tk.Button(bottom_bar, text="Send", bg="#0b57d0", fg="white", font=("Segoe UI", 10, "bold"),
                             padx=20, pady=5, bd=0, cursor="hand2", command=self.send_email)
        send_btn.pack(side=tk.RIGHT)
        
        # Draft Button
        draft_btn = tk.Button(bottom_bar, text="Save Draft", bg="white", fg="#5f6368", font=("Segoe UI", 10),
                             padx=10, bd=0, cursor="hand2", command=self.save_draft)
        draft_btn.pack(side=tk.RIGHT, padx=10)

        # --- INPUTS ---
        input_frame = tk.Frame(root, bg="white")
        input_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # To
        tk.Label(input_frame, text="To", bg="white", fg="#5f6368").pack(anchor="w")
        self.to_entry = tk.Entry(input_frame, font=("Segoe UI", 11), relief="solid", bd=1)
        self.to_entry.pack(fill=tk.X, pady=(0, 0)) 
        
        # Autocomplete
        self.suggestion_box = tk.Listbox(input_frame, font=("Segoe UI", 10), height=4, bg="#f1f3f4", bd=0, highlightthickness=0)
        self.to_entry.bind("<KeyRelease>", self.check_autocomplete)
        self.suggestion_box.bind("<<ListboxSelect>>", self.fill_autocomplete)

        # Subject
        tk.Label(input_frame, text="Subject", bg="white", fg="#5f6368").pack(anchor="w", pady=(10,0))
        self.subject_entry = tk.Entry(input_frame, font=("Segoe UI", 11), relief="solid", bd=1)
        self.subject_entry.pack(fill=tk.X, pady=(0, 10))

        # Body
        self.body_text = tk.Text(input_frame, font=("Segoe UI", 11), relief="solid", bd=1)
        self.body_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # --- PRE-FILL DATA (Logic for Drafts or Replies) ---
        if self.draft_data:
            d_receiver = self.draft_data[1]
            d_subject = self.draft_data[2]
            d_body = self.draft_data[3]
            
            self.to_entry.insert(0, d_receiver)
            self.subject_entry.insert(0, d_subject)
            self.body_text.insert("1.0", d_body)
            
        elif self.reply_data:
            # reply_data: (original_sender, original_subject)
            orig_sender = self.reply_data[0]
            orig_subj = self.reply_data[1]
            
            self.to_entry.insert(0, orig_sender)
            
            # Handle "Re:" prefix
            if not orig_subj.startswith("Re:"):
                new_subj = f"Re: {orig_subj}"
            else:
                new_subj = orig_subj
            self.subject_entry.insert(0, new_subj)
            
            # Set focus to body
            self.body_text.focus_set()

    # ================= AUTOCOMPLETE =================
    def check_autocomplete(self, event):
        typed = self.to_entry.get().strip().lower()
        if not typed:
            self.suggestion_box.place_forget(); return
        matches = [email for email in self.all_users if typed in email.lower()]
        if matches:
            self.suggestion_box.delete(0, tk.END)
            for m in matches: self.suggestion_box.insert(tk.END, m)
            x = self.to_entry.winfo_x(); y = self.to_entry.winfo_y() + self.to_entry.winfo_height(); w = self.to_entry.winfo_width()
            self.suggestion_box.place(x=x, y=y, width=w); self.suggestion_box.lift()
        else: self.suggestion_box.place_forget()

    def fill_autocomplete(self, event):
        try:
            selection = self.suggestion_box.get(self.suggestion_box.curselection())
            self.to_entry.delete(0, tk.END); self.to_entry.insert(0, selection)
            self.suggestion_box.place_forget(); self.subject_entry.focus_set()
        except: pass

    # ================= ENCRYPTION =================
    def open_encryption_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Encryption Password")
        dialog.geometry("400x220")
        dialog.configure(bg="white"); dialog.grab_set()
        tk.Label(dialog, text="Enter a secret password for this message:", bg="white", font=("Segoe UI", 10)).pack(pady=(20, 5))
        frame = tk.Frame(dialog, bg="white", relief="solid", bd=1); frame.pack(padx=30, fill=tk.X, pady=5)
        self.dlg_pass_entry = tk.Entry(frame, font=("Consolas", 11), show="*", relief="flat", bd=0)
        self.dlg_pass_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=5)
        self.show_pass = False
        self.dlg_toggle_btn = tk.Button(frame, image=self.img_closed if self.use_icons else "", bg="white", bd=0, cursor="hand2", command=self.toggle_dialog_pass)
        self.dlg_toggle_btn.pack(side=tk.RIGHT, padx=5)
        tk.Label(dialog, text="The receiver must know this password to read it.", bg="white", fg="#d93025", font=("Segoe UI", 9)).pack(pady=5)
        btn_frame = tk.Frame(dialog, bg="white"); btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Set Password", bg="#0b57d0", fg="white", command=lambda: self.confirm_encryption(dialog)).pack(side=tk.LEFT, padx=10)

    def toggle_dialog_pass(self):
        if self.show_pass: self.dlg_pass_entry.config(show="*"); self.dlg_toggle_btn.config(image=self.img_closed) if self.use_icons else None; self.show_pass = False
        else: self.dlg_pass_entry.config(show=""); self.dlg_toggle_btn.config(image=self.img_open) if self.use_icons else None; self.show_pass = True

    def confirm_encryption(self, dialog):
        pwd = self.dlg_pass_entry.get().strip()
        if not pwd: messagebox.showwarning("Warning", "Password cannot be empty."); return
        self.custom_password = pwd
        self.encrypt_btn.config(bg="#d3e3fd", fg="#0b57d0", text="🔒 Encrypted"); self.lbl_encrypt_status.config(text="Password Set ✓"); dialog.destroy()

    # ================= SEND =================
    def send_email(self):
        receiver = self.to_entry.get().strip()
        subject = self.subject_entry.get().strip()
        body = self.body_text.get("1.0", tk.END).strip()

        if not receiver: messagebox.showerror("Error", "Recipient needed"); return

        is_encrypted = 0; key_hash = None; final_body = body
        if self.custom_password:
            is_encrypted = 1; key_bytes = password_to_key(self.custom_password); key_hash = hash_key(key_bytes)
            encrypted_data = encrypt_message(body, key_bytes)
            if not encrypted_data: messagebox.showerror("Error", "Encryption failed"); return
            final_body = encrypted_data

        if save_email(self.sender_email, receiver, subject, final_body, is_encrypted, key_hash, is_draft=0):
            messagebox.showinfo("Sent", "Email sent successfully!")
            if self.draft_data: delete_emails_by_id([self.draft_data[0]]) # Delete old draft if sent
            self.root.destroy()
        else: messagebox.showerror("Error", "Failed to send")

    def save_draft(self):
        receiver = self.to_entry.get().strip()
        subject = self.subject_entry.get().strip()
        body = self.body_text.get("1.0", tk.END).strip()
        if save_email(self.sender_email, receiver, subject, body, encrypted=0, is_draft=1):
            if self.draft_data: delete_emails_by_id([self.draft_data[0]])
            messagebox.showinfo("Draft", "Saved to drafts."); self.root.destroy()