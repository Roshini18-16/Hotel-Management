import tkinter as tk
from tkinter import ttk, messagebox
from database import get_all_users, add_user, delete_user

BG    = "#0f1923"; PANEL = "#1a2535"; ACCENT = "#c9a84c"; ACCENT2 = "#e8c96a"
WHITE = "#f0f4ff"; SUBTEXT= "#7a8fa6"; CARD  = "#1e2e42"; BORDER  = "#2e4060"
RED   = "#e05252"; ENTRY  = "#243045"
ROLES = ["admin","manager","receptionist","staff"]

def _style():
    s = ttk.Style(); s.theme_use("clam")
    s.configure("D.Treeview", background=CARD, foreground=WHITE,
                fieldbackground=CARD, rowheight=30, font=("Arial",10))
    s.configure("D.Treeview.Heading", background=PANEL, foreground=ACCENT, font=("Arial",10,"bold"))
    s.map("D.Treeview", background=[("selected",ACCENT)], foreground=[("selected","#111")])

class StaffFrame:
    def __init__(self, parent, current_user):
        self.parent = parent
        self.current_user = current_user
        _style(); self._build(); self._load()

    def _build(self):
        bar = tk.Frame(self.parent, bg=PANEL, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Label(bar, text="👤  Staff Management", font=("Georgia",16,"bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        tk.Button(bar, text="＋  Add Staff", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=16, pady=8, cursor="hand2",
                  command=self._add).pack(side="right", padx=16, pady=12)

        # Notice
        notice = tk.Frame(self.parent, bg="#1f2d1f", padx=14, pady=8)
        notice.pack(fill="x", padx=24, pady=10)
        tk.Label(notice, text="ℹ  Staff accounts are used to log in to this system. Passwords are stored securely (SHA-256 hashed).",
                 font=("Arial",9), bg="#1f2d1f", fg=SUBTEXT).pack(anchor="w")

        cols = ("ID","Username","Role","Joined")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings",
                                  style="D.Treeview", height=16)
        for col, w in zip(cols, [60, 200, 150, 180]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")
        self.tree.column("Username", anchor="w")

        vsb = ttk.Scrollbar(self.parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(24,0), pady=(0,8))
        vsb.pack(side="left", fill="y", pady=(0,8), padx=(0,8))

        bf = tk.Frame(self.parent, bg=BG); bf.pack(fill="x", padx=24, pady=(0,16))
        tk.Button(bf, text="🗑  Remove Staff", font=("Arial",10),
                  bg=RED, fg="#111", bd=0, padx=18, pady=8,
                  cursor="hand2", command=self._delete).pack(side="left", padx=4)

    def _load(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        for u in get_all_users():
            you = " (You)" if u['username'] == self.current_user['username'] else ""
            self.tree.insert("", "end", iid=str(u['id']), values=(
                u['id'], u['username'] + you, u['role'].capitalize(),
                (u['created_at'] or '')[:10]
            ))

    def _add(self):
        StaffDialog(self.parent, on_save=lambda d: self._do_add(d))

    def _do_add(self, d):
        try:
            add_user(d['username'], d['password'], d['role'])
            messagebox.showinfo("✅ Success", f"Staff member '{d['username']}' added!")
            self._load()
        except Exception as e:
            messagebox.showerror("Error", f"Username may already exist.\n{e}")

    def _delete(self):
        s = self.tree.selection()
        if not s: messagebox.showwarning("Select","Select a staff member first."); return
        uid = int(s[0])
        users = get_all_users()
        user = next((u for u in users if u['id'] == uid), None)
        if user and user['username'] == self.current_user['username']:
            messagebox.showwarning("Cannot Delete","You cannot delete your own account."); return
        if messagebox.askyesno("Confirm","Remove this staff member?"):
            delete_user(uid); self._load()


class StaffDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("Add Staff Member"); self.grab_set()
        self.resizable(False, False); self.configure(bg=PANEL)
        self.geometry("400x380"); self._center(); self.on_save = on_save; self._build()

    def _center(self):
        self.update_idletasks(); sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"400x380+{(sw-400)//2}+{(sh-380)//2}")

    def _build(self):
        tk.Label(self, text="Add Staff Member", font=("Georgia",14,"bold"),
                 bg=PANEL, fg=WHITE).pack(pady=16)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        f = tk.Frame(self, bg=PANEL, padx=28, pady=14); f.pack(fill="both", expand=True)
        f.columnconfigure(0, weight=1)

        self.v = {k: tk.StringVar() for k in ["username","password","confirm","role"]}
        self.v['role'].set("staff")

        for i,(lbl,key,show) in enumerate([
            ("Username *","username",False),
            ("Password *","password",True),
            ("Confirm Password *","confirm",True),
        ]):
            tk.Label(f, text=lbl, font=("Arial",9,"bold"), bg=PANEL, fg=SUBTEXT
                     ).grid(row=i*2, column=0, sticky="w", pady=(8,1))
            e = tk.Entry(f, textvariable=self.v[key], font=("Arial",11),
                         bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0, relief="flat",
                         show="●" if show else "")
            e.grid(row=i*2+1, column=0, sticky="ew", ipady=8, pady=(0,2))

        tk.Label(f, text="Role *", font=("Arial",9,"bold"), bg=PANEL, fg=SUBTEXT
                 ).grid(row=6, column=0, sticky="w", pady=(8,1))
        ttk.Combobox(f, textvariable=self.v['role'], values=ROLES,
                     state="readonly", font=("Arial",11)
                     ).grid(row=7, column=0, sticky="ew", ipady=6, pady=(0,8))

        tk.Frame(f, bg=BORDER, height=1).grid(row=8, column=0, sticky="ew", pady=8)
        br = tk.Frame(f, bg=PANEL); br.grid(row=9, column=0, sticky="w")
        tk.Button(br, text="Add Staff", font=("Arial",11,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=24, pady=10,
                  cursor="hand2", command=self._save).pack(side="left", padx=(0,8))
        tk.Button(br, text="Cancel", font=("Arial",11), bg=CARD, fg=WHITE,
                  bd=0, padx=16, pady=10, cursor="hand2",
                  command=self.destroy).pack(side="left")

    def _save(self):
        d = {k: v.get().strip() for k, v in self.v.items()}
        if not d['username'] or not d['password']:
            messagebox.showwarning("Required","Username and password are required.", parent=self); return
        if d['password'] != d['confirm']:
            messagebox.showerror("Mismatch","Passwords do not match.", parent=self); return
        if len(d['password']) < 4:
            messagebox.showwarning("Weak","Password must be at least 4 characters.", parent=self); return
        self.on_save(d); self.destroy()
