import tkinter as tk
from tkinter import ttk, messagebox
from database import get_all_rooms, add_room, update_room, delete_room, get_room_by_id

BG      = "#0f1923"; PANEL  = "#1a2535"; ACCENT = "#c9a84c"; ACCENT2 = "#e8c96a"
WHITE   = "#f0f4ff"; SUBTEXT= "#7a8fa6"; CARD   = "#1e2e42"; BORDER  = "#2e4060"
GREEN   = "#4caf7d"; RED    = "#e05252"; ENTRY  = "#243045"
ROOM_TYPES = ["Standard","Deluxe","Suite","Presidential Suite"]
STATUSES   = ["Available","Occupied","Maintenance","Reserved"]

def style_treeview():
    s = ttk.Style(); s.theme_use("clam")
    s.configure("D.Treeview", background=CARD, foreground=WHITE,
                fieldbackground=CARD, rowheight=30, font=("Arial",10))
    s.configure("D.Treeview.Heading", background=PANEL, foreground=ACCENT,
                font=("Arial",10,"bold"))
    s.map("D.Treeview", background=[("selected",ACCENT)], foreground=[("selected","#111")])

class RoomsFrame:
    def __init__(self, parent):
        self.parent = parent
        style_treeview()
        self._build()
        self._load()

    def _build(self):
        # Top bar
        bar = tk.Frame(self.parent, bg=PANEL, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Label(bar, text="🛏  Room Management", font=("Georgia",16,"bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        tk.Button(bar, text="＋  Add Room", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=16, pady=8, cursor="hand2",
                  activebackground=ACCENT2, command=self._open_add).pack(side="right", padx=16, pady=12)

        # Search bar
        sf = tk.Frame(self.parent, bg=BG)
        sf.pack(fill="x", padx=24, pady=10)
        tk.Label(sf, text="Search:", font=("Arial",10), bg=BG, fg=SUBTEXT).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self._load())
        tk.Entry(sf, textvariable=self.search_var, font=("Arial",10),
                 bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0, width=28,
                 relief="flat").pack(side="left", ipady=6, padx=8)

        # Filter
        tk.Label(sf, text="  Status:", font=("Arial",10), bg=BG, fg=SUBTEXT).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        cb = ttk.Combobox(sf, textvariable=self.filter_var, values=["All"]+STATUSES,
                          width=14, state="readonly")
        cb.pack(side="left", padx=6, ipady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self._load())

        # Treeview
        cols = ("ID","Room No","Type","Price/Night","Capacity","Floor","Amenities","Status")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings",
                                  style="D.Treeview", height=20)
        widths = {"ID":50,"Room No":80,"Type":120,"Price/Night":110,
                  "Capacity":80,"Floor":60,"Amenities":260,"Status":100}
        for col in cols:
            self.tree.heading(col, text=col, command=lambda c=col: self._sort(c))
            self.tree.column(col, width=widths.get(col,100), anchor="center")
        self.tree.column("Amenities", anchor="w")

        vsb = ttk.Scrollbar(self.parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(24,0), pady=(0,16))
        vsb.pack(side="left", fill="y", pady=(0,16), padx=(0,8))

        # Action buttons
        btn_frame = tk.Frame(self.parent, bg=BG)
        btn_frame.pack(fill="x", padx=24, pady=(0,16))
        for txt, cmd, col in [
            ("✏  Edit",   self._edit,   ACCENT),
            ("🗑  Delete", self._delete, RED),
        ]:
            tk.Button(btn_frame, text=txt, font=("Arial",10), bg=col, fg="#111",
                      bd=0, padx=18, pady=8, cursor="hand2",
                      command=cmd).pack(side="left", padx=4)

    def _load(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        rooms = get_all_rooms()
        q = self.search_var.get().lower()
        f = self.filter_var.get()
        for r in rooms:
            if q and q not in r['room_number'].lower() and q not in r['room_type'].lower():
                continue
            if f != "All" and r['status'] != f:
                continue
            icon = {"Available":"🟢","Occupied":"🔴","Maintenance":"🟡","Reserved":"🔵"}.get(r['status'],"⚪")
            self.tree.insert("", "end", iid=str(r['id']), values=(
                r['id'], r['room_number'], r['room_type'],
                f"₹{r['price_per_night']:,.0f}", r['capacity'],
                r['floor'], r['amenities'], f"{icon} {r['status']}"
            ))

    def _sort(self, col):
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children()]
        data.sort()
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a room first.")
            return None
        return int(sel[0])

    def _open_add(self):
        RoomDialog(self.parent, title="Add Room", on_save=lambda d: self._save_add(d))

    def _save_add(self, d):
        try:
            add_room(d['room_number'], d['room_type'], float(d['price']),
                     int(d['capacity']), d['amenities'], int(d['floor']))
            messagebox.showinfo("✅ Success", f"Room {d['room_number']} added!")
            self._load()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _edit(self):
        rid = self._selected_id()
        if not rid: return
        room = get_room_by_id(rid)
        RoomDialog(self.parent, title="Edit Room", room=room,
                   on_save=lambda d: self._save_edit(rid, d))

    def _save_edit(self, rid, d):
        update_room(rid, d['room_number'], d['room_type'], float(d['price']),
                    int(d['capacity']), d['amenities'], d['status'], int(d['floor']))
        messagebox.showinfo("✅ Updated", "Room updated successfully!")
        self._load()

    def _delete(self):
        rid = self._selected_id()
        if not rid: return
        if messagebox.askyesno("Confirm Delete", "Delete this room permanently?"):
            delete_room(rid)
            self._load()


