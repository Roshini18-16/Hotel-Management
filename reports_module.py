import tkinter as tk
from tkinter import ttk
from database import get_connection, get_dashboard_stats

BG    = "#0f1923"; PANEL = "#1a2535"; ACCENT = "#c9a84c"
WHITE = "#f0f4ff"; SUBTEXT= "#7a8fa6"; CARD  = "#1e2e42"; BORDER = "#2e4060"
GREEN = "#4caf7d"; RED = "#e05252"; BLUE = "#4c8faf"; ORANGE = "#e09452"

class ReportsFrame:
    def __init__(self, parent):
        self.parent = parent
        self._build()

    def _build(self):
        bar = tk.Frame(self.parent, bg=PANEL, height=58)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Label(bar, text="📊  Reports & Analytics", font=("Georgia",16,"bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        tk.Button(bar, text="🔄  Refresh", font=("Arial",10),
                  bg=CARD, fg=WHITE, bd=0, padx=14, pady=7, cursor="hand2",
                  command=self._refresh).pack(side="right", padx=16, pady=12)

        canvas = tk.Canvas(self.parent, bg=BG, bd=0, highlightthickness=0)
        vsb    = ttk.Scrollbar(self.parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        self.frame = tk.Frame(canvas, bg=BG)
        wid = canvas.create_window((0,0), window=self.frame, anchor="nw")
        self.frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(wid, width=e.width))
        self._load()

    def _refresh(self):
        for w in self.frame.winfo_children(): w.destroy()
        self._load()

    def _load(self):
        f = self.frame
        stats = get_dashboard_stats()

        # ── KPI Cards ─────────────────────────────────────
        kpi_row = tk.Frame(f, bg=BG); kpi_row.pack(fill="x", padx=24, pady=20)
        kpis = [
            ("Total Revenue",     f"₹{stats['revenue']:,.0f}",  GREEN,  "From checked-out bookings"),
            ("Active Bookings",   stats['active_bookings'],      BLUE,   "Currently confirmed"),
            ("Total Bookings",    stats['total_bookings'],       ACCENT, "All time"),
            ("Occupancy Rate",    f"{int(stats['occupied_rooms']/max(stats['total_rooms'],1)*100)}%",
             ORANGE, "Current occupancy"),
        ]
        for i,(title,val,col,sub) in enumerate(kpis):
            card = tk.Frame(kpi_row, bg=CARD, padx=16, pady=14,
                            highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            kpi_row.columnconfigure(i, weight=1)
            tk.Label(card, text=str(val), font=("Arial",20,"bold"), bg=CARD, fg=col).pack(anchor="w")
            tk.Label(card, text=title, font=("Arial",10,"bold"), bg=CARD, fg=WHITE).pack(anchor="w")
            tk.Label(card, text=sub, font=("Arial",8), bg=CARD, fg=SUBTEXT).pack(anchor="w")

        # ── Room Type Revenue ──────────────────────────────
        self._section(f, "🏨  Revenue by Room Type")
        conn = get_connection()
        type_data = conn.execute('''
            SELECT r.room_type, COUNT(b.id) as bookings, COALESCE(SUM(b.total_amount),0) as revenue
            FROM rooms r LEFT JOIN bookings b ON r.id=b.room_id AND b.status='Checked Out'
            GROUP BY r.room_type ORDER BY revenue DESC
        ''').fetchall()
        self._table(f, ("Room Type","Bookings","Revenue"),
                    [(r['room_type'], r['bookings'], f"₹{r['revenue']:,.0f}") for r in type_data])

        # ── Monthly ───────────────────────────────────────
        self._section(f, "📅  Monthly Bookings Summary")
        monthly = conn.execute('''
            SELECT strftime('%Y-%m', created_at) as month,
                   COUNT(*) as bookings,
                   SUM(CASE WHEN status='Checked Out' THEN total_amount ELSE 0 END) as revenue
            FROM bookings GROUP BY month ORDER BY month DESC LIMIT 12
        ''').fetchall()
        self._table(f, ("Month","Bookings","Revenue"),
                    [(r['month'], r['bookings'], f"₹{r['revenue']:,.0f}") for r in monthly])

        # ── Room Status ───────────────────────────────────
        self._section(f, "🛏  Room Status Summary")
        room_stat = conn.execute('''
            SELECT status, COUNT(*) as count FROM rooms GROUP BY status
        ''').fetchall()
        self._table(f, ("Status","Count"),
                    [(r['status'], r['count']) for r in room_stat])

        # ── Top Guests ────────────────────────────────────
        self._section(f, "⭐  Top Guests (by bookings)")
        top_guests = conn.execute('''
            SELECT g.name, COUNT(b.id) as visits, COALESCE(SUM(b.total_amount),0) as spent
            FROM guests g LEFT JOIN bookings b ON g.id=b.guest_id
            GROUP BY g.id ORDER BY visits DESC LIMIT 10
        ''').fetchall()
        self._table(f, ("Guest","Visits","Total Spent"),
                    [(r['name'], r['visits'], f"₹{r['spent']:,.0f}") for r in top_guests])

        conn.close()

    def _section(self, parent, title):
        tk.Label(parent, text=title, font=("Arial",13,"bold"),
                 bg=BG, fg=ACCENT).pack(anchor="w", padx=28, pady=(18,4))
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=28, pady=(0,8))

    def _table(self, parent, cols, rows):
        s = ttk.Style(); s.theme_use("clam")
        s.configure("R.Treeview", background=CARD, foreground=WHITE,
                    fieldbackground=CARD, rowheight=28, font=("Arial",10))
        s.configure("R.Treeview.Heading", background=PANEL, foreground=ACCENT, font=("Arial",10,"bold"))
        s.map("R.Treeview", background=[("selected",ACCENT)], foreground=[("selected","#111")])

        t = ttk.Treeview(parent, columns=cols, show="headings",
                          style="R.Treeview", height=min(len(rows)+1, 8))
        for col in cols:
            t.heading(col, text=col)
            t.column(col, width=200, anchor="center")
        t.column(cols[0], anchor="w")
        for row in rows:
            t.insert("", "end", values=row)
        t.pack(fill="x", padx=28, pady=(0,8))
