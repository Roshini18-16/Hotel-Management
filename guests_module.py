import tkinter as tk
from tkinter import ttk, messagebox
from database import get_all_guests, add_guest, update_guest, delete_guest, get_guest_by_id

BG    = "#0f1923"; PANEL = "#1a2535"; ACCENT = "#c9a84c"; ACCENT2 = "#e8c96a"
WHITE = "#f0f4ff"; SUBTEXT= "#7a8fa6"; CARD  = "#1e2e42"; BORDER  = "#2e4060"
RED   = "#e05252"; ENTRY  = "#243045"
ID_PROOFS = ["Aadhar Card","Passport","Driving Licence","Voter ID","PAN Card","Other"]

def _style():
    s = ttk.Style(); s.theme_use("clam")
    s.configure("D.Treeview", background=CARD, foreground=WHITE,
                fieldbackground=CARD, rowheight=30, font=("Arial",10))
    s.configure("D.Treeview.Heading", background=PANEL, foreground=ACCENT, font=("Arial",10,"bold"))
    s.map("D.Treeview", background=[("selected",ACCENT)], foreground=[("selected","#111")])

class GuestsFrame:
    def __init__(self, parent):
        self.parent = parent
        _style()
        self._build()
        self._load()

    def _build(self):
        bar = tk.Frame(self.parent, bg=PANEL, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Label(bar, text="👥  Guest Registry", font=("Georgia",16,"bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        tk.Button(bar, text="＋  Register Guest", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=16, pady=8, cursor="hand2",
                  command=self._add).pack(side="right", padx=16, pady=12)

        sf = tk.Frame(self.parent, bg=BG); sf.pack(fill="x", padx=24, pady=10)
        tk.Label(sf, text="Search:", font=("Arial",10), bg=BG, fg=SUBTEXT).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._load())
        tk.Entry(sf, textvariable=self.search_var, font=("Arial",10),
                 bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0, width=28,
                 relief="flat").pack(side="left", ipady=6, padx=8)

        cols = ("ID","Name","Phone","Email","Blood Group","ID Proof","ID Number","Address")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings",
                                  style="D.Treeview", height=20)
        ws = {"ID":50,"Name":160,"Phone":110,"Email":180,"Blood Group":90,
              "ID Proof":120,"ID Number":120,"Address":200}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=ws.get(col,100), anchor="center")
        self.tree.column("Name", anchor="w")
        self.tree.column("Email", anchor="w")
        self.tree.column("Address", anchor="w")

        vsb = ttk.Scrollbar(self.parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(24,0), pady=(0,8))
        vsb.pack(side="left", fill="y", pady=(0,8), padx=(0,8))

        bf = tk.Frame(self.parent, bg=BG); bf.pack(fill="x", padx=24, pady=(0,16))
        for txt, cmd, col in [("✏  Edit", self._edit, ACCENT), ("🗑  Delete", self._delete, RED)]:
            tk.Button(bf, text=txt, font=("Arial",10), bg=col, fg="#111",
                      bd=0, padx=18, pady=8, cursor="hand2", command=cmd).pack(side="left", padx=4)

    def _load(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        q = self.search_var.get().lower()
        for g in get_all_guests():
            if q and q not in g['name'].lower() and q not in (g['phone'] or '').lower():
                continue
            self.tree.insert("", "end", iid=str(g['id']), values=(
                g['id'], g['name'], g['phone'] or "—", g['email'] or "—",
                g['blood_group'] or "—" if 'blood_group' in g.keys() else "—",
                g['id_proof'] or "—", g['id_number'] or "—", g['address'] or "—"
            ))

    def _sel_id(self):
        s = self.tree.selection()
        if not s: messagebox.showwarning("Select","Select a guest first."); return None
        return int(s[0])

    def _add(self):
        GuestDialog(self.parent, "Register Guest", lambda d: self._do_add(d))

    def _do_add(self, d):
        add_guest(d['name'], d['phone'], d['email'], d['address'], d['id_proof'], d['id_number'])
        messagebox.showinfo("✅ Success", f"Guest '{d['name']}' registered!")
        self._load()

    def _edit(self):
        gid = self._sel_id()
        if not gid: return
        guest = get_guest_by_id(gid)
        GuestDialog(self.parent, "Edit Guest", lambda d: self._do_edit(gid, d), guest)

    def _do_edit(self, gid, d):
        update_guest(gid, d['name'], d['phone'], d['email'], d['address'], d['id_proof'], d['id_number'])
        messagebox.showinfo("✅ Updated", "Guest updated!"); self._load()

    def _delete(self):
        gid = self._sel_id()
        if not gid: return
        if messagebox.askyesno("Confirm", "Delete this guest?"):
            delete_guest(gid); self._load()


class GuestDialog(tk.Toplevel):
    def __init__(self, parent, title, on_save, guest=None):
        super().__init__(parent)
        self.title(title); self.grab_set()
        self.resizable(False, False); self.configure(bg=PANEL)
        self.geometry("440x540"); self._center()
        self.on_save = on_save; self.guest = guest
        self._build()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"440x540+{(sw-440)//2}+{(sh-540)//2}")

    def _build(self):
        tk.Label(self, text=self.title(), font=("Georgia",14,"bold"),
                 bg=PANEL, fg=WHITE).pack(pady=16)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        f = tk.Frame(self, bg=PANEL); f.pack(fill="both", expand=True, padx=24, pady=10)
        f.columnconfigure(0, weight=1); f.columnconfigure(1, weight=1)

        self.v = {k: tk.StringVar() for k in
                  ["name","phone","email","address","id_proof","id_number"]}
        if self.guest:
            self.v['name'].set(self.guest['name'])
            self.v['phone'].set(self.guest['phone'] or '')
            self.v['email'].set(self.guest['email'] or '')
            self.v['address'].set(self.guest['address'] or '')
            self.v['id_proof'].set(self.guest['id_proof'] or '')
            self.v['id_number'].set(self.guest['id_number'] or '')

        def lbl(text, r, c=0, cs=1):
            tk.Label(f, text=text, font=("Arial",9,"bold"),
                     bg=PANEL, fg=SUBTEXT).grid(row=r, column=c, columnspan=cs, sticky="w", pady=(8,1))
        def ent(var, r, c=0, cs=1, w=22):
            tk.Entry(f, textvariable=var, font=("Arial",11),
                     bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0,
                     relief="flat", width=w).grid(row=r, column=c, columnspan=cs,
                                                   sticky="ew", ipady=8, pady=(0,2))
        lbl("Full Name *", 0, 0, 2);  ent(self.v['name'], 1, 0, 2)
        lbl("Phone *", 2, 0);  ent(self.v['phone'], 3, 0)
        lbl("Email", 2, 1);    ent(self.v['email'], 3, 1)
        lbl("ID Proof Type", 4, 0)
        cb = ttk.Combobox(f, textvariable=self.v['id_proof'], values=ID_PROOFS,
                          state="readonly", font=("Arial",11))
        cb.grid(row=5, column=0, sticky="ew", ipady=6, pady=(0,2))
        lbl("ID Number", 4, 1); ent(self.v['id_number'], 5, 1)
        lbl("Address", 6, 0, 2); ent(self.v['address'], 7, 0, 2)

        tk.Frame(f, bg=BORDER, height=1).grid(row=8, columnspan=2, sticky="ew", pady=12)
        br = tk.Frame(f, bg=PANEL); br.grid(row=9, columnspan=2, sticky="w")
        tk.Button(br, text="Save", font=("Arial",11,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=28, pady=10,
                  cursor="hand2", command=self._save).pack(side="left", padx=(0,8))
        tk.Button(br, text="Cancel", font=("Arial",11),
                  bg="#1e2e42", fg=WHITE, bd=0, padx=18, pady=10,
                  cursor="hand2", command=self.destroy).pack(side="left")

    def _save(self):
        d = {k: v.get().strip() for k, v in self.v.items()}
        if not d['name'] or not d['phone']:
            messagebox.showwarning("Required", "Name and phone are required.", parent=self); return
        self.on_save(d); self.destroy()
