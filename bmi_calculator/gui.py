"""Advanced graphical BMI calculator with history and trend analysis."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from bmi_calculator.auth import AuthError, AuthStorage, StorageError as AuthStorageError
from bmi_calculator.core import ValidationError, calculate_bmi, categorize_bmi
from bmi_calculator.storage import AccessDeniedError, BMIStorage, StorageError

# Color palette
COLORS = {
    "bg": "#f1f5f9",
    "header": "#0f766e",
    "header_dark": "#115e59",
    "card": "#ffffff",
    "primary": "#0d9488",
    "primary_dark": "#0f766e",
    "text": "#1e293b",
    "text_muted": "#64748b",
    "border": "#e2e8f0",
    "result_bg": "#ecfdf5",
    "result_border": "#6ee7b7",
    "stats_bg": "#f0f9ff",
    "stats_border": "#7dd3fc",
    "row_odd": "#f8fafc",
    "row_even": "#ffffff",
}


def setup_styles() -> None:
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(".", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 10))
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Card.TFrame", background=COLORS["card"])
    style.configure("TLabel", background=COLORS["bg"], foreground=COLORS["text"])
    style.configure("Card.TLabel", background=COLORS["card"], foreground=COLORS["text"])
    style.configure("Muted.TLabel", background=COLORS["bg"], foreground=COLORS["text_muted"], font=("Segoe UI", 9))
    style.configure("CardMuted.TLabel", background=COLORS["card"], foreground=COLORS["text_muted"], font=("Segoe UI", 9))
    style.configure("CardHeading.TLabel", background=COLORS["card"], foreground=COLORS["primary_dark"], font=("Segoe UI", 11, "bold"))

    style.configure(
        "TLabelframe",
        background=COLORS["card"],
        bordercolor=COLORS["border"],
        relief="solid",
    )
    style.configure(
        "TLabelframe.Label",
        background=COLORS["card"],
        foreground=COLORS["primary_dark"],
        font=("Segoe UI", 10, "bold"),
    )
    style.configure("TEntry", fieldbackground="#ffffff", padding=6)
    style.configure("TCombobox", fieldbackground="#ffffff", padding=4)

    style.configure(
        "Primary.TButton",
        background=COLORS["primary"],
        foreground="#ffffff",
        font=("Segoe UI", 10, "bold"),
        padding=(14, 8),
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", COLORS["primary_dark"]), ("pressed", COLORS["header_dark"])],
        foreground=[("disabled", "#cbd5e1")],
    )
    style.configure(
        "Secondary.TButton",
        background="#ffffff",
        foreground=COLORS["primary_dark"],
        font=("Segoe UI", 10),
        padding=(14, 8),
        borderwidth=1,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", "#f0fdfa"), ("pressed", "#ccfbf1")],
    )

    style.configure(
        "Treeview",
        background=COLORS["row_even"],
        fieldbackground=COLORS["row_even"],
        foreground=COLORS["text"],
        rowheight=28,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["primary"],
        foreground="#ffffff",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
    )
    style.map("Treeview.Heading", background=[("active", COLORS["primary_dark"])])
    style.configure("Vertical.TScrollbar", background=COLORS["border"], troughcolor=COLORS["bg"])


def _create_password_field(parent: tk.Widget, label_text: str) -> tuple[ttk.Entry, tk.Button]:
    """Create a password entry with a show/hide eye toggle."""
    tk.Label(parent, text=label_text, bg=COLORS["card"], fg=COLORS["text_muted"], font=("Segoe UI", 9)).pack(
        anchor=tk.W, pady=(0, 4)
    )

    row = tk.Frame(parent, bg=COLORS["card"])
    row.pack(fill=tk.X, pady=(0, 14))

    entry = ttk.Entry(row, show="•")
    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

    visible = {"state": False}

    def toggle_visibility() -> None:
        if visible["state"]:
            entry.config(show="•")
            toggle_btn.config(text="👁")
            visible["state"] = False
        else:
            entry.config(show="")
            toggle_btn.config(text="🙈")
            visible["state"] = True

    def reset_visibility() -> None:
        entry.config(show="•")
        toggle_btn.config(text="👁")
        visible["state"] = False

    toggle_btn = tk.Button(
        row,
        text="👁",
        command=toggle_visibility,
        bg=COLORS["card"],
        fg=COLORS["text_muted"],
        activebackground="#f0fdfa",
        activeforeground=COLORS["primary_dark"],
        font=("Segoe UI", 12),
        bd=0,
        padx=6,
        pady=2,
        cursor="hand2",
        relief=tk.FLAT,
    )
    toggle_btn.pack(side=tk.RIGHT, padx=(8, 0))

    entry.reset_visibility = reset_visibility  # type: ignore[attr-defined]

    return entry, toggle_btn


class AuthScreen:
    """Login and registration screen."""

    def __init__(self, root: tk.Tk, auth: AuthStorage, on_success: callable) -> None:
        self.root = root
        self.auth = auth
        self.on_success = on_success
        self.mode = "login"

        self.root.title("BMI Calculator — Sign In")
        self.root.geometry("480x520")
        self.root.minsize(440, 480)
        self.root.configure(bg=COLORS["bg"])

        self._build_layout()

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=COLORS["header"], height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="BMI Calculator",
            bg=COLORS["header"],
            fg="#ffffff",
            font=("Segoe UI", 22, "bold"),
        ).pack(pady=(22, 4))

        tk.Label(
            header,
            text="Sign in to access your personal health data",
            bg=COLORS["header"],
            fg="#ccfbf1",
            font=("Segoe UI", 10),
        ).pack()

        container = tk.Frame(self.root, bg=COLORS["bg"], padx=40, pady=30)
        container.pack(fill=tk.BOTH, expand=True)

        card_outer = tk.Frame(container, bg=COLORS["border"], padx=1, pady=1)
        card_outer.pack(fill=tk.BOTH, expand=True)

        self.card = tk.Frame(card_outer, bg=COLORS["card"], padx=28, pady=28)
        self.card.pack(fill=tk.BOTH, expand=True)

        self.title_label = tk.Label(
            self.card,
            text="Sign In",
            bg=COLORS["card"],
            fg=COLORS["primary_dark"],
            font=("Segoe UI", 16, "bold"),
        )
        self.title_label.pack(anchor=tk.W, pady=(0, 6))

        self.subtitle_label = tk.Label(
            self.card,
            text="Enter your credentials to continue",
            bg=COLORS["card"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 10),
        )
        self.subtitle_label.pack(anchor=tk.W, pady=(0, 20))

        form = tk.Frame(self.card, bg=COLORS["card"])
        form.pack(fill=tk.X)

        tk.Label(form, text="Username", bg=COLORS["card"], fg=COLORS["text_muted"], font=("Segoe UI", 9)).pack(
            anchor=tk.W, pady=(0, 4)
        )
        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(form, textvariable=self.username_var, width=32)
        self.username_entry.pack(fill=tk.X, pady=(0, 14))

        self.password_var = tk.StringVar()
        self.password_entry, self.password_toggle = _create_password_field(form, "Password")
        self.password_entry.config(textvariable=self.password_var)

        self.confirm_frame = tk.Frame(form, bg=COLORS["card"])
        self.confirm_var = tk.StringVar()
        self.confirm_entry, self.confirm_toggle = _create_password_field(self.confirm_frame, "Confirm Password")
        self.confirm_entry.config(textvariable=self.confirm_var)

        self.action_button = ttk.Button(
            form,
            text="  Sign In  ",
            style="Primary.TButton",
            command=self.submit,
        )
        self.action_button.pack(fill=tk.X, pady=(8, 16))

        toggle_frame = tk.Frame(self.card, bg=COLORS["card"])
        toggle_frame.pack(fill=tk.X)

        self.toggle_hint = tk.Label(
            toggle_frame,
            text="Don't have an account?",
            bg=COLORS["card"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 9),
        )
        self.toggle_hint.pack(side=tk.LEFT)

        self.toggle_button = tk.Button(
            toggle_frame,
            text="Create one",
            bg=COLORS["card"],
            fg=COLORS["primary"],
            font=("Segoe UI", 9, "underline"),
            bd=0,
            cursor="hand2",
            command=self.toggle_mode,
        )
        self.toggle_button.pack(side=tk.LEFT, padx=(6, 0))

        self.username_entry.focus_set()
        self.root.bind("<Return>", lambda _event: self.submit())

    def _reset_password_visibility(self) -> None:
        self.password_entry.reset_visibility()  # type: ignore[attr-defined]
        self.confirm_entry.reset_visibility()  # type: ignore[attr-defined]

    def toggle_mode(self) -> None:
        if self.mode == "login":
            self.mode = "register"
            self.title_label.config(text="Create Account")
            self.subtitle_label.config(text="Register to start tracking your BMI")
            self.action_button.config(text="  Register  ")
            self.toggle_hint.config(text="Already have an account?")
            self.toggle_button.config(text="Sign in")
            self.confirm_frame.pack(fill=tk.X, before=self.action_button)
        else:
            self.mode = "login"
            self.title_label.config(text="Sign In")
            self.subtitle_label.config(text="Enter your credentials to continue")
            self.action_button.config(text="  Sign In  ")
            self.toggle_hint.config(text="Don't have an account?")
            self.toggle_button.config(text="Create one")
            self.confirm_frame.pack_forget()
            self.confirm_var.set("")

        self._reset_password_visibility()

    def submit(self) -> None:
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if self.mode == "register":
            if password != self.confirm_var.get():
                messagebox.showerror("Registration Failed", "Passwords do not match.")
                return
            try:
                self.auth.register(username, password)
            except ValidationError as exc:
                messagebox.showerror("Registration Failed", str(exc))
                return
            except AuthError as exc:
                messagebox.showerror("Registration Failed", str(exc))
                return
            except AuthStorageError as exc:
                messagebox.showerror("Storage Error", str(exc))
                return

            messagebox.showinfo("Account Created", f"Welcome, {username}! You can now sign in.")
            self.toggle_mode()
            self.password_var.set("")
            return

        try:
            account = self.auth.authenticate(username, password)
        except ValidationError as exc:
            messagebox.showerror("Sign In Failed", str(exc))
            return
        except AuthError as exc:
            messagebox.showerror("Sign In Failed", str(exc))
            return
        except AuthStorageError as exc:
            messagebox.showerror("Storage Error", str(exc))
            return

        self.on_success(account.username)


class BMICalculatorApp:
    """Tkinter GUI for BMI calculation, storage, and visualization."""

    def __init__(self, root: tk.Tk, current_user: str, on_logout: callable) -> None:
        self.root = root
        self.current_user = current_user
        self.on_logout = on_logout
        self.storage = BMIStorage()
        self.root.title(f"BMI Calculator — {current_user}")
        self.root.geometry("960x720")
        self.root.minsize(860, 640)
        self.root.configure(bg=COLORS["bg"])

        self._build_layout()
        self.refresh_history()

    def _card(self, parent: tk.Widget, title: str, *, bg: str = COLORS["card"]) -> ttk.Frame:
        outer = tk.Frame(parent, bg=COLORS["border"], padx=1, pady=1)
        inner = tk.Frame(outer, bg=bg, padx=16, pady=14)
        inner.pack(fill=tk.BOTH, expand=True)

        heading = tk.Label(
            inner,
            text=title,
            bg=bg,
            fg=COLORS["primary_dark"],
            font=("Segoe UI", 11, "bold"),
            anchor=tk.W,
        )
        heading.pack(fill=tk.X, pady=(0, 10))

        content = tk.Frame(inner, bg=bg)
        content.pack(fill=tk.BOTH, expand=True)
        outer._content = content  # type: ignore[attr-defined]
        return outer

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=COLORS["header"], height=88)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_text = tk.Frame(header, bg=COLORS["header"])
        header_text.pack(side=tk.LEFT, padx=24, pady=16)

        tk.Label(
            header_text,
            text="BMI Calculator",
            bg=COLORS["header"],
            fg="#ffffff",
            font=("Segoe UI", 22, "bold"),
            anchor=tk.W,
        ).pack(anchor=tk.W)

        tk.Label(
            header_text,
            text=f"Signed in as {self.current_user}",
            bg=COLORS["header"],
            fg="#ccfbf1",
            font=("Segoe UI", 10),
            anchor=tk.W,
        ).pack(anchor=tk.W, pady=(2, 0))

        ttk.Button(
            header,
            text="Log Out",
            style="Secondary.TButton",
            command=self.logout,
        ).pack(side=tk.RIGHT, padx=24, pady=24)

        main = tk.Frame(self.root, bg=COLORS["bg"], padx=20, pady=16)
        main.pack(fill=tk.BOTH, expand=True)

        input_card = self._card(main, "Your Measurements")
        input_card.pack(fill=tk.X, pady=(0, 12))
        input_frame = input_card._content  # type: ignore[attr-defined]

        for col in range(3):
            input_frame.columnconfigure(col, weight=1 if col in (1, 2) else 0)

        ttk.Label(input_frame, text="Logged in as", style="CardMuted.TLabel").grid(
            row=0, column=0, sticky=tk.W, padx=(0, 8), pady=(0, 4)
        )
        self.username_var = tk.StringVar(value=self.current_user)
        username_display = ttk.Entry(
            input_frame,
            textvariable=self.username_var,
            width=24,
            state="readonly",
        )
        username_display.grid(row=1, column=0, sticky=tk.EW, padx=(0, 16), pady=(0, 12))

        ttk.Label(input_frame, text="Weight (kg)", style="CardMuted.TLabel").grid(
            row=0, column=1, sticky=tk.W, padx=(0, 8), pady=(0, 4)
        )
        self.weight_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.weight_var, width=24).grid(
            row=1, column=1, sticky=tk.EW, padx=(0, 16), pady=(0, 12)
        )

        ttk.Label(input_frame, text="Height (m)", style="CardMuted.TLabel").grid(
            row=0, column=2, sticky=tk.W, padx=(0, 8), pady=(0, 4)
        )
        self.height_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.height_var, width=24).grid(
            row=1, column=2, sticky=tk.EW, pady=(0, 12)
        )

        button_row = tk.Frame(input_frame, bg=COLORS["card"])
        button_row.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(4, 0))
        ttk.Button(button_row, text="  Calculate BMI  ", style="Primary.TButton", command=self.calculate).pack(
            side=tk.LEFT, padx=(0, 10)
        )
        ttk.Button(button_row, text="Save Record", style="Secondary.TButton", command=self.save_record).pack(
            side=tk.LEFT, padx=(0, 10)
        )
        ttk.Button(button_row, text="Refresh History", style="Secondary.TButton", command=self.refresh_history).pack(
            side=tk.LEFT
        )

        result_card = self._card(main, "Result", bg=COLORS["result_bg"])
        result_card.pack(fill=tk.X, pady=(0, 12))
        result_frame = result_card._content  # type: ignore[attr-defined]

        result_inner = tk.Frame(result_frame, bg=COLORS["result_bg"])
        result_inner.pack(fill=tk.X)

        self.bmi_display_var = tk.StringVar(value="—")
        tk.Label(
            result_inner,
            textvariable=self.bmi_display_var,
            bg=COLORS["result_bg"],
            fg=COLORS["primary_dark"],
            font=("Segoe UI", 36, "bold"),
            width=5,
            anchor=tk.E,
        ).pack(side=tk.LEFT, padx=(0, 16))

        result_text_frame = tk.Frame(result_inner, bg=COLORS["result_bg"])
        result_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.category_display_var = tk.StringVar(value="Ready to calculate")
        tk.Label(
            result_text_frame,
            textvariable=self.category_display_var,
            bg=COLORS["result_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
            anchor=tk.W,
        ).pack(anchor=tk.W)

        self.result_var = tk.StringVar(value="Enter weight and height, then click Calculate BMI.")
        tk.Label(
            result_text_frame,
            textvariable=self.result_var,
            bg=COLORS["result_bg"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 10),
            wraplength=680,
            justify=tk.LEFT,
            anchor=tk.W,
        ).pack(anchor=tk.W, pady=(4, 0))

        stats_card = self._card(main, "Statistics", bg=COLORS["stats_bg"])
        stats_card.pack(fill=tk.X, pady=(0, 12))
        stats_frame = stats_card._content  # type: ignore[attr-defined]

        self.stats_var = tk.StringVar(value="Your statistics will appear here after saving records.")
        tk.Label(
            stats_frame,
            textvariable=self.stats_var,
            bg=COLORS["stats_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 10),
            wraplength=880,
            justify=tk.LEFT,
            anchor=tk.W,
        ).pack(anchor=tk.W)

        content = ttk.Panedwindow(main, orient=tk.HORIZONTAL)
        content.pack(fill=tk.BOTH, expand=True)

        history_card = self._card(content, "History")
        content.add(history_card, weight=1)
        history_frame = history_card._content  # type: ignore[attr-defined]

        tree_container = tk.Frame(history_frame, bg=COLORS["card"])
        tree_container.pack(fill=tk.BOTH, expand=True)

        columns = ("timestamp", "weight", "height", "bmi", "category")
        self.history_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=10)
        self.history_tree.heading("timestamp", text="Date")
        self.history_tree.heading("weight", text="Weight (kg)")
        self.history_tree.heading("height", text="Height (m)")
        self.history_tree.heading("bmi", text="BMI")
        self.history_tree.heading("category", text="Category")
        self.history_tree.column("timestamp", width=170)
        self.history_tree.column("weight", width=90, anchor=tk.CENTER)
        self.history_tree.column("height", width=90, anchor=tk.CENTER)
        self.history_tree.column("bmi", width=70, anchor=tk.CENTER)
        self.history_tree.column("category", width=120, anchor=tk.CENTER)
        self.history_tree.tag_configure("odd", background=COLORS["row_odd"])
        self.history_tree.tag_configure("even", background=COLORS["row_even"])

        scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        chart_card = self._card(content, "BMI Trend")
        content.add(chart_card, weight=1)
        chart_frame = chart_card._content  # type: ignore[attr-defined]

        self.figure = Figure(figsize=(4.5, 3.5), dpi=100, facecolor=COLORS["card"])
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self._draw_empty_chart()

        footer = tk.Label(
            main,
            text="Tip: Save records after each calculation to build your BMI trend over time.",
            bg=COLORS["bg"],
            fg=COLORS["text_muted"],
            font=("Segoe UI", 9, "italic"),
            anchor=tk.W,
        )
        footer.pack(fill=tk.X, pady=(10, 0))

        self.last_result: dict[str, float | str] | None = None

    def logout(self) -> None:
        if messagebox.askyesno("Log Out", "Are you sure you want to log out?"):
            self.on_logout()

    def _style_chart_axes(self) -> None:
        self.ax.set_facecolor(COLORS["card"])
        self.ax.tick_params(colors=COLORS["text_muted"], labelsize=9)
        self.ax.title.set_color(COLORS["text"])
        self.ax.xaxis.label.set_color(COLORS["text_muted"])
        self.ax.yaxis.label.set_color(COLORS["text_muted"])
        for spine in self.ax.spines.values():
            spine.set_color(COLORS["border"])

    def _draw_empty_chart(self) -> None:
        self.ax.clear()
        self.ax.set_title("BMI Over Time", fontsize=11, fontweight="bold", pad=12)
        self.ax.set_xlabel("Reading")
        self.ax.set_ylabel("BMI")
        self._style_chart_axes()
        self.ax.text(
            0.5,
            0.5,
            "No data to display",
            ha="center",
            va="center",
            transform=self.ax.transAxes,
            color=COLORS["text_muted"],
            fontsize=10,
        )
        self.figure.tight_layout(pad=1.5)
        self.canvas.draw_idle()

    def calculate(self) -> None:
        try:
            weight = float(self.weight_var.get().strip())
            height = float(self.height_var.get().strip())
            bmi = calculate_bmi(weight, height)
            category = categorize_bmi(bmi)
        except ValueError:
            messagebox.showerror("Invalid Input", "Weight and height must be valid numbers.")
            return
        except ValidationError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        self.last_result = {
            "weight_kg": weight,
            "height_m": height,
            "bmi": bmi,
            "category": category.name,
        }
        self.bmi_display_var.set(str(bmi))
        self.category_display_var.set(category.name)
        self.result_var.set(category.description)

    def save_record(self) -> None:
        if self.last_result is None:
            messagebox.showinfo("Save Record", "Calculate BMI before saving a record.")
            return

        try:
            self.storage.add_record(
                username=self.current_user,
                weight_kg=float(self.last_result["weight_kg"]),
                height_m=float(self.last_result["height_m"]),
                bmi=float(self.last_result["bmi"]),
                category=str(self.last_result["category"]),
                authenticated_user=self.current_user,
            )
        except AccessDeniedError as exc:
            messagebox.showerror("Access Denied", str(exc))
            return
        except ValidationError as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return
        except StorageError as exc:
            messagebox.showerror("Storage Error", str(exc))
            return

        messagebox.showinfo("Saved", "Your BMI record has been saved.")
        self.refresh_history()

    def refresh_history(self) -> None:
        try:
            records = self.storage.get_user_records(
                self.current_user,
                authenticated_user=self.current_user,
            )
            stats = self.storage.get_statistics(
                self.current_user,
                authenticated_user=self.current_user,
            )
        except AccessDeniedError as exc:
            messagebox.showerror("Access Denied", str(exc))
            return
        except StorageError as exc:
            messagebox.showerror("Storage Error", str(exc))
            return

        self._populate_history_table(records)
        self._update_statistics(stats)
        self._draw_trend_chart(records)

    def _clear_history_table(self) -> None:
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

    def _populate_history_table(self, records: list) -> None:
        self._clear_history_table()
        for index, record in enumerate(records):
            try:
                dt = datetime.fromisoformat(record.timestamp.replace("Z", "+00:00"))
                display_time = dt.strftime("%Y-%m-%d %H:%M")
            except ValueError:
                display_time = record.timestamp

            tag = "odd" if index % 2 else "even"
            self.history_tree.insert(
                "",
                tk.END,
                values=(
                    display_time,
                    record.weight_kg,
                    record.height_m,
                    record.bmi,
                    record.category,
                ),
                tags=(tag,),
            )

    def _update_statistics(self, stats: dict) -> None:
        if stats["count"] == 0:
            self.stats_var.set("No saved records yet. Calculate and save your first BMI reading.")
            return

        change_text = "N/A"
        if stats["change"] is not None:
            direction = "increased" if stats["change"] > 0 else "decreased" if stats["change"] < 0 else "unchanged"
            change_text = f"{abs(stats['change'])} ({direction} since first record)"

        self.stats_var.set(
            f"Records: {stats['count']}  |  "
            f"Latest BMI: {stats['latest_bmi']}  |  Average: {stats['average_bmi']}  |  "
            f"Min: {stats['min_bmi']}  |  Max: {stats['max_bmi']}  |  Change: {change_text}"
        )

    def _draw_trend_chart(self, records: list) -> None:
        self.ax.clear()
        self.ax.set_title("BMI Over Time", fontsize=11, fontweight="bold", pad=12)
        self.ax.set_xlabel("Reading")
        self.ax.set_ylabel("BMI")
        self._style_chart_axes()

        if not records:
            self.ax.text(
                0.5,
                0.5,
                "No data to display",
                ha="center",
                va="center",
                transform=self.ax.transAxes,
                color=COLORS["text_muted"],
                fontsize=10,
            )
            self.figure.tight_layout(pad=1.5)
            self.canvas.draw_idle()
            return

        bmi_values = [record.bmi for record in records]
        x_values = list(range(1, len(bmi_values) + 1))
        self.ax.plot(
            x_values,
            bmi_values,
            marker="o",
            color=COLORS["primary"],
            linewidth=2.5,
            markersize=7,
            markerfacecolor="#ffffff",
            markeredgewidth=2,
            markeredgecolor=COLORS["primary"],
        )
        self.ax.axhline(18.5, color="#16a34a", linestyle="--", linewidth=1.2, label="Normal (18.5)", alpha=0.85)
        self.ax.axhline(25.0, color="#ca8a04", linestyle="--", linewidth=1.2, label="Overweight (25.0)", alpha=0.85)
        self.ax.axhline(30.0, color="#dc2626", linestyle="--", linewidth=1.2, label="Obese (30.0)", alpha=0.85)
        self.ax.legend(loc="best", fontsize=8, framealpha=0.9, edgecolor=COLORS["border"])
        self.ax.grid(True, alpha=0.25, color=COLORS["border"])
        self.figure.tight_layout(pad=1.5)
        self.canvas.draw_idle()


def run_gui() -> None:
    root = tk.Tk()
    setup_styles()
    auth = AuthStorage()

    def clear_root() -> None:
        for widget in root.winfo_children():
            widget.destroy()
        root.unbind("<Return>")

    def show_login() -> None:
        clear_root()
        AuthScreen(root, auth, on_success=show_app)

    def show_app(username: str) -> None:
        clear_root()
        BMICalculatorApp(root, current_user=username, on_logout=show_login)

    show_login()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
