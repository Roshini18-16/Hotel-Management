import tkinter as tk
from tkinter import ttk, messagebox
from database import init_db, authenticate
from dashboard import DashboardWindow

# ── Colour palette ────────────────────────────────────────
BG        = "#0f1923"
PANEL     = "#1a2535"
ACCENT    = "#c9a84c"
ACCENT2   = "#e8c96a"
WHITE     = "#f0f4ff"
SUBTEXT   = "#7a8fa6"
ENTRY_BG  = "#243045"
BORDER    = "#2e4060"
RED       = "#e05252"
GREEN     = "#4caf7d"

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Grand Palace Hotel — Login")
        self.root.geometry("900x600")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self._center_window(900, 600)
        self._build()

    def _center_window(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build(self):
        # ── Left decorative panel ─────────────────────────
        left = tk.Frame(self.root, bg=PANEL, width=420)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="✦", font=("Georgia", 48), bg=PANEL, fg=ACCENT).pack(pady=(70, 0))
        tk.Label(left, text="Grand Palace", font=("Georgia", 26, "bold"), bg=PANEL, fg=WHITE).pack(pady=(8, 0))
        tk.Label(left, text="HOTEL MANAGEMENT SYSTEM", font=("Courier", 9, "bold"),
                 bg=PANEL, fg=ACCENT).pack(pady=(2, 30))

        sep = tk.Frame(left, bg=ACCENT, height=2, width=200)
        sep.pack(pady=8)

        features = [
            ("🏨", "Room Management"),
            ("👥", "Guest Registry"),
            ("📋", "Booking System"),
            ("📊", "Revenue Reports"),
            ("🔑", "Staff Control"),
        ]
        for icon, text in features:
            row = tk.Frame(left, bg=PANEL)
            row.pack(anchor="w", padx=60, pady=5)
            tk.Label(row, text=icon, font=("Arial", 13), bg=PANEL).pack(side="left")
            tk.Label(row, text=f"  {text}", font=("Arial", 11), bg=PANEL, fg=SUBTEXT).pack(side="left")

        tk.Label(left, text="© 2024 Grand Palace Hotel", font=("Arial", 8),
                 bg=PANEL, fg=SUBTEXT).pack(side="bottom", pady=20)

        # ── Right login form ──────────────────────────────
        right = tk.Frame(self.root, bg=BG)
        right.pack(side="right", fill="both", expand=True)

        tk.Frame(right, bg=BG).pack(expand=True)  # spacer

        form = tk.Frame(right, bg=BG)
        form.pack(pady=20, padx=50)

        tk.Label(form, text="Welcome Back", font=("Georgia", 22, "bold"),
                 bg=BG, fg=WHITE).pack(anchor="w")
        tk.Label(form, text="Sign in to manage your hotel", font=("Arial", 10),
                 bg=BG, fg=SUBTEXT).pack(anchor="w", pady=(4, 30))

        # Username
        tk.Label(form, text="USERNAME", font=("Arial", 8, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w")
        self.username_var = tk.StringVar()
        usr_frame = tk.Frame(form, bg=ENTRY_BG, highlightbackground=BORDER,
                              highlightthickness=1, bd=0)
        usr_frame.pack(fill="x", pady=(4, 16))
        tk.Label(usr_frame, text=" 👤 ", font=("Arial", 11), bg=ENTRY_BG, fg=SUBTEXT).pack(side="left")
        tk.Entry(usr_frame, textvariable=self.username_var, font=("Arial", 12),
                 bg=ENTRY_BG, fg=WHITE, insertbackground=WHITE, bd=0,
                 relief="flat", width=22).pack(side="left", ipady=10, pady=2)

        # Password
        tk.Label(form, text="PASSWORD", font=("Arial", 8, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w")
        self.password_var = tk.StringVar()
        pw_frame = tk.Frame(form, bg=ENTRY_BG, highlightbackground=BORDER,
                             highlightthickness=1, bd=0)
        pw_frame.pack(fill="x", pady=(4, 24))
        tk.Label(pw_frame, text=" 🔒 ", font=("Arial", 11), bg=ENTRY_BG, fg=SUBTEXT).pack(side="left")
        pw_entry = tk.Entry(pw_frame, textvariable=self.password_var, show="●",
                            font=("Arial", 12), bg=ENTRY_BG, fg=WHITE,
                            insertbackground=WHITE, bd=0, relief="flat", width=22)
        pw_entry.pack(side="left", ipady=10, pady=2)
        pw_entry.bind("<Return>", lambda e: self._login())

        # Error label
        self.error_var = tk.StringVar()
        tk.Label(form, textvariable=self.error_var, font=("Arial", 9),
                 bg=BG, fg=RED).pack(anchor="w", pady=(0, 8))

        # Login button
        login_btn = tk.Button(form, text="  Sign In  →", font=("Arial", 12, "bold"),
                              bg=ACCENT, fg="#1a1a1a", bd=0, relief="flat",
                              padx=30, pady=12, cursor="hand2",
                              activebackground=ACCENT2, activeforeground="#1a1a1a",
                              command=self._login)
        login_btn.pack(fill="x")

        # Hint
        hint = tk.Frame(form, bg="#1f2d3d", padx=14, pady=10)
        hint.pack(fill="x", pady=20)
        tk.Label(hint, text="ℹ  Default:  admin  /  admin123",
                 font=("Courier", 9), bg="#1f2d3d", fg=SUBTEXT).pack()

        tk.Frame(right, bg=BG).pack(expand=True)  # spacer

    def _login(self):
        usr = self.username_var.get().strip()
        pw  = self.password_var.get().strip()
        if not usr or not pw:
            self.error_var.set("⚠  Please fill in both fields.")
            return
        user = authenticate(usr, pw)
        if user:
            self.root.withdraw()
            dash = tk.Toplevel(self.root)
            dash.protocol("WM_DELETE_WINDOW", self.root.destroy)
            DashboardWindow(dash, dict(user), self.root)
        else:
            self.error_var.set("✗  Invalid username or password.")
            self.password_var.set("")


def main():
    init_db()
    root = tk.Tk()
    app  = LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
