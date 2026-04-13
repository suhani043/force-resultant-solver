"""
Force Resultant Solver — General Input GUI
Solve: Find Fa (spring) and R so that resultant of F and Fa is vertical.
Supports any numeric input with full validation and error feedback.
"""

import tkinter as tk
from tkinter import ttk
import math

# ── Colour palette ────────────────────────────────────────────────────────────
BG        = "#0d1117"
PANEL     = "#161b22"
BORDER    = "#30363d"
ACCENT    = "#58a6ff"
GREEN     = "#3fb950"
ORANGE    = "#d29922"
RED_ERR   = "#f85149"
PURPLE    = "#bc8cff"
TEXT      = "#e6edf3"
MUTED     = "#8b949e"
WARN_BG   = "#2d1a1a"
WARN_FG   = "#f85149"
OK_BG     = "#1a2d1e"
OK_FG     = "#3fb950"
INFO_BG   = "#1a2332"
INFO_FG   = "#58a6ff"

# ── Drawing helpers ───────────────────────────────────────────────────────────
def draw_arrow(canvas, x1, y1, x2, y2, color, width=2, tag="arrow", head=10):
    canvas.create_line(x1, y1, x2, y2, fill=color, width=width, tags=tag)
    angle = math.atan2(y2 - y1, x2 - x1)
    for side in (+0.4, -0.4):
        hx = x2 - head * math.cos(angle - side)
        hy = y2 - head * math.sin(angle - side)
        canvas.create_line(x2, y2, hx, hy, fill=color, width=width, tags=tag)

def draw_dashed(canvas, x1, y1, x2, y2, color, tag="dashed"):
    canvas.create_line(x1, y1, x2, y2, fill=color, width=1,
                       dash=(6, 4), tags=tag)

def draw_arc(canvas, cx, cy, r, start_deg, extent_deg, color, tag="arc"):
    canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                      start=start_deg, extent=extent_deg,
                      outline=color, style=tk.ARC, width=1, tags=tag)


# ── Validation ────────────────────────────────────────────────────────────────
def validate_inputs(f_str, theta_str):
    """
    Returns (F, theta, error_or_warning, is_hard_error).
      Hard error  → F=None, is_hard_error=True   (do not solve)
      Soft warning→ F=float, is_hard_error=False  (solve but show note)
      Clean       → F=float, msg=None
    """
    f_str     = f_str.strip()
    theta_str = theta_str.strip()

    # Empty checks
    if not f_str and not theta_str:
        return None, None, "Both fields are empty.\nEnter F (N) and θ (°).", True
    if not f_str:
        return None, None, "Force F is empty.\nPlease enter a numeric value in Newtons.", True
    if not theta_str:
        return None, None, "Angle θ is empty.\nPlease enter a numeric value in degrees.", True

    # Type checks
    try:
        F = float(f_str)
    except ValueError:
        return None, None, (
            f"'{f_str}' is not a valid number for F.\n"
            f"Accepted formats: 500, -200, 1.5e3, 0.75"
        ), True

    try:
        theta = float(theta_str)
    except ValueError:
        return None, None, (
            f"'{theta_str}' is not a valid number for θ.\n"
            f"Accepted formats: 60, 45.5, -30, 1.2e2"
        ), True

    # Numeric range checks
    if math.isnan(F) or math.isinf(F):
        return None, None, "F must be a finite number (not NaN or Inf).", True
    if math.isnan(theta) or math.isinf(theta):
        return None, None, "θ must be a finite number (not NaN or Inf).", True

    # Physical checks
    if F == 0.0:
        return None, None, "F = 0 N: no force to resolve.\nEnter a non-zero value.", True

    # Soft warnings (still solve)
    warnings = []
    if abs(F) > 1e7:
        warnings.append(f"F = {F:.2e} N is very large — results are valid but physically unusual.")

    theta_norm = theta % 360
    rad = math.radians(theta_norm)
    if abs(math.cos(rad)) < 1e-9:
        warnings.append(f"θ ≈ {theta_norm:.0f}°: bar is vertical → Fₐ ≈ 0 N (no horizontal component).")
    if abs(math.sin(rad)) < 1e-9:
        warnings.append(f"θ ≈ {theta_norm:.0f}°: bar is horizontal → R ≈ 0 N (no vertical component).")
    if F < 0:
        warnings.append("F is negative — interpreted as force in opposite direction along bar.")

    msg = "\n".join(warnings) if warnings else None
    return F, theta, msg, False


