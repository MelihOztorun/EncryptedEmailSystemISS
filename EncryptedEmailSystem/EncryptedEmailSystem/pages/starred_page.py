import tkinter as tk
from tkinter import ttk
from utils.helpers import truncate_text


class StarredPage:
    def __init__(self, root, user_email):
        self.root = tk.Toplevel(root)
        self.user_email = user_email

        self.root.title("EncryptedEmailSystem - Starred")
        self.root.geometry("900x550")
        self.root.configure(bg="#f1f3f4")

        # ================= TOP BAR =================
        top_bar = tk.Frame(self.root, bg="white", height=60)
        top_bar.pack(fill=tk.X)
        top_bar.pack_propagate(False)

        tk.Label(
            top_bar,
            text="Starred",
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#202124"
        ).pack(side=tk.LEFT, padx=20)

        tk.Label(
            top_bar,
            text="Emails marked as important",
            font=("Segoe UI", 10),
            bg="white",
            fg="#5f6368"
        ).pack(side=tk.LEFT, padx=10)

        # ================= CONTENT CARD =================
        content = tk.Frame(self.root, bg="white")
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # ================= TREEVIEW =================
        columns = ("sender", "subject", "snippet")
        self.tree = ttk.Treeview(content, columns=columns, show="headings")

        self.tree.heading("sender", text="Sender")
        self.tree.heading("subject", text="Subject")
        self.tree.heading("snippet", text="Snippet")

        self.tree.column("sender", width=220)
        self.tree.column("subject", width=300)
        self.tree.column("snippet", width=360)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # ================= TREEVIEW STYLE =================
        style = ttk.Style()
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=28
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold")
        )

        # ================= SAMPLE DATA (PLACEHOLDER) =================
        emails = [
            {
                "sender": "alice@example.com",
                "subject": "Important",
                "body": "Starred email content example."
            }
        ]

        for email in emails:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    email["sender"],
                    email["subject"],
                    truncate_text(email["body"], 50)
                )
            )
