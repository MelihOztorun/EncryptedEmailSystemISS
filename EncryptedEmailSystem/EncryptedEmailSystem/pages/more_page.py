import tkinter as tk


class MorePage:
    def __init__(self, root, user_email):
        self.root = tk.Toplevel(root)
        self.root.title("EncryptedEmailSystem - More")
        self.root.geometry("420x480")
        self.root.configure(bg="#f1f3f4")
        self.user_email = user_email

        # ================= CENTER CARD =================
        card = tk.Frame(self.root, bg="white")
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=420)

        # ================= HEADER =================
        tk.Label(
            card,
            text="More Options",
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#202124"
        ).pack(pady=(30, 5))

        tk.Label(
            card,
            text="Additional mailbox actions",
            font=("Segoe UI", 11),
            bg="white",
            fg="#5f6368"
        ).pack(pady=(0, 25))

        # ================= OPTIONS =================
        options = [
            "Import All Emails",
            "Spam",
            "Bin",
            "Manage Subscriptions",
            "Manage Labels",
            "Create New Label"
        ]

        for option in options:
            tk.Button(
                card,
                text=option,
                font=("Segoe UI", 10),
                bg="white",
                fg="#202124",
                bd=0,
                anchor="w",
                padx=25,
                pady=10,
                cursor="hand2"
            ).pack(fill=tk.X, padx=30, pady=4)

        # Divider
        tk.Frame(card, bg="#e0e0e0", height=1).pack(fill=tk.X, padx=30, pady=20)

        # Close button
        tk.Button(
            card,
            text="Close",
            font=("Segoe UI", 10, "bold"),
            bg="#1a73e8",
            fg="white",
            bd=0,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.root.destroy
        ).pack(pady=(0, 20))
