import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import re
from database import Database

# ─────────────────────────────────────────────
#  Color palette & fonts
# ─────────────────────────────────────────────
BG        = "#1E1E2E"
PANEL     = "#2A2A3E"
ACCENT    = "#7C3AED"
ACCENT2   = "#A855F7"
SUCCESS   = "#10B981"
DANGER    = "#EF4444"
WARNING   = "#F59E0B"
FG        = "#E2E8F0"
FG_MUTED  = "#94A3B8"
ENTRY_BG  = "#374151"
HEADER_BG = "#312E81"

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_SUB    = ("Segoe UI", 11)
FONT_LABEL  = ("Segoe UI", 10, "bold")
FONT_ENTRY  = ("Segoe UI", 10)
FONT_BTN    = ("Segoe UI", 10, "bold")
FONT_TABLE  = ("Segoe UI", 9)
FONT_HEAD   = ("Segoe UI", 9, "bold")


class UserManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🗂  Advanced User Management System")
        self.geometry("1150x720")
        self.minsize(900, 600)
        self.configure(bg=BG)

        # Database
        self.db = Database()

        # State
        self.selected_id  = None
        self.editing      = False

        self._build_ui()
        self._load_users()

    # ──────────────────────────────────────────
    #  UI construction
    # ──────────────────────────────────────────
    def _build_ui(self):
        # ── Header ──────────────────────────────
        header = tk.Frame(self, bg=HEADER_BG, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="👤  User Management System",
                 font=FONT_TITLE, bg=HEADER_BG, fg="white").pack(side="left", padx=24, pady=12)
        self.status_lbl = tk.Label(header, text="", font=FONT_SUB,
                                   bg=HEADER_BG, fg=FG_MUTED)
        self.status_lbl.pack(side="right", padx=24)

        # ── Body ────────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # Left panel – form
        self._build_form(body)

        # Right panel – table + search
        self._build_table(body)

    # ── Left panel ──────────────────────────────
    def _build_form(self, parent):
        left = tk.Frame(parent, bg=PANEL, bd=0, relief="flat")
        left.pack(side="left", fill="y", padx=(0, 12), ipadx=10, ipady=10)

        tk.Label(left, text="User Details", font=("Segoe UI", 13, "bold"),
                 bg=PANEL, fg=ACCENT2).pack(pady=(16, 8), padx=16, anchor="w")

        self.vars = {}
        fields = [
            ("first_name",   "First Name",    "e.g. Ahmed"),
            ("last_name",    "Last Name",     "e.g. Benali"),
            ("birth_date",   "Birth Date",    "DD/MM/YYYY"),
            ("birth_place",  "Birth Place",   "e.g. Sétif"),
            ("phone",        "Phone Number",  "e.g. 0661234567"),
        ]
        for key, label, placeholder in fields:
            self._add_field(left, key, label, placeholder)

        # Separator
        tk.Frame(left, bg=ACCENT, height=2).pack(fill="x", padx=16, pady=12)

        # Buttons
        btn_frame = tk.Frame(left, bg=PANEL)
        btn_frame.pack(fill="x", padx=16, pady=4)

        self.btn_add = self._btn(btn_frame, "➕  Add User",    SUCCESS, self._add_user)
        self.btn_add.pack(fill="x", pady=3)

        self.btn_update = self._btn(btn_frame, "✏️  Update User", WARNING, self._update_user)
        self.btn_update.pack(fill="x", pady=3)
        self.btn_update.config(state="disabled")

        self.btn_clear = self._btn(btn_frame, "🔄  Clear Form",  ACCENT,  self._clear_form)
        self.btn_clear.pack(fill="x", pady=3)

        self.btn_delete = self._btn(btn_frame, "🗑️  Delete User", DANGER,  self._delete_user)
        self.btn_delete.pack(fill="x", pady=(12, 3))
        self.btn_delete.config(state="disabled")

    def _add_field(self, parent, key, label, placeholder):
        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill="x", padx=16, pady=4)
        tk.Label(frame, text=label, font=FONT_LABEL, bg=PANEL, fg=FG).pack(anchor="w")
        var = tk.StringVar()
        self.vars[key] = var
        entry = tk.Entry(frame, textvariable=var, font=FONT_ENTRY,
                         bg=ENTRY_BG, fg=FG, insertbackground=FG,
                         relief="flat", bd=0)
        entry.pack(fill="x", ipady=6, pady=(2, 0))
        # placeholder hint
        entry.insert(0, placeholder)
        entry.config(fg=FG_MUTED)
        entry.bind("<FocusIn>",  lambda e, en=entry, ph=placeholder: self._on_focus_in(e, en, ph))
        entry.bind("<FocusOut>", lambda e, en=entry, ph=placeholder, v=var: self._on_focus_out(e, en, ph, v))
        # thin underline
        tk.Frame(frame, bg=ACCENT, height=1).pack(fill="x")

    @staticmethod
    def _on_focus_in(_, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.config(fg=FG)

    @staticmethod
    def _on_focus_out(_, entry, placeholder, var):
        if not entry.get():
            entry.insert(0, placeholder)
            entry.config(fg=FG_MUTED)

    @staticmethod
    def _btn(parent, text, color, cmd):
        return tk.Button(parent, text=text, font=FONT_BTN,
                         bg=color, fg="white", activebackground=color,
                         activeforeground="white", relief="flat", bd=0,
                         cursor="hand2", padx=10, pady=8, command=cmd)

    # ── Right panel ─────────────────────────────
    def _build_table(self, parent):
        right = tk.Frame(parent, bg=PANEL)
        right.pack(side="left", fill="both", expand=True)

        # Search bar
        search_frame = tk.Frame(right, bg=PANEL)
        search_frame.pack(fill="x", padx=12, pady=(12, 6))
        tk.Label(search_frame, text="🔍 Search:", font=FONT_LABEL,
                 bg=PANEL, fg=FG).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._search_users())
        tk.Entry(search_frame, textvariable=self.search_var, font=FONT_ENTRY,
                 bg=ENTRY_BG, fg=FG, insertbackground=FG,
                 relief="flat", bd=0).pack(side="left", fill="x", expand=True,
                                           ipady=5, padx=(6, 0))

        self._btn(search_frame, "✖ Clear", DANGER,
                  lambda: self.search_var.set("")).pack(side="left", padx=(6, 0))

        # Treeview
        cols = ("ID", "First Name", "Last Name", "Birth Date", "Birth Place", "Phone")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                        background=PANEL, fieldbackground=PANEL,
                        foreground=FG, rowheight=28, font=FONT_TABLE,
                        borderwidth=0)
        style.configure("Custom.Treeview.Heading",
                        background=ACCENT, foreground="white",
                        font=FONT_HEAD, relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", ACCENT2)],
                  foreground=[("selected", "white")])

        tree_frame = tk.Frame(right, bg=PANEL)
        tree_frame.pack(fill="both", expand=True, padx=12, pady=6)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                 style="Custom.Treeview",
                                 yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        widths = [0, 110, 110, 95, 110, 110]   # hide ID col
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center",
                             minwidth=0 if col == "ID" else 60)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Footer count label
        self.count_lbl = tk.Label(right, text="", font=FONT_SUB,
                                  bg=PANEL, fg=FG_MUTED)
        self.count_lbl.pack(pady=(0, 8))

    # ──────────────────────────────────────────
    #  CRUD helpers
    # ──────────────────────────────────────────
    def _get_form_data(self):
        placeholders = {
            "first_name":  "e.g. Ahmed",
            "last_name":   "e.g. Benali",
            "birth_date":  "DD/MM/YYYY",
            "birth_place": "e.g. Sétif",
            "phone":       "e.g. 0661234567",
        }
        data = {}
        for key, var in self.vars.items():
            val = var.get().strip()
            if val == placeholders.get(key, ""):
                val = ""
            data[key] = val
        return data

    # ── Validation ──────────────────────────────
    def _validate(self, data, skip_phone_check=False, original_phone=None):
        for field, value in data.items():
            if not value:
                self._flash(f"⚠  Field '{field.replace('_', ' ').title()}' is required.", WARNING)
                return False

        # Date format
        try:
            datetime.strptime(data["birth_date"], "%d/%m/%Y")
        except ValueError:
            self._flash("⚠  Birth Date must be DD/MM/YYYY.", WARNING)
            return False

        # Phone – digits only, 10 chars
        if not re.fullmatch(r"\d{10}", data["phone"]):
            self._flash("⚠  Phone must be exactly 10 digits.", WARNING)
            return False

        # Unique phone
        if not skip_phone_check or data["phone"] != original_phone:
            if self.db.phone_exists(data["phone"]):
                self._flash("⚠  Phone number already exists.", DANGER)
                return False

        return True

    # ── Add ─────────────────────────────────────
    def _add_user(self):
        data = self._get_form_data()
        if not self._validate(data):
            return
        self.db.add_user(data)
        self._flash("✅  User added successfully!", SUCCESS)
        self._clear_form()
        self._load_users()

    # ── Update ──────────────────────────────────
    def _update_user(self):
        if not self.selected_id:
            return
        data = self._get_form_data()
        original_phone = self.db.get_user_by_id(self.selected_id).get("phone", "")
        if not self._validate(data, skip_phone_check=True, original_phone=original_phone):
            return
        self.db.update_user(self.selected_id, data)
        self._flash("✅  User updated successfully!", SUCCESS)
        self._clear_form()
        self._load_users()

    # ── Delete ──────────────────────────────────
    def _delete_user(self):
        if not self.selected_id:
            return
        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this user?\nThis action cannot be undone.",
            icon="warning"
        )
        if confirm:
            self.db.delete_user(self.selected_id)
            self._flash("🗑️  User deleted.", DANGER)
            self._clear_form()
            self._load_users()

    # ──────────────────────────────────────────
    #  Table helpers
    # ──────────────────────────────────────────
    def _load_users(self, users=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        if users is None:
            users = self.db.get_all_users()
        for u in users:
            self.tree.insert("", "end", values=(
                str(u["_id"]),
                u.get("first_name", ""),
                u.get("last_name", ""),
                u.get("birth_date", ""),
                u.get("birth_place", ""),
                u.get("phone", ""),
            ))
        n = len(users)
        self.count_lbl.config(text=f"{n} user{'s' if n != 1 else ''} found")
        self._update_status()

    def _search_users(self):
        query = self.search_var.get().strip()
        results = self.db.search_users(query) if query else self.db.get_all_users()
        self._load_users(results)

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.selected_id = values[0]
        placeholders = ["e.g. Ahmed", "e.g. Benali", "DD/MM/YYYY", "e.g. Sétif", "e.g. 0661234567"]
        keys = ["first_name", "last_name", "birth_date", "birth_place", "phone"]
        for key, val, ph in zip(keys, values[1:], placeholders):
            self.vars[key].set(val)
            # update fg (not placeholder)
        self.btn_update.config(state="normal")
        self.btn_delete.config(state="normal")
        self.btn_add.config(state="disabled")

    # ──────────────────────────────────────────
    #  Misc helpers
    # ──────────────────────────────────────────
    def _clear_form(self):
        placeholders = {
            "first_name":  "e.g. Ahmed",
            "last_name":   "e.g. Benali",
            "birth_date":  "DD/MM/YYYY",
            "birth_place": "e.g. Sétif",
            "phone":       "e.g. 0661234567",
        }
        for key, var in self.vars.items():
            var.set(placeholders[key])
        self.selected_id = None
        self.btn_update.config(state="disabled")
        self.btn_delete.config(state="disabled")
        self.btn_add.config(state="normal")
        self.tree.selection_remove(self.tree.selection())

    def _flash(self, msg, color=FG):
        self.status_lbl.config(text=msg, fg=color)
        self.after(4000, lambda: self.status_lbl.config(text="", fg=FG_MUTED))

    def _update_status(self):
        total = self.db.count_users()
        self.status_lbl.config(text=f"Total in DB: {total} users", fg=FG_MUTED)


if __name__ == "__main__":
    app = UserManagementApp()
    app.mainloop()
# End of app.py
print("Application closed.")