# ════════════════════════════════════════════════════════════════════════════
class ForceResultantApp:
    def __init__(self, root):
        self.root = root
        root.title("Force Resultant Solver — Dynamic FBD")
        root.configure(bg=BG)
        root.resizable(True, True)
        root.minsize(980, 640)
        self._last_valid = None
        self._build_ui()
        self._draw_placeholder()

    # ── UI layout ─────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title bar
        title_bar = tk.Frame(self.root, bg=PANEL, pady=10)
        title_bar.pack(fill=tk.X)
        tk.Label(title_bar, text="⚙  Force Resultant Solver",
                 font=("Courier New", 15, "bold"), bg=PANEL, fg=ACCENT
                 ).pack(side=tk.LEFT, padx=20)
        tk.Label(title_bar,
                 text="Find Fₐ & R so that resultant of F and Fₐ is vertical",
                 font=("Courier New", 9), bg=PANEL, fg=MUTED
                 ).pack(side=tk.LEFT, padx=6)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)

        # Left panel
        left = tk.Frame(body, bg=PANEL, width=320,
                        highlightbackground=BORDER, highlightthickness=1)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(12, 6), pady=12)
        left.pack_propagate(False)

        self._build_inputs(left)
        self._build_results(left)
        self._build_legend(left)

        # Right panel (canvas)
        right = tk.Frame(body, bg=BG)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 12), pady=12)
        tk.Label(right, text="FREE BODY DIAGRAM  (dynamic)",
                 font=("Courier New", 10, "bold"), bg=BG, fg=MUTED
                 ).pack(anchor="w", padx=4)
        self.canvas = tk.Canvas(right, bg=BG, bd=0,
                                highlightbackground=BORDER, highlightthickness=1)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(4, 0))
        self.canvas.bind("<Configure>", self._on_resize)

    # ── Input fields ──────────────────────────────────────────────────────
    def _build_inputs(self, parent):
        tk.Label(parent, text="INPUTS", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=MUTED).pack(anchor="w", padx=16, pady=(16, 8))

        def entry_row(label, unit, default, tooltip):
            frame = tk.Frame(parent, bg=PANEL)
            frame.pack(fill=tk.X, padx=16, pady=5)
            tk.Label(frame, text=label, font=("Courier New", 9),
                     bg=PANEL, fg=TEXT, anchor="w", width=24).pack(side=tk.LEFT)
            ent = tk.Entry(frame, font=("Courier New", 10, "bold"),
                           bg="#1c2330", fg=ACCENT, insertbackground=ACCENT,
                           relief=tk.FLAT, width=9,
                           highlightbackground=BORDER, highlightthickness=1)
            ent.insert(0, default)
            ent.pack(side=tk.LEFT, padx=(4, 0))
            tk.Label(frame, text=unit, font=("Courier New", 9),
                     bg=PANEL, fg=MUTED).pack(side=tk.LEFT, padx=(4, 0))
            # Tooltip hint below
            tk.Label(parent, text=tooltip, font=("Courier New", 7),
                     bg=PANEL, fg=MUTED, anchor="w"
                     ).pack(anchor="w", padx=32)
            return ent

        self.ent_F = entry_row(
            "Applied Force  F", "N", "500",
            "Any real number (e.g. 500, -200, 1.5e3)"
        )
        self.ent_theta = entry_row(
            "Bar Angle       θ", "°", "60",
            "Any angle in degrees (e.g. 60, 135, -45, 720)"
        )

        # Solve button
        btn = tk.Button(parent, text="  ▶  SOLVE  ",
                        font=("Courier New", 10, "bold"),
                        bg=ACCENT, fg=BG, activebackground="#79bfff",
                        activeforeground=BG, relief=tk.FLAT, cursor="hand2",
                        command=self._solve)
        btn.pack(padx=16, pady=(14, 2), fill=tk.X)

        tk.Label(parent, text="(or press Enter in any field)",
                 font=("Courier New", 7), bg=PANEL, fg=MUTED
                 ).pack(anchor="w", padx=16)

        for ent in (self.ent_F, self.ent_theta):
            ent.bind("<Return>", lambda e: self._solve())

        # Status / error banner
        self.status_var = tk.StringVar(value="Enter values above and press Solve.")
        self.status_lbl = tk.Label(parent, textvariable=self.status_var,
                                   font=("Courier New", 8),
                                   bg=INFO_BG, fg=INFO_FG,
                                   justify=tk.LEFT, wraplength=270,
                                   anchor="nw", padx=10, pady=8)
        self.status_lbl.pack(fill=tk.X, padx=16, pady=(12, 0))

    # ── Results panel ─────────────────────────────────────────────────────
    def _build_results(self, parent):
        tk.Label(parent, text="SOLUTION", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=MUTED).pack(anchor="w", padx=16, pady=(18, 6))

        self.result_frame = tk.Frame(parent, bg=PANEL)
        self.result_frame.pack(fill=tk.X, padx=16)

        self.res_labels = {}
        rows = [
            ("Fx  = F · cos θ", "Fx", ORANGE),
            ("Fy  = F · sin θ", "Fy", ORANGE),
            ("Fₐ  = Fx",        "Fa", GREEN),
            ("R   = Fy",        "R",  PURPLE),
        ]
        for formula, key, color in rows:
            row = tk.Frame(self.result_frame, bg=PANEL)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=formula, font=("Courier New", 9),
                     bg=PANEL, fg=MUTED, width=16, anchor="w").pack(side=tk.LEFT)
            lbl = tk.Label(row, text="—", font=("Courier New", 10, "bold"),
                           bg=PANEL, fg=color, anchor="e")
            lbl.pack(side=tk.RIGHT)
            self.res_labels[key] = lbl

        self.explain_var = tk.StringVar(value="")
        exp_frame = tk.Frame(parent, bg=INFO_BG,
                             highlightbackground=ACCENT, highlightthickness=1)
        exp_frame.pack(fill=tk.X, padx=16, pady=(12, 4))
        tk.Label(exp_frame, textvariable=self.explain_var,
                 font=("Courier New", 8), bg=INFO_BG, fg=INFO_FG,
                 justify=tk.LEFT, wraplength=265).pack(padx=10, pady=8)

    # ── Legend ────────────────────────────────────────────────────────────
    def _build_legend(self, parent):
        tk.Label(parent, text="LEGEND", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=MUTED).pack(anchor="w", padx=16, pady=(14, 6))
        items = [
            (RED_ERR, "F  — Applied force (along bar)"),
            (GREEN,   "Fₐ — Spring/tensile force (horiz)"),
            (PURPLE,  "R  — Vertical resultant"),
            (ORANGE,  "Fx, Fy — Components (dashed)"),
        ]
        for color, label in items:
            row = tk.Frame(parent, bg=PANEL)
            row.pack(anchor="w", padx=16, pady=2)
            tk.Canvas(row, width=22, height=3, bg=color,
                      highlightthickness=0).pack(side=tk.LEFT, padx=(0, 8))
            tk.Label(row, text=label, font=("Courier New", 8),
                     bg=PANEL, fg=TEXT).pack(side=tk.LEFT)

    # ── Solve ─────────────────────────────────────────────────────────────
    def _solve(self):
        F, theta, msg, is_hard = validate_inputs(
            self.ent_F.get(), self.ent_theta.get()
        )

        if is_hard:
            # Hard error — show message, clear diagram
            self.status_lbl.config(bg=WARN_BG, fg=WARN_FG)
            self.status_var.set("✖  " + msg)
            self._clear_results()
            self._draw_placeholder(error=True)
            return

        if msg:
            # Soft warning
            self.status_lbl.config(bg="#2d2510", fg=ORANGE)
            self.status_var.set("⚠  " + msg)
        else:
            self.status_lbl.config(bg=OK_BG, fg=OK_FG)
            self.status_var.set("✓  Valid inputs — diagram updated.")

        # Compute
        theta_norm = theta % 360
        rad = math.radians(theta_norm)
        Fx = F * math.cos(rad)
        Fy = F * math.sin(rad)
        Fa = Fx
        R  = Fy

        self.res_labels["Fx"].config(text=f"{Fx:+.4f} N")
        self.res_labels["Fy"].config(text=f"{Fy:+.4f} N")
        self.res_labels["Fa"].config(text=f"{Fa:+.4f} N")
        self.res_labels["R"].config( text=f"{R:+.4f} N")

        self.explain_var.set(
            f"θ used: {theta_norm:.2f}°  (= {theta:.2f}° mod 360)\n"
            f"Fx = {F:.4f}·cos({theta_norm:.2f}°) = {Fx:+.4f} N\n"
            f"Fy = {F:.4f}·sin({theta_norm:.2f}°) = {Fy:+.4f} N\n"
            f"For ΣFx = 0 → Fₐ = {Fa:+.4f} N\n"
            f"Vertical resultant R = Fy = {R:+.4f} N"
        )

        self._last_valid = (F, theta_norm, rad, Fx, Fy, Fa, R)
        self._draw_fbd(*self._last_valid)

    def _clear_results(self):
        for lbl in self.res_labels.values():
            lbl.config(text="—")
        self.explain_var.set("")
        self._last_valid = None

    # ── Canvas resize ─────────────────────────────────────────────────────
    def _on_resize(self, event):
        if self._last_valid:
            self._draw_fbd(*self._last_valid)
        else:
            self._draw_placeholder()

    def _draw_placeholder(self, error=False):
        c = self.canvas
        c.delete("all")
        W = c.winfo_width()
        H = c.winfo_height()
        if W < 10 or H < 10:
            return
        color = RED_ERR if error else MUTED
        c.create_text(W / 2, H / 2,
                      text="Enter F and θ, then press Solve\nto see the Free Body Diagram.",
                      font=("Courier New", 13), fill=color, justify=tk.CENTER)

    # ── FBD drawing ───────────────────────────────────────────────────────
    def _draw_fbd(self, F, theta_deg, theta_rad, Fx, Fy, Fa, R):
        c = self.canvas
        c.delete("all")
        W = c.winfo_width()
        H = c.winfo_height()
        if W < 10 or H < 10:
            return

        # ══════════════════════════════════════════════════════════════
        # GEOMETRY NOTES
        # Screen coords: x→ right, y→ DOWN  (so sin flips sign vs math)
        # A = origin pin at (ox, oy)
        # Bar tip B = A + bar_len*(cos θ, -sin θ)   [screen]
        #
        # Component decomposition (SCREEN vectors, all signed):
        #   F along bar from B → A  (positive F) or B → away (negative F)
        #   Fx_scr = Fx * scale  → rightward (+) or leftward (-)
        #   Fy_scr = Fy * scale  → DOWNWARD  (+) when sin θ > 0
        #     (because in screen coords "down" = positive y,
        #      and Fy=F·sin θ with θ in Q1 → bar tip is UP → Fy_scr goes DOWN)
        #
        # Component right-triangle always closes: B → corner → A
        #   corner = (ox, by)   ← same x as A, same y as B
        #   Horizontal leg: B → corner   length = |bx - ox| = |Fx|·scale
        #   Vertical   leg: corner → A   length = |by - oy| = |Fy|·scale
        # This is ALWAYS correct regardless of sign of F or quadrant of θ.
        # ══════════════════════════════════════════════════════════════

        # ── Layout ────────────────────────────────────────────────────
        ox = W * 0.42
        oy = H * 0.60

        # Scale: |F| maps to 28% of short dimension
        scale = min(W, H) * 0.28 / max(abs(F), 1.0)

        # ── Bar tip ───────────────────────────────────────────────────
        bar_len = min(W, H) * 0.28
        bx = ox + bar_len * math.cos(theta_rad)
        by = oy - bar_len * math.sin(theta_rad)   # screen y flip

        # ── Corner of component right-triangle ────────────────────────
        # Always at (ox, by): same column as A, same row as bar tip B
        cx, cy = ox, by

        # ── Wall: place it so it doesn't overlap vectors ───────────────
        # Always to the right of A; wall_x must be > max(ox, bx, fa endpoint)
        fa_end_x = ox - Fa * scale       # Fa endpoint x (signed)
        wall_x   = max(ox + 100, bx + 40, fa_end_x + 40)
        wx = wall_x

        # ── Ground ────────────────────────────────────────────────────
        ground_y = oy
        c.create_line(ox - 100, ground_y + 2, wx + 10, ground_y + 2,
                      fill=BORDER, width=2)
        for i in range(-5, 10):
            gx = ox - 100 + i * 28
            c.create_line(gx, ground_y + 2, gx - 10, ground_y + 16,
                          fill=BORDER, width=1)

        # ── Wall ──────────────────────────────────────────────────────
        c.create_line(wx, ground_y - 20, wx, ground_y + 28,
                      fill=BORDER, width=3)
        for i in range(7):
            c.create_line(wx, ground_y - 16 + i * 8,
                          wx + 10, ground_y - 24 + i * 8,
                          fill=BORDER, width=1)

        # ── Bar ───────────────────────────────────────────────────────
        c.create_line(ox+3, oy+3, bx+3, by+3,
                      fill="#222", width=9, capstyle=tk.ROUND)
        c.create_line(ox, oy, bx, by,
                      fill="#a05c30", width=8, capstyle=tk.ROUND)
        c.create_line(ox-1, oy-1, bx-1, by-1,
                      fill="#d4844a", width=2, capstyle=tk.ROUND)

        # ── Spring coils (A → wall, horizontal at ground level) ───────
        sx0, sx1, coils, amp = ox + 6, wx - 4, 8, 7
        pts = []
        for i in range(coils * 4 + 1):
            t = i / (coils * 4)
            pts += [sx0 + t*(sx1 - sx0),
                    oy + amp * math.sin(t * coils * 2 * math.pi)]
        c.create_line(*pts, fill="#6e8ab0", width=2)

        # ── Pin at A ──────────────────────────────────────────────────
        pr = 6
        c.create_oval(ox-pr, oy-pr, ox+pr, oy+pr,
                      fill=ACCENT, outline=TEXT, width=2)
        c.create_text(ox - 16, oy + 18, text="A",
                      font=("Courier New", 11, "bold"), fill=TEXT)

        # ══════════════════════════════════════════════════════════════
        # VECTORS — drawn in back-to-front order so pin stays on top
        # ══════════════════════════════════════════════════════════════

        # ── 1. Component dashed triangle: B → corner → A ──────────────
        # Horizontal leg B→corner (at bar-tip height, going to A's column)
        draw_dashed(c, bx, by, cx, cy, ORANGE)
        # Vertical leg corner→A (at A's column, going to A's height)
        draw_dashed(c, cx, cy, ox, oy, ORANGE)

        # Right-angle marker at corner — oriented inside the triangle
        sq = 8
        sq_dx = sq if ox > cx else -sq   # toward bx (= toward bar tip)
        sq_dy = sq if oy > cy else -sq   # toward oy (= toward A)
        c.create_rectangle(cx, cy,
                            cx + sq_dx, cy + sq_dy,
                            outline=ORANGE, fill="", width=1)

        # Fx label: centred on horizontal leg, offset above/below
        fx_mid_x = (bx + cx) / 2
        fx_mid_y = by
        fx_lbl_off = -18 if by > oy else +18    # above bar tip if tip is lower
        c.create_text(fx_mid_x, fx_mid_y + fx_lbl_off,
                      text=f"Fx={Fx:+.2f} N",
                      font=("Courier New", 8, "bold"), fill=ORANGE)

        # Fy label: centred on vertical leg, offset left/right
        fy_mid_y = (by + oy) / 2
        fy_lbl_off = -62 if cx >= ox else +62   # left of corner if corner is right of A
        c.create_text(cx + fy_lbl_off, fy_mid_y,
                      text=f"Fy={Fy:+.2f} N",
                      font=("Courier New", 8, "bold"), fill=ORANGE)

        # ── 2. R — vertical resultant from A ──────────────────────────
        # R = Fy (signed). Positive → downward on screen.
        r_ey = oy + R * scale
        draw_arrow(c, ox, oy, ox, r_ey, PURPLE, width=3)

        # R label: always to the right of the arrow, centred vertically
        # Shift further right if Fa is also going right to avoid overlap
        r_lbl_x = ox + 65
        r_lbl_y = (oy + r_ey) / 2
        c.create_text(r_lbl_x, r_lbl_y,
                      text=f"R={R:+.2f} N",
                      font=("Courier New", 9, "bold"), fill=PURPLE)

        # ── 3. Fₐ — horizontal spring force from A ────────────────────
        # Fa = Fx (signed). Positive Fa → leftward (ox - fa_px).
        fa_ey = oy
        draw_arrow(c, ox, oy, fa_end_x, fa_ey, GREEN, width=3)

        # Fa label: above arrow if R is downward, below if R is upward
        # Also nudge horizontally so it doesn't sit on top of the R label
        fa_mid_x = (ox + fa_end_x) / 2
        fa_lbl_y = oy - 22 if R >= 0 else oy + 22
        c.create_text(fa_mid_x, fa_lbl_y,
                      text=f"Fₐ={Fa:+.2f} N",
                      font=("Courier New", 9, "bold"), fill=GREEN)

        # ── 4. F — applied force along bar ────────────────────────────
        # Positive F: arrow from bar tip TOWARD A (compression).
        # Negative F: arrow from bar tip AWAY FROM A (tension).
        sign  = 1 if F >= 0 else -1
        dir_x = -sign * math.cos(theta_rad)   # unit vec toward/away A
        dir_y =  sign * math.sin(theta_rad)   # screen y
        f_px  = abs(F) * scale
        fex   = bx + f_px * dir_x
        fey   = by + f_px * dir_y
        draw_arrow(c, bx, by, fex, fey, RED_ERR, width=3)

        # F label: perpendicular to bar, on the outer side
        # Perpendicular unit vector (rotated 90° CCW from bar direction)
        perp_x =  math.sin(theta_rad)
        perp_y =  math.cos(theta_rad)   # screen: cos stays positive upward
        # Place label at bar midpoint, offset outward
        f_lbl_x = (bx + ox) / 2 + perp_x * 28
        f_lbl_y = (by + oy) / 2 - perp_y * 28
        c.create_text(f_lbl_x, f_lbl_y,
                      text=f"F={F:+.2f} N",
                      font=("Courier New", 9, "bold"), fill=RED_ERR)

        # ── Redraw pin on top of everything ───────────────────────────
        c.create_oval(ox-pr, oy-pr, ox+pr, oy+pr,
                      fill=ACCENT, outline=TEXT, width=2)

        # ── Angle arc at A ────────────────────────────────────────────
        arc_r  = 36
        t_norm = theta_deg % 360
        extent = t_norm if t_norm <= 180 else t_norm - 360
        draw_arc(c, ox, oy, arc_r, 0, extent, ACCENT)
        mid_rad = math.radians(t_norm / 2)
        c.create_text(ox + (arc_r + 18) * math.cos(mid_rad),
                      oy - (arc_r + 18) * math.sin(mid_rad),
                      text=f"{t_norm:.1f}°",
                      font=("Courier New", 9, "bold"), fill=ACCENT)

        # ── Title & equilibrium check ──────────────────────────────────
        c.create_text(W / 2, 22, text="FREE BODY DIAGRAM",
                      font=("Courier New", 11, "bold"), fill=MUTED)
        c.create_text(W - 8, H - 10,
                      text=(f"ΣFx = Fₐ − Fx = {Fa - Fx:+.5f} N  "
                            f"|  ΣFy = R − Fy = {R - Fy:+.5f} N"),
                      font=("Courier New", 8), fill=MUTED, anchor="se")


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style(root)
    for theme in ("clam", "alt", "default"):
        if theme in style.theme_names():
            style.theme_use(theme)
            break
    ForceResultantApp(root)
    root.mainloop()
