import tkinter as tk
from tkinter import ttk, messagebox
import time
from pages.compose_page import ComposePage
from utils.database import create_connection, get_emails_by_folder, toggle_star_status, delete_emails_by_id

class InboxPage:
    def __init__(self, root, user_email):
        self.root = root
        self.user_email = user_email # This is the Current Logged In User
        
        self.current_folder = "Inbox"
        self.is_sidebar_expanded = True
        self.selected_email_ids = []
        self.nav_buttons = {}
        
        self.status_var = tk.StringVar(value="Active")
        self.last_activity_time = time.time()
        self.is_offline_mode = False
        
        self.bg_color = "#f6f8fc"
        self.white_color = "#ffffff"
        self.selected_blue = "#d3e3fd"
        self.compose_color = "#c2e7ff" 
        
        self.root.title(f"EncryptedEmailSystem - {self.current_folder}")
        self.root.geometry("1100x700")
        self.root.configure(bg=self.bg_color)

        self.root.bind_all('<Motion>', self.reset_idle_timer)
        self.root.bind_all('<Key>', self.reset_idle_timer)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=self.white_color, fieldbackground=self.white_color,
                        foreground="#202124", rowheight=45, font=("Segoe UI", 10), borderwidth=0)
        style.configure("Treeview.Heading", background=self.white_color, foreground="#5f6368",
                        font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Treeview", background=[('selected', self.selected_blue)], foreground=[('selected', 'black')])

        # --- TOP BAR ---
        top_bar = tk.Frame(root, bg=self.bg_color, height=64)
        top_bar.pack(fill=tk.X, padx=10, pady=5)
        top_bar.pack_propagate(False)

        logo_frame = tk.Frame(top_bar, bg=self.bg_color)
        logo_frame.pack(side=tk.LEFT, padx=(5, 10))
        
        self.menu_btn = tk.Label(logo_frame, text="☰", font=("Segoe UI", 14), bg=self.bg_color, fg="#5f6368", cursor="hand2")
        self.menu_btn.pack(side=tk.LEFT, padx=(0, 15))
        self.menu_btn.bind("<Button-1>", self.toggle_sidebar)

        try:
            self.logo_img_raw = tk.PhotoImage(file="assets/gmail.jpg")
            self.logo_img = self.logo_img_raw.subsample(3, 3) 
            tk.Label(logo_frame, image=self.logo_img, bg=self.bg_color).pack(side=tk.LEFT)
        except:
            tk.Label(logo_frame, text="Gmail", font=("Product Sans", 18, "bold"), bg=self.bg_color, fg="#5f6368").pack(side=tk.LEFT)

        search_frame = tk.Frame(top_bar, bg="#eaf1fb", height=46, width=400)
        search_frame.pack(side=tk.LEFT, padx=30, fill=tk.Y)
        search_frame.pack_propagate(False)
        
        search_inner = tk.Frame(search_frame, bg="#eaf1fb")
        search_inner.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.95, relheight=0.7)
        tk.Label(search_inner, text="🔍", bg="#eaf1fb", fg="#5f6368", font=("Segoe UI", 12)).pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.on_search_change)
        self.search_entry = tk.Entry(search_inner, textvariable=self.search_var, bg="#eaf1fb", font=("Segoe UI", 11), bd=0)
        self.search_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.delete_btn = tk.Button(top_bar, text="🗑️ Delete Selected", bg="#ce3b3b", fg="white", font=("Segoe UI", 9, "bold"),
                                    bd=0, padx=15, command=self.delete_selected, cursor="hand2")

        right_frame = tk.Frame(top_bar, bg=self.bg_color)
        right_frame.pack(side=tk.RIGHT, padx=10)

        # Status
        self.status_frame = tk.Frame(right_frame, bg=self.bg_color, cursor="hand2")
        self.status_frame.pack(side=tk.LEFT, padx=15)
        self.status_frame.bind("<Button-1>", self.open_status_popup)
        self.status_dot = tk.Label(self.status_frame, text="🟢", fg="#1e8e3e", bg=self.bg_color, font=("Segoe UI", 10))
        self.status_dot.pack(side=tk.LEFT)
        self.status_dot.bind("<Button-1>", self.open_status_popup)
        self.status_lbl = tk.Label(self.status_frame, text="Active", fg="#5f6368", bg=self.bg_color, font=("Segoe UI", 10))
        self.status_lbl.pack(side=tk.LEFT, padx=5)
        self.status_lbl.bind("<Button-1>", self.open_status_popup)

        # Profile
        self.profile_canvas = tk.Canvas(right_frame, width=40, height=40, bg=self.bg_color, highlightthickness=0, cursor="hand2")
        self.profile_canvas.pack(side=tk.LEFT)
        self.profile_canvas.create_oval(2, 2, 38, 38, fill="#005c4b", outline="")
        self.profile_canvas.create_text(20, 20, text=user_email[0].upper(), fill="white", font=("Segoe UI", 12, "bold"))
        self.profile_canvas.bind("<Button-1>", self.show_profile_menu)

        # Body
        main_body = tk.Frame(root, bg=self.bg_color)
        main_body.pack(fill=tk.BOTH, expand=True)

        self.sidebar_frame = tk.Frame(main_body, bg=self.bg_color, width=200)
        self.sidebar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(5, 5), pady=10)
        self.sidebar_frame.pack_propagate(False)

        self.compose_btn = tk.Button(
            self.sidebar_frame, text="✎ Compose", font=("Segoe UI", 11, "bold"),
            bg=self.compose_color, fg="#001d35", bd=0, cursor="hand2",
            padx=20, pady=12, anchor="w", command=self.open_compose
        )
        self.compose_btn.pack(anchor="w", pady=(0, 15), padx=5, fill=tk.X)

        self.create_nav_btn("Inbox", "📥", is_active=True)
        self.create_nav_btn("Starred", "★")
        self.create_nav_btn("Snoozed", "⏰")
        self.create_nav_btn("Sent", "✈️")
        self.create_nav_btn("Drafts", "📄")

        content_frame = tk.Frame(main_body, bg=self.white_color)
        content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=10)
        content_frame.config(highlightbackground="#e0e0e0", highlightthickness=1)

        columns = ("ID", "Check", "Star", "Sender", "Subject", "Date")
        self.tree = ttk.Treeview(content_frame, columns=columns, show="headings", selectmode="none")
        self.tree.heading("ID", text="")
        self.tree.heading("Check", text="☐")
        self.tree.heading("Star", text="★")
        self.tree.heading("Sender", text="Sender", anchor="w")
        self.tree.heading("Subject", text="Subject", anchor="w")
        self.tree.heading("Date", text="Date", anchor="e")
        self.tree.column("ID", width=0, stretch=False)
        self.tree.column("Check", width=40, anchor="center", stretch=False)
        self.tree.column("Star", width=40, anchor="center", stretch=False)
        self.tree.column("Sender", width=200, anchor="w", stretch=False)
        self.tree.column("Subject", width=400, anchor="w", stretch=True)
        self.tree.column("Date", width=120, anchor="e", stretch=False)

        scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<Double-1>", self.open_email_detail)

        self.load_emails()
        self.check_idle_loop()

    # --- HELPERS ---
    def create_nav_btn(self, text, icon, is_active=False):
        btn = tk.Label(self.sidebar_frame, text=f" {icon}  {text}", font=("Segoe UI", 10, "bold" if is_active else "normal"), bg=self.selected_blue if is_active else self.bg_color, fg="black", anchor="w", pady=8, padx=10, cursor="hand2")
        btn.pack(fill=tk.X, padx=0)
        self.nav_buttons[text] = {"widget": btn, "icon": icon, "label": text}
        btn.bind("<Button-1>", lambda e: self.change_folder(text))

    def toggle_sidebar(self, event=None):
        if self.is_sidebar_expanded:
            self.sidebar_frame.config(width=60); self.compose_btn.config(text="✎", padx=10)
            for key, val in self.nav_buttons.items(): val["widget"].config(text=f" {val['icon']}")
            self.is_sidebar_expanded = False
        else:
            self.sidebar_frame.config(width=200); self.compose_btn.config(text="✎ Compose", padx=20)
            for key, val in self.nav_buttons.items(): val["widget"].config(text=f" {val['icon']}  {val['label']}")
            self.is_sidebar_expanded = True

    def open_status_popup(self, event):
        popup = tk.Toplevel(self.root); popup.overrideredirect(True); popup.configure(bg="white", highlightbackground="#dadce0", highlightthickness=1)
        x = self.status_frame.winfo_rootx(); y = self.status_frame.winfo_rooty() + self.status_frame.winfo_height() + 5
        popup.geometry(f"200x120+{x}+{y}"); popup.bind("<FocusOut>", lambda e: popup.destroy()); popup.focus_force()
        def add_status_row(text, color_code, status_key):
            row = tk.Frame(popup, bg="white", pady=8, padx=10, cursor="hand2"); row.pack(fill=tk.X)
            dot = tk.Label(row, text="●", fg=color_code, bg="white", font=("Arial", 12)); dot.pack(side=tk.LEFT, padx=(0, 10))
            lbl = tk.Label(row, text=text, bg="white", fg="#202124", font=("Segoe UI", 10)); lbl.pack(side=tk.LEFT)
            row.bind("<Button-1>", lambda e: [self.set_status(status_key), popup.destroy()]); dot.bind("<Button-1>", lambda e: [self.set_status(status_key), popup.destroy()]); lbl.bind("<Button-1>", lambda e: [self.set_status(status_key), popup.destroy()])
            row.bind("<Enter>", lambda e: row.config(bg="#f1f3f4")); row.bind("<Leave>", lambda e: row.config(bg="white"))
        add_status_row("Active", "#1e8e3e", "Active"); add_status_row("Do not disturb", "#f4b400", "DND"); add_status_row("Offline", "#d93025", "Offline")

    def set_status(self, status):
        if status == "Active": self.status_dot.config(text="🟢", fg="#1e8e3e"); self.status_lbl.config(text="Active"); self.is_offline_mode = False
        elif status == "DND": self.status_dot.config(text="🟡", fg="#f4b400"); self.status_lbl.config(text="Do not disturb"); self.is_offline_mode = False
        elif status == "Offline": self.status_dot.config(text="🔴", fg="#d93025"); self.status_lbl.config(text="Offline"); self.is_offline_mode = True
        self.last_activity_time = time.time()

    def reset_idle_timer(self, event):
        self.last_activity_time = time.time()
        if self.is_offline_mode and self.status_lbl.cget("text") == "Offline": self.set_status("Active")

    def check_idle_loop(self):
        elapsed = time.time() - self.last_activity_time
        if elapsed > 60: 
            if not self.is_offline_mode: self.set_status("Offline")
        self.root.after(1000, self.check_idle_loop)

    def change_folder(self, folder_name):
        self.current_folder = folder_name; self.root.title(f"EncryptedEmailSystem - {folder_name}")
        for key, val in self.nav_buttons.items():
            widget = val["widget"]; widget.config(bg=self.selected_blue if key == folder_name else self.bg_color, font=("Segoe UI", 10, "bold" if key == folder_name else "normal"))
        self.tree.heading("Sender", text="To (Receiver)" if folder_name in ["Sent", "Drafts"] else "Sender")
        self.load_emails()

    def load_emails(self, search_query=""):
        self.selected_email_ids = []; self.update_delete_button()
        emails = get_emails_by_folder(self.user_email, self.current_folder, search_query)
        for item in self.tree.get_children(): self.tree.delete(item)
        for email in emails:
            email_id, sender_addr, subject, date_raw, is_encrypted, is_starred, receiver_addr = email
            display_person = receiver_addr if self.current_folder in ["Sent", "Drafts"] else sender_addr
            date_display = date_raw.split(' ')[0]
            lock_icon = "🔒 " if is_encrypted else ""; star_icon = "★" if is_starred else "☆"; check_icon = "☐"
            self.tree.insert("", "end", values=(email_id, check_icon, star_icon, display_person, lock_icon + str(subject), date_display))

    def on_search_change(self, *args): self.load_emails(search_query=self.search_var.get().strip())

    def on_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell": return
        column = self.tree.identify_column(event.x); row_id = self.tree.identify_row(event.y)
        if not row_id: return
        values = self.tree.item(row_id, "values"); email_id = values[0]
        if column == "#2":
            new_check = "☑" if values[1] == "☐" else "☐"
            self.selected_email_ids.append(email_id) if new_check == "☑" else self.selected_email_ids.remove(email_id) if email_id in self.selected_email_ids else None
            new_vals = list(values); new_vals[1] = new_check; self.tree.item(row_id, values=new_vals); self.update_delete_button()
        elif column == "#3":
            toggle_star_status(email_id); new_star = "★" if values[2] == "☆" else "☆"
            new_vals = list(values); new_vals[2] = new_star; self.tree.item(row_id, values=new_vals)

    def update_delete_button(self):
        self.delete_btn.pack(side=tk.LEFT, padx=10) if len(self.selected_email_ids) > 0 else self.delete_btn.pack_forget()

    def delete_selected(self):
        if not self.selected_email_ids: return
        if messagebox.askyesno("Delete", f"Delete {len(self.selected_email_ids)} items?"):
            delete_emails_by_id(self.selected_email_ids); self.load_emails()

    def open_email_detail(self, event):
        column = self.tree.identify_column(event.x)
        if column in ["#2", "#3"]: return 
        selected = self.tree.selection()
        if not selected: 
            item = self.tree.focus()
            if not item: return
        else:
            item = selected[0]
        vals = self.tree.item(item, "values")
        email_id = vals[0]
        
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT sender_email, subject, body, timestamp, encrypted, encryption_key_hash, is_draft, receiver_email FROM emails WHERE id=?", (email_id,))
        email_data = cursor.fetchone()
        conn.close()

        if email_data:
            is_draft = email_data[6]
            if is_draft == 1:
                # EĞER TASLAKSA: ComposePage aç
                draft_data = (email_id, email_data[7], email_data[1], email_data[2])
                compose_root = tk.Toplevel(self.root)
                ComposePage(compose_root, self.user_email, draft_data=draft_data)
            else:
                # EĞER NORMAL MAİL İSE: EmailViewPage aç
                detail_root = tk.Toplevel(self.root)
                from pages.email_view_page import EmailViewPage
                # PASSING CURRENT USER EMAIL HERE
                EmailViewPage(detail_root, email_data, self.user_email)

    def open_compose(self):
        compose_root = tk.Toplevel(self.root)
        ComposePage(compose_root, self.user_email)

    def show_profile_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0, font=("Segoe UI", 10))
        menu.add_command(label=f"Account: {self.user_email}", state="disabled")
        menu.add_separator()
        menu.add_command(label="Manage your Google Account")
        menu.add_command(label="Add another account")
        menu.add_separator()
        menu.add_command(label="Sign out", command=self.logout)
        menu.post(event.x_root, event.y_root)

    def logout(self):
        self.root.destroy()
        from pages.login_page import LoginPage
        root = tk.Tk()
        LoginPage(root)
        root.mainloop()