class RoomDialog(tk.Toplevel):
    def __init__(self, parent, title, on_save, room=None):
        super().__init__(parent)
        self.title(title); self.grab_set()
        self.resizable(False, False)
        self.configure(bg=PANEL)
        self.geometry("460x520")
        self._center()
        self.on_save = on_save
        self.room    = room
        self._build()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        x = (sw-460)//2; y = (sh-520)//2
        self.geometry(f"460x520+{x}+{y}")

    def _field(self, frame, label, row, col=0):
        tk.Label(frame, text=label, font=("Arial",9,"bold"),
                 bg=PANEL, fg=SUBTEXT).grid(row=row, column=col, sticky="w", pady=(10,2), padx=20)

    def _entry(self, frame, var, row, col=0):
        e = tk.Entry(frame, textvariable=var, font=("Arial",11),
                     bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0,
                     relief="flat", width=22)
        e.grid(row=row, column=col, sticky="ew", padx=20, ipady=8, pady=(0,4))
        return e

    def _build(self):
        tk.Label(self, text=self.title(), font=("Georgia",14,"bold"),
                 bg=PANEL, fg=WHITE).pack(pady=18)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        f = tk.Frame(self, bg=PANEL); f.pack(fill="both", expand=True)
        f.columnconfigure(0, weight=1)

        self.vars = {k: tk.StringVar() for k in
                     ["room_number","room_type","price","capacity","floor","amenities","status"]}

        if self.room:
            self.vars['room_number'].set(self.room['room_number'])
            self.vars['room_type'].set(self.room['room_type'])
            self.vars['price'].set(self.room['price_per_night'])
            self.vars['capacity'].set(self.room['capacity'])
            self.vars['floor'].set(self.room['floor'])
            self.vars['amenities'].set(self.room['amenities'] or "")
            self.vars['status'].set(self.room['status'])

        fields = [("Room Number *", "room_number", None),
                  ("Room Type *",   "room_type",   ROOM_TYPES),
                  ("Price/Night ₹*","price",        None),
                  ("Capacity",      "capacity",     None),
                  ("Floor",         "floor",        None),
                  ("Amenities",     "amenities",    None),]
        if self.room:
            fields.append(("Status", "status", STATUSES))

        for i, (lbl, key, opts) in enumerate(fields):
            self._field(f, lbl, i*2)
            if opts:
                cb = ttk.Combobox(f, textvariable=self.vars[key], values=opts,
                                  state="readonly", font=("Arial",11), width=21)
                cb.grid(row=i*2+1, column=0, sticky="ew", padx=20, ipady=6, pady=(0,4))
            else:
                self._entry(f, self.vars[key], i*2+1)

        tk.Frame(f, bg=BORDER, height=1).grid(row=len(fields)*2+1, columnspan=2, sticky="ew", padx=20, pady=12)
        btn_row = tk.Frame(f, bg=PANEL); btn_row.grid(row=len(fields)*2+2, sticky="ew", padx=20)
        tk.Button(btn_row, text="Save", font=("Arial",11,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=30, pady=10,
                  cursor="hand2", command=self._save).pack(side="left", padx=(0,8))
        tk.Button(btn_row, text="Cancel", font=("Arial",11),
                  bg=CARD, fg=WHITE, bd=0, padx=20, pady=10,
                  cursor="hand2", command=self.destroy).pack(side="left")

    def _save(self):
        d = {k: v.get().strip() for k, v in self.vars.items()}
        if not d['room_number'] or not d['price']:
            messagebox.showwarning("Required", "Room number and price are required.", parent=self)
            return
        try: float(d['price'])
        except: messagebox.showerror("Error", "Price must be a number.", parent=self); return
        self.on_save(d); self.destroy()
