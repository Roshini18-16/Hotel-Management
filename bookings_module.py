import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from database import (get_all_bookings, get_all_guests, get_available_rooms,
                      add_booking, checkout_booking, cancel_booking, get_booking_by_id, get_room_by_id)

BG    = "#0f1923"; PANEL = "#1a2535"; ACCENT = "#c9a84c"; ACCENT2 = "#e8c96a"
WHITE = "#f0f4ff"; SUBTEXT= "#7a8fa6"; CARD  = "#1e2e42"; BORDER  = "#2e4060"
RED   = "#e05252"; GREEN  = "#4caf7d"; ENTRY  = "#243045"; ORANGE = "#e09452"

def _style():
    s = ttk.Style(); s.theme_use("clam")
    s.configure("D.Treeview", background=CARD, foreground=WHITE,
                fieldbackground=CARD, rowheight=30, font=("Arial",10))
    s.configure("D.Treeview.Heading", background=PANEL, foreground=ACCENT, font=("Arial",10,"bold"))
    s.map("D.Treeview", background=[("selected",ACCENT)], foreground=[("selected","#111")])

class BookingsFrame:
    def __init__(self, parent):
        self.parent = parent
        _style(); self._build(); self._load()

    def _build(self):
        bar = tk.Frame(self.parent, bg=PANEL, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Label(bar, text="📋  Booking Management", font=("Georgia",16,"bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        tk.Button(bar, text="＋  New Booking", font=("Arial",10,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=16, pady=8,
                  cursor="hand2", command=self._new_booking).pack(side="right", padx=16, pady=12)

        sf = tk.Frame(self.parent, bg=BG); sf.pack(fill="x", padx=24, pady=10)
        tk.Label(sf, text="Search:", font=("Arial",10), bg=BG, fg=SUBTEXT).pack(side="left")
        self.sv = tk.StringVar(); self.sv.trace("w", lambda *a: self._load())
        tk.Entry(sf, textvariable=self.sv, font=("Arial",10),
                 bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0, width=26,
                 relief="flat").pack(side="left", ipady=6, padx=8)

        tk.Label(sf, text="  Status:", font=("Arial",10), bg=BG, fg=SUBTEXT).pack(side="left")
        self.fv = tk.StringVar(value="All")
        cb = ttk.Combobox(sf, textvariable=self.fv,
                          values=["All","Confirmed","Checked Out","Cancelled"],
                          state="readonly", width=14)
        cb.pack(side="left", padx=6, ipady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self._load())

        cols = ("ID","Guest","Room","Type","Check In","Check Out","Nights","Amount","Status","Created")
        self.tree = ttk.Treeview(self.parent, columns=cols, show="headings",
                                  style="D.Treeview", height=18)
        ws = {"ID":50,"Guest":150,"Room":70,"Type":110,"Check In":100,"Check Out":100,
              "Nights":60,"Amount":100,"Status":110,"Created":130}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=ws.get(col,100), anchor="center")
        self.tree.column("Guest", anchor="w")

        vsb = ttk.Scrollbar(self.parent, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(24,0), pady=(0,8))
        vsb.pack(side="left", fill="y", pady=(0,8), padx=(0,8))

        bf = tk.Frame(self.parent, bg=BG); bf.pack(fill="x", padx=24, pady=(0,16))
        for txt, cmd, col in [
            ("🚪  Check Out",  self._checkout,  GREEN),
            ("❌  Cancel",     self._cancel,    ORANGE),
            ("🧾  Invoice",    self._invoice,   ACCENT),
        ]:
            tk.Button(bf, text=txt, font=("Arial",10), bg=col, fg="#111",
                      bd=0, padx=16, pady=8, cursor="hand2", command=cmd).pack(side="left", padx=4)

    def _load(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        q = self.sv.get().lower(); f = self.fv.get()
        for b in get_all_bookings():
            if q and q not in b['guest_name'].lower() and q not in b['room_number'].lower(): continue
            if f != "All" and b['status'] != f: continue
            try:
                d1 = datetime.strptime(b['check_in'],  '%Y-%m-%d')
                d2 = datetime.strptime(b['check_out'], '%Y-%m-%d')
                nights = (d2 - d1).days
            except: nights = "?"
            icon = {"Confirmed":"🔵","Checked Out":"✅","Cancelled":"❌"}.get(b['status'],"⚪")
            self.tree.insert("", "end", iid=str(b['id']), values=(
                f"#{b['id']}", b['guest_name'], b['room_number'], b['room_type'],
                b['check_in'], b['check_out'], nights,
                f"₹{b['total_amount']:,.0f}", f"{icon} {b['status']}",
                (b['created_at'] or '')[:10]
            ))

    def _sel_id(self):
        s = self.tree.selection()
        if not s: messagebox.showwarning("Select","Select a booking first."); return None
        return int(s[0])

    def _new_booking(self):
        BookingDialog(self.parent, on_save=lambda d: self._do_add(d))

    def _do_add(self, d):
        add_booking(d['guest_id'], d['room_id'], d['check_in'], d['check_out'],
                    d['adults'], d['children'], d['total'], d['advance'], d['requests'])
        messagebox.showinfo("✅ Booked", f"Booking confirmed! Total: ₹{d['total']:,.0f}")
        self._load()

    def _checkout(self):
        bid = self._sel_id();
        if not bid: return
        b = get_booking_by_id(bid)
        if b['status'] != 'Confirmed':
            messagebox.showwarning("Info", "Only confirmed bookings can be checked out."); return
        if messagebox.askyesno("Confirm Checkout", f"Check out {b['guest_name']} from Room {b['room_number']}?"):
            checkout_booking(bid, b['room_id'])
            messagebox.showinfo("✅ Checked Out", "Guest checked out successfully!")
            self._load()

    def _cancel(self):
        bid = self._sel_id()
        if not bid: return
        b = get_booking_by_id(bid)
        if b['status'] != 'Confirmed':
            messagebox.showwarning("Info","Only confirmed bookings can be cancelled."); return
        if messagebox.askyesno("Confirm Cancel","Cancel this booking?"):
            cancel_booking(bid, b['room_id'])
            self._load()

    def _invoice(self):
        bid = self._sel_id()
        if not bid: return
        InvoiceWindow(self.parent, bid)


class BookingDialog(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title("New Booking"); self.grab_set()
        self.resizable(False, False); self.configure(bg=PANEL)
        self.geometry("520x640"); self._center()
        self.on_save = on_save
        self.guests  = get_all_guests()
        self.rooms   = get_available_rooms()
        self._build()

    def _center(self):
        self.update_idletasks(); sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"520x640+{(sw-520)//2}+{(sh-640)//2}")

    def _build(self):
        tk.Label(self, text="New Booking", font=("Georgia",14,"bold"),
                 bg=PANEL, fg=WHITE).pack(pady=16)
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        canvas = tk.Canvas(self, bg=PANEL, bd=0, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        f = tk.Frame(canvas, bg=PANEL, padx=28, pady=10); canvas.create_window((0,0),window=f,anchor="nw")
        f.columnconfigure(0, weight=1); f.columnconfigure(1, weight=1)

        def lbl(t, r, c=0, cs=1):
            tk.Label(f, text=t, font=("Arial",9,"bold"), bg=PANEL, fg=SUBTEXT
                     ).grid(row=r, column=c, columnspan=cs, sticky="w", pady=(8,1))
        def ent(var, r, c=0, cs=1):
            tk.Entry(f, textvariable=var, font=("Arial",11),
                     bg=ENTRY, fg=WHITE, insertbackground=WHITE, bd=0,
                     relief="flat").grid(row=r, column=c, columnspan=cs, sticky="ew", ipady=8, pady=(0,2))

        self.v = {k: tk.StringVar() for k in
                  ["guest","room","check_in","check_out","adults","children","advance","requests"]}
        self.v['adults'].set("1"); self.v['children'].set("0")
        self.v['check_in'].set(date.today().strftime('%Y-%m-%d'))
        self.v['check_out'].set(date.today().strftime('%Y-%m-%d').replace(
            str(date.today().day), str(date.today().day + 1)))

        # Guest dropdown
        lbl("Select Guest *", 0, 0, 2)
        g_names = [f"{g['id']} — {g['name']} ({g['phone']})" for g in self.guests]
        cb_g = ttk.Combobox(f, textvariable=self.v['guest'], values=g_names, state="readonly", font=("Arial",11))
        cb_g.grid(row=1, column=0, columnspan=2, sticky="ew", ipady=6, pady=(0,2))

        # Room dropdown
        lbl("Select Room *", 2, 0, 2)
        r_names = [f"{r['id']} — Room {r['room_number']} ({r['room_type']}) ₹{r['price_per_night']:,.0f}/night" for r in self.rooms]
        self.cb_r = ttk.Combobox(f, textvariable=self.v['room'], values=r_names, state="readonly", font=("Arial",11))
        self.cb_r.grid(row=3, column=0, columnspan=2, sticky="ew", ipady=6, pady=(0,2))
        self.cb_r.bind("<<ComboboxSelected>>", lambda e: self._calc())

        lbl("Check-In Date * (YYYY-MM-DD)", 4, 0)
        lbl("Check-Out Date * (YYYY-MM-DD)", 4, 1)
        ent(self.v['check_in'],  5, 0)
        ent(self.v['check_out'], 5, 1)
        for v in [self.v['check_in'], self.v['check_out']]:
            v.trace("w", lambda *a: self._calc())

        lbl("Adults", 6, 0); lbl("Children", 6, 1)
        ent(self.v['adults'],   7, 0); ent(self.v['children'], 7, 1)

        lbl("Advance Paid ₹", 8, 0, 2)
        ent(self.v['advance'], 9, 0)

        lbl("Special Requests", 10, 0, 2)
        ent(self.v['requests'], 11, 0, 2)

        # Summary box
        self.summary_frame = tk.Frame(f, bg="#0f1923", padx=14, pady=12)
        self.summary_frame.grid(row=12, column=0, columnspan=2, sticky="ew", pady=12)
        self.summary_lbl = tk.Label(self.summary_frame, text="Select room and dates to see total.",
                                    font=("Courier",10), bg="#0f1923", fg=SUBTEXT, justify="left")
        self.summary_lbl.pack(anchor="w")

        br = tk.Frame(f, bg=PANEL); br.grid(row=13, column=0, columnspan=2, sticky="w", pady=6)
        tk.Button(br, text="Confirm Booking", font=("Arial",11,"bold"),
                  bg=ACCENT, fg="#111", bd=0, padx=24, pady=10,
                  cursor="hand2", command=self._save).pack(side="left", padx=(0,8))
        tk.Button(br, text="Cancel", font=("Arial",11), bg=CARD, fg=WHITE,
                  bd=0, padx=16, pady=10, cursor="hand2",
                  command=self.destroy).pack(side="left")

    def _calc(self):
        try:
            d1 = datetime.strptime(self.v['check_in'].get(),  '%Y-%m-%d')
            d2 = datetime.strptime(self.v['check_out'].get(), '%Y-%m-%d')
            nights = (d2 - d1).days
            if nights <= 0: self.summary_lbl.config(text="⚠  Check-out must be after check-in."); return
            r_sel = self.v['room'].get()
            if not r_sel: return
            rid = int(r_sel.split(" — ")[0])
            room = next((r for r in self.rooms if r['id'] == rid), None)
            if room:
                total = nights * room['price_per_night']
                self.summary_lbl.config(fg=ACCENT, text=(
                    f"  Room  : {room['room_number']} ({room['room_type']})\n"
                    f"  Nights: {nights}\n"
                    f"  Rate  : ₹{room['price_per_night']:,.0f}/night\n"
                    f"  Total : ₹{total:,.0f}"
                ))
        except: pass

    def _save(self):
        v = {k: vr.get().strip() for k, vr in self.v.items()}
        if not v['guest'] or not v['room']:
            messagebox.showwarning("Required", "Select guest and room.", parent=self); return
        try:
            d1 = datetime.strptime(v['check_in'],  '%Y-%m-%d')
            d2 = datetime.strptime(v['check_out'], '%Y-%m-%d')
            nights = (d2 - d1).days
            if nights <= 0: raise ValueError("Bad dates")
        except:
            messagebox.showerror("Error", "Invalid dates. Format: YYYY-MM-DD", parent=self); return

        rid  = int(v['room'].split(" — ")[0])
        gid  = int(v['guest'].split(" — ")[0])
        room = next((r for r in self.rooms if r['id'] == rid), None)
        total = nights * room['price_per_night']
        adv   = float(v['advance'] or 0)
        self.on_save({'guest_id': gid, 'room_id': rid, 'check_in': v['check_in'],
                      'check_out': v['check_out'], 'adults': int(v['adults'] or 1),
                      'children': int(v['children'] or 0), 'total': total,
                      'advance': adv, 'requests': v['requests']})
        self.destroy()


class InvoiceWindow(tk.Toplevel):
    def __init__(self, parent, booking_id):
        super().__init__(parent)
        self.title(f"Invoice — Booking #{booking_id}")
        self.geometry("560x640"); self.configure(bg=PANEL)
        self.resizable(False, False); self._center()
        b = get_booking_by_id(booking_id)
        self._build(b)

    def _center(self):
        self.update_idletasks(); sw = self.winfo_screenwidth(); sh = self.winfo_screenheight()
        self.geometry(f"560x640+{(sw-560)//2}+{(sh-640)//2}")

    def _build(self, b):
        try:
            d1 = datetime.strptime(b['check_in'], '%Y-%m-%d')
            d2 = datetime.strptime(b['check_out'], '%Y-%m-%d')
            nights = (d2 - d1).days
        except: nights = 0

        gst  = b['total_amount'] * 0.18
        grand= b['total_amount'] + gst

        # Header
        hdr = tk.Frame(self, bg="#0f1923"); hdr.pack(fill="x", padx=0, pady=0)
        tk.Label(hdr, text="✦  GRAND PALACE HOTEL", font=("Georgia",16,"bold"),
                 bg="#0f1923", fg=ACCENT).pack(pady=(20,4))
        tk.Label(hdr, text="Banjara Hills, Hyderabad — Tel: +91-40-12345678",
                 font=("Arial",9), bg="#0f1923", fg=SUBTEXT).pack()
        tk.Label(hdr, text=f"GSTIN: 36AAAAA0000A1Z5",
                 font=("Courier",9), bg="#0f1923", fg=SUBTEXT).pack(pady=(0,10))
        tk.Frame(hdr, bg=ACCENT, height=2).pack(fill="x")

        body = tk.Frame(self, bg=PANEL); body.pack(fill="both", expand=True, padx=28, pady=16)

        def row(label, value, bold=False, color=WHITE):
            r = tk.Frame(body, bg=PANEL); r.pack(fill="x", pady=2)
            tk.Label(r, text=label, font=("Arial", 10, "bold" if bold else "normal"),
                     bg=PANEL, fg=SUBTEXT, width=22, anchor="w").pack(side="left")
            tk.Label(r, text=str(value), font=("Arial", 10, "bold" if bold else "normal"),
                     bg=PANEL, fg=color, anchor="w").pack(side="left")

        tk.Label(body, text=f"Invoice #INV-{b['id']:04d}", font=("Courier",11,"bold"),
                 bg=PANEL, fg=ACCENT).pack(anchor="w", pady=(0,10))

        sep = lambda: tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=6)

        sep()
        row("Guest Name:",     b['guest_name'])
        row("Phone:",          b['phone'] or "—")
        row("Email:",          b['email'] or "—")
        row("Address:",        (b['address'] or "—")[:40])
        sep()
        row("Room Number:",    b['room_number'])
        row("Room Type:",      b['room_type'])
        row("Check-In:",       b['check_in'])
        row("Check-Out:",      b['check_out'])
        row("Nights:",         nights)
        row("Adults/Children:",f"{b['adults']} / {b['children']}")
        sep()
        row("Rate/Night:",     f"₹{b['price_per_night']:,.2f}")
        row("Sub Total:",      f"₹{b['total_amount']:,.2f}")
        row("GST (18%):",      f"₹{gst:,.2f}")
        row("Grand Total:",    f"₹{grand:,.2f}", bold=True, color=ACCENT)
        row("Advance Paid:",   f"₹{b['advance_paid']:,.2f}")
        row("Balance Due:",    f"₹{grand - b['advance_paid']:,.2f}", bold=True, color=RED)
        sep()
        row("Status:",         b['status'])
        sep()

        tk.Label(body, text="Thank you for staying at Grand Palace Hotel!",
                 font=("Georgia",10,"italic"), bg=PANEL, fg=SUBTEXT).pack(pady=8)

        tk.Button(self, text="Close", font=("Arial",11), bg=ACCENT, fg="#111",
                  bd=0, padx=30, pady=10, cursor="hand2",
                  command=self.destroy).pack(pady=(0,16))
