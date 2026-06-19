import tkinter as tk
from tkinter import ttk
from database import get_dashboard_stats, get_all_bookings

# ── Colours ───────────────────────────────────────────────
BG       = "#0f1923"
PANEL    = "#1a2535"
SIDEBAR  = "#111d2b"
ACCENT   = "#c9a84c"
ACCENT2  = "#e8c96a"
WHITE    = "#f0f4ff"
SUBTEXT  = "#7a8fa6"
CARD_BG  = "#1e2e42"
BORDER   = "#2e4060"
GREEN    = "#4caf7d"
RED      = "#e05252"
ORANGE   = "#e09452"
BLUE     = "#4c8faf"
PURPLE   = "#8f6fcf"

class DashboardWindow:
    def __init__(self, root, user, login_root=None):
        self.root        = root
        self.user        = user
        self.login_root  = login_root
        self.current_frame = None

        self.root.title("Grand Palace Hotel — Management System")
        self.root.state("zoomed")          # maximise on Windows/Linux
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_layout()
        self._show_dashboard()

    def _on_close(self):
        self.root.destroy()
        if self.login_root:
            self.login_root.destroy()

    # ── Main layout ───────────────────────────────────────
    def _build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand
        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=0, pady=0)
        tk.Frame(brand, bg=ACCENT, height=3).pack(fill="x")
        tk.Label(brand, text="✦ Grand Palace", font=("Georgia", 14, "bold"),
                 bg=SIDEBAR, fg=WHITE).pack(pady=(14, 0))
        tk.Label(brand, text="Hotel Management", font=("Arial", 8),
                 bg=SIDEBAR, fg=SUBTEXT).pack(pady=(0, 14))
        tk.Frame(brand, bg=BORDER, height=1).pack(fill="x")

        # Nav items
        nav_items = [
            ("🏠  Dashboard",     self._show_dashboard),
            ("🛏  Rooms",          self._show_rooms),
            ("👥  Guests",         self._show_guests),
            ("📋  Bookings",       self._show_bookings),
            ("📊  Reports",        self._show_reports),
            ("👤  Staff",          self._show_staff),
        ]
        self.nav_buttons = []
        tk.Frame(self.sidebar, bg=SIDEBAR, height=10).pack()
        for label, cmd in nav_items:
            btn = tk.Button(self.sidebar, text=label, font=("Arial", 11),
                            bg=SIDEBAR, fg=SUBTEXT, bd=0, relief="flat",
                            anchor="w", padx=24, pady=12, cursor="hand2",
                            activebackground=CARD_BG, activeforeground=WHITE,
                            command=lambda c=cmd, b=label: self._nav_click(c, b))
            btn.pack(fill="x")
            self.nav_buttons.append((btn, label))

        # Bottom user info
        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(side="bottom", fill="x")
        user_frame = tk.Frame(self.sidebar, bg=SIDEBAR)
        user_frame.pack(side="bottom", fill="x", padx=16, pady=14)
        avatar = tk.Label(user_frame, text=self.user['username'][0].upper(),
                          font=("Arial", 13, "bold"),
                          bg=ACCENT, fg="#1a1a1a", width=3, height=1)
        avatar.pack(side="left", padx=(0,10))
        tk.Label(user_frame, text=self.user['username'],
                 font=("Arial", 10, "bold"), bg=SIDEBAR, fg=WHITE).pack(anchor="w")
        tk.Label(user_frame, text=self.user['role'].capitalize(),
                 font=("Arial", 8), bg=SIDEBAR, fg=SUBTEXT).pack(anchor="w")

        # Logout
        logout_btn = tk.Button(self.sidebar, text="⏻  Logout", font=("Arial", 10),
                               bg=SIDEBAR, fg=RED, bd=0, relief="flat",
                               anchor="w", padx=24, pady=10, cursor="hand2",
                               command=self._logout)
        logout_btn.pack(side="bottom", fill="x")

        # Main content area
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="right", fill="both", expand=True)

    def _nav_click(self, cmd, label):
        for btn, lbl in self.nav_buttons:
            if lbl == label:
                btn.configure(bg=CARD_BG, fg=ACCENT)
            else:
                btn.configure(bg=SIDEBAR, fg=SUBTEXT)
        cmd()

    def _logout(self):
        self.root.destroy()
        if self.login_root:
            self.login_root.deiconify()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ── Top bar ───────────────────────────────────────────
    def _make_topbar(self, title):
        bar = tk.Frame(self.content, bg=PANEL, height=58)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text=title, font=("Georgia", 16, "bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=28, pady=14)
        from datetime import datetime
        tk.Label(bar, text=datetime.now().strftime("%A, %d %B %Y"),
                 font=("Arial", 9), bg=PANEL, fg=SUBTEXT).pack(side="right", padx=28)

    # ── DASHBOARD ─────────────────────────────────────────
    def _show_dashboard(self):
        self._clear_content()
        self._make_topbar("Dashboard")

        canvas = tk.Canvas(self.content, bg=BG, bd=0, highlightthickness=0)
        scroll = ttk.Scrollbar(self.content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        frame = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width))

        stats = get_dashboard_stats()

        cards = [
            ("Total Rooms",     stats['total_rooms'],     "🏨", BLUE,   "All rooms"),
            ("Available",       stats['available_rooms'], "✅", GREEN,  "Ready for guests"),
            ("Occupied",        stats['occupied_rooms'],  "🛏", ORANGE, "Currently booked"),
            ("Total Guests",    stats['total_guests'],    "👥", PURPLE, "Registered guests"),
            ("Total Bookings",  stats['total_bookings'],  "📋", ACCENT, "All time"),
            ("Revenue",         f"₹{stats['revenue']:,.0f}", "💰", GREEN, "Checked out"),
        ]

        # Stats row
        stats_frame = tk.Frame(frame, bg=BG)
        stats_frame.pack(fill="x", padx=24, pady=20)
        for i, (title, value, icon, color, sub) in enumerate(cards):
            card = tk.Frame(stats_frame, bg=CARD_BG, padx=18, pady=16,
                            highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            stats_frame.columnconfigure(i, weight=1)

            tk.Label(card, text=icon, font=("Arial", 22), bg=CARD_BG).pack(anchor="w")
            tk.Label(card, text=str(value), font=("Arial", 20, "bold"),
                     bg=CARD_BG, fg=color).pack(anchor="w", pady=(4, 0))
            tk.Label(card, text=title, font=("Arial", 10, "bold"),
                     bg=CARD_BG, fg=WHITE).pack(anchor="w")
            tk.Label(card, text=sub, font=("Arial", 8),
                     bg=CARD_BG, fg=SUBTEXT).pack(anchor="w")

        # Recent bookings table
        recent_frame = tk.Frame(frame, bg=CARD_BG, padx=0, pady=0,
                                highlightbackground=BORDER, highlightthickness=1)
        recent_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        hdr = tk.Frame(recent_frame, bg=PANEL)
        hdr.pack(fill="x", padx=0)
        tk.Label(hdr, text="📋  Recent Bookings", font=("Arial", 12, "bold"),
                 bg=PANEL, fg=WHITE).pack(side="left", padx=16, pady=12)

        cols = ("ID", "Guest", "Room", "Type", "Check In", "Check Out", "Amount", "Status")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background=CARD_BG, foreground=WHITE,
                         fieldbackground=CARD_BG, rowheight=32,
                         font=("Arial", 10))
        style.configure("Dark.Treeview.Heading", background=PANEL, foreground=ACCENT,
                         font=("Arial", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", ACCENT)],
                  foreground=[("selected", "#1a1a1a")])

        tree = ttk.Treeview(recent_frame, columns=cols, show="headings",
                             style="Dark.Treeview", height=12)
        for col in cols:
            tree.heading(col, text=col)
            w = 60 if col=="ID" else (160 if col in ("Guest",) else 110)
            tree.column(col, width=w, anchor="center")
        tree.column("Guest", anchor="w")

        bookings = get_all_bookings()
        for b in bookings[:15]:
            status_icon = "✅" if b['status']=="Checked Out" else ("❌" if b['status']=="Cancelled" else "🔵")
            tree.insert("", "end", values=(
                f"#{b['id']}", b['guest_name'], b['room_number'], b['room_type'],
                b['check_in'], b['check_out'],
                f"₹{b['total_amount']:,.0f}",
                f"{status_icon} {b['status']}"
            ))
        tree.pack(fill="both", expand=True, padx=0, pady=0)

    # ── Rooms, Guests, Bookings, Reports, Staff modules ──
    def _show_rooms(self):
        self._clear_content()
        from rooms_module import RoomsFrame
        RoomsFrame(self.content)

    def _show_guests(self):
        self._clear_content()
        from guests_module import GuestsFrame
        GuestsFrame(self.content)

    def _show_bookings(self):
        self._clear_content()
        from bookings_module import BookingsFrame
        BookingsFrame(self.content)

    def _show_reports(self):
        self._clear_content()
        from reports_module import ReportsFrame
        ReportsFrame(self.content)

    def _show_staff(self):
        self._clear_content()
        from staff_module import StaffFrame
        StaffFrame(self.content, self.user)
