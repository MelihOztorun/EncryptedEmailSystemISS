import tkinter as tk
from tkinter import ttk
from utils.helpers import truncate_text

class DraftPage:
    def __init__(self, root, user_email):
        self.root = tk.Toplevel(root)
        self.root.title("Draft Emails")
        self.root.geometry("800x500")
        self.user_email = user_email

        tk.Label(self.root, text="Draft Emails", font=("Arial", 14, "bold")).pack(pady=10)

        self.tree = ttk.Treeview(self.root, columns=("receiver", "subject", "snippet"), show="headings")
        self.tree.heading("receiver", text="Receiver")
        self.tree.heading("subject", text="Subject")
        self.tree.heading("snippet", text="Snippet")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
