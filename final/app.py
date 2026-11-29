import os
import sys
import tempfile
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from src.closest_pair import closest
from src.generate_inputs import generate_closest_pair_file, generate_integer_mult_file
from src.int_mul import karatsuba

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

# inputs/ (with closest_pair/ and integer_mult/) next to this script,
# so it is found no matter which directory the program is launched from
INPUTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")
PREVIEW_MAX_LINES = 150
PREVIEW_MAX_CHARS = 6000
BG, CARD = "#1e293b", "#273549"


class AlgorithmRunnerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DAA project")
        self.minsize(680, 300)
        self.configure(bg=BG)

        self.algo_var = tk.StringVar(value="closest_pair")
        self.preset_var = tk.StringVar()
        self.rand_size_var = tk.StringVar(value="150")
        self.source_label_var = tk.StringVar(value="No input loaded yet.")
        self.current_raw_text = ""

        self._setup_styles()
        self._build_ui()
        self._on_algorithm_change()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        for name, bg in (("Main.TFrame", BG), ("Card.TFrame", CARD)):
            style.configure(name, background=bg)

        labels = {
            "Title.TLabel": (BG, "#f8fafc", ("Segoe UI", 15, "bold")),
            "Step.TLabel": (CARD, "#38bdf8", ("Segoe UI", 10, "bold")),
            "Card.TLabel": (CARD, "#e2e8f0", ("Segoe UI", 10)),
            "Muted.TLabel": (CARD, "#94a3b8", ("Segoe UI", 9)),
            "TRadiobutton": (CARD, "#f8fafc", ("Segoe UI", 10)),
        }
        for name, (bg, fg, font) in labels.items():
            style.configure(name, background=bg, foreground=fg, font=font)
        style.map("TRadiobutton", background=[("active", CARD)])

        buttons = {
            "Action.TButton": ("#334155", "#f8fafc", ("Segoe UI", 9, "bold"), (10, 5), "#475569"),
            "Run.TButton": ("#0284c7", "#ffffff", ("Segoe UI", 11, "bold"), (18, 8), "#0369a1"),
        }
        for name, (bg, fg, font, pad, hover) in buttons.items():
            style.configure(name, background=bg, foreground=fg, font=font, padding=pad)
            style.map(name, background=[("active", hover)])

    @staticmethod
    def _frame(parent, style="Card.TFrame", **pack):
        frame = ttk.Frame(parent, style=style)
        frame.pack(**pack)
        return frame

    def _card(self, parent, title, title_pady=(8, 4), **pack):
        card = self._frame(parent, **{"fill": "x", "pady": 5, **pack})
        ttk.Label(card, text=title, style="Step.TLabel").pack(anchor="w", padx=12, pady=title_pady)
        return card

    @staticmethod
    def _scrolled_text(parent, height, fg, size, wrap, hscroll=False):
        text = tk.Text(
            parent, height=height, bg="#0f172a", fg=fg, font=("Consolas", size),
            wrap=wrap, relief="flat", padx=8, pady=6, state="disabled",
        )
        vbar = ttk.Scrollbar(parent, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=vbar.set)
        text.grid(row=0, column=0, sticky="nsew")
        vbar.grid(row=0, column=1, sticky="ns")
        if hscroll:
            hbar = ttk.Scrollbar(parent, orient="horizontal", command=text.xview)
            text.configure(xscrollcommand=hbar.set)
            hbar.grid(row=1, column=0, sticky="ew")
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        return text

    @staticmethod
    def _write(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    def _build_ui(self):
        main = ttk.Frame(self, style="Main.TFrame")
        main.pack(fill="both", expand=True, padx=18, pady=14)

        ttk.Label(
            main, text="Divide & Conquer Algorithm Runner", style="Title.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        # --- STEP 1: SELECT ALGORITHM ---
        step1 = self._card(main, "1. Select Algorithm")
        radio_row = self._frame(step1, fill="x", padx=12, pady=(0, 10))
        for text, value, padx in (
            ("Closest Pair of Points", "closest_pair", (0, 24)),
            ("Karatsuba Integer Multiplication", "integer_mult", 0),
        ):
            ttk.Radiobutton(
                radio_row, text=text, variable=self.algo_var, value=value,
                command=self._on_algorithm_change,
            ).pack(side="left", padx=padx)

        # --- STEP 2: CHOOSE OR GENERATE INPUT ---
        step2 = self._card(main, "2. Select or Generate Input", title_pady=(8, 6))

        row_preset = self._frame(step2, fill="x", padx=12, pady=3)
        ttk.Label(
            row_preset, text="From inputs/ folder:", style="Card.TLabel", width=18
        ).pack(side="left")
        self.preset_combo = ttk.Combobox(
            row_preset, textvariable=self.preset_var, state="readonly", width=28
        )
        self.preset_combo.pack(side="left", padx=(0, 8))
        self.preset_combo.bind("<<ComboboxSelected>>", lambda _e: self._load_selected_preset())
        ttk.Button(
            row_preset, text="Browse Own File...", style="Action.TButton",
            command=self._browse_own_file,
        ).pack(side="left")

        row_rand = self._frame(step2, fill="x", padx=12, pady=(4, 10))
        ttk.Label(
            row_rand, text="Random testcase size:", style="Card.TLabel", width=18
        ).pack(side="left")
        ttk.Entry(row_rand, textvariable=self.rand_size_var, width=10).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(
            row_rand, text="Generate Random Testcase", style="Action.TButton",
            command=self._generate_random_testcase,
        ).pack(side="left")

        # --- STEP 3: SCROLLABLE FILE PREVIEW (SIZE-LIMITED) ---
        step3 = self._frame(main, fill="x", pady=5)
        preview_hdr = self._frame(step3, fill="x", padx=12, pady=(8, 4))
        ttk.Label(preview_hdr, text="3. Input Preview", style="Step.TLabel").pack(
            side="left"
        )
        ttk.Label(
            preview_hdr, textvariable=self.source_label_var, style="Muted.TLabel"
        ).pack(side="right")
        preview_box = self._frame(step3, fill="x", padx=12, pady=(0, 10))
        self.preview_text = self._scrolled_text(
            preview_box, 8, "#e2e8f0", 9, "none", hscroll=True
        )

        # --- STEP 4: RUN & ANSWER ---
        run_row = self._frame(main, style="Main.TFrame", fill="x", pady=6)
        ttk.Button(
            run_row, text="⟳  Refresh", style="Run.TButton",
            command=self._reset_all,
        ).pack(side="left")
        ttk.Button(
            run_row, text="▶  Run Algorithm", style="Run.TButton",
            command=self._run_algorithm,
        ).pack(side="left", padx=(10, 0))

        self._output_pack = dict(fill="both", expand=True, pady=(4, 0))
        self.output_card = self._card(main, "4. Answer / Output", **self._output_pack)
        out_box = self._frame(self.output_card, fill="both", expand=True, padx=12, pady=(0, 12))
        self.output_text = self._scrolled_text(out_box, 7, "#34d399", 10, "char")
        self.output_card.pack_forget()  # hidden until Run is pressed

    def _list_presets(self):
        folder = os.path.join(INPUTS_DIR, self.algo_var.get())
        names = os.listdir(folder) if os.path.isdir(folder) else []
        return sorted(f for f in names if f.endswith(".txt"))

    def _show_output(self, text):
        self._write(self.output_text, text)
        self.output_card.pack(**self._output_pack)
        self.geometry("")  # re-fit window to content

    def _hide_output(self):
        self._write(self.output_text, "")
        self.output_card.pack_forget()
        self.geometry("")  # re-fit window to content

    def _reset_all(self):
        """Re-scan inputs/, then clear the loaded input, preview and output."""
        self.preset_combo["values"] = self._list_presets()
        self.preset_var.set("")
        self.current_raw_text = ""
        self.source_label_var.set("No input loaded yet.")
        self._set_preview("")
        self._hide_output()

    def _on_algorithm_change(self):
        files = self._list_presets()
        self.preset_combo["values"] = files
        self.current_raw_text = ""
        self._hide_output()

        if files:
            self.preset_var.set(files[0])
            self._load_selected_preset()
        else:
            self.preset_var.set("")
            self.source_label_var.set("No preset files found in inputs/")
            self._set_preview("")

    def _load_selected_preset(self):
        filename = self.preset_var.get()
        if filename:
            self._load_file(os.path.join(INPUTS_DIR, self.algo_var.get(), filename))

    def _browse_own_file(self):
        default_dir = os.path.join(INPUTS_DIR, self.algo_var.get())
        path = filedialog.askopenfilename(
            title="Select Input File",
            initialdir=default_dir if os.path.isdir(default_dir) else os.getcwd(),
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if path:
            self.preset_var.set("")
            self._load_file(path)

    def _load_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as exc:
            messagebox.showerror("File Error", f"Could not read file:\n{exc}")
            return
        self._show_input(content, f"File: {os.path.basename(path)}")

    def _generate_random_testcase(self):
        try:
            size = int(self.rand_size_var.get().strip())
            if size < 2:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Size", "Enter an integer size >= 2 (e.g. 150).")
            return

        fd, tmp_path = tempfile.mkstemp(prefix="testcase_", suffix=".txt")
        os.close(fd)
        is_closest = self.algo_var.get() == "closest_pair"
        generate = generate_closest_pair_file if is_closest else generate_integer_mult_file
        try:
            generate(tmp_path, size)
            with open(tmp_path, "r", encoding="utf-8") as f:
                content = f.read()
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        self.preset_var.set("")
        self._show_input(content, f"Random Testcase (size = {size})")

    def _show_input(self, content, source_label):
        self.current_raw_text = content
        self.source_label_var.set(source_label)
        self._set_preview(content)
        self._hide_output()

    def _set_preview(self, text):
        lines = text.splitlines()
        truncated = len(lines) > PREVIEW_MAX_LINES
        display_text = "\n".join(lines[:PREVIEW_MAX_LINES]) if truncated else text

        if len(display_text) > PREVIEW_MAX_CHARS:
            display_text = display_text[:PREVIEW_MAX_CHARS]
            truncated = True

        if truncated:
            display_text += (
                f"\n\n... [Preview capped at {PREVIEW_MAX_LINES} lines / "
                f"{PREVIEW_MAX_CHARS} chars — full input ({len(lines)} lines) will run] ..."
            )
        self._write(self.preview_text, display_text)

    def _run_algorithm(self):
        if not self.current_raw_text.strip():
            messagebox.showwarning("No Input", "Select a file or generate a testcase first.")
            return
        try:
            is_closest = self.algo_var.get() == "closest_pair"
            self._show_output(
                self._run_closest_pair() if is_closest else self._run_karatsuba()
            )
        except Exception as exc:
            messagebox.showerror("Execution Error", f"Error running algorithm:\n{exc}")

    def _run_closest_pair(self):
        lines = [ln.strip() for ln in self.current_raw_text.splitlines() if ln.strip()]
        coord_lines = lines[1:] if len(lines[0].split()) == 1 else lines
        points = [tuple(map(float, ln.split())) for ln in coord_lines]
        if len(points) < 2:
            raise ValueError("Input must contain at least 2 points.")

        t0 = time.perf_counter()
        min_dist, best_pair = closest(points)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        p1, p2 = best_pair
        return (
            f"Points Evaluated : {len(points)}\n"
            f"Closest Pair     : ({p1[0]:g}, {p1[1]:g}) and ({p2[0]:g}, {p2[1]:g})\n"
            f"Minimum Distance : {min_dist:.6f}\n"
            f"Time Taken       : {elapsed_ms:.3f} ms"
        )

    def _run_karatsuba(self):
        numbers = [
            int(tok)
            for ln in self.current_raw_text.splitlines()
            if ln.strip()
            for tok in ln.split()
        ]
        if len(numbers) != 2:
            raise ValueError(f"Expected 2 integers, found {len(numbers)}.")

        x, y = numbers
        t0 = time.perf_counter()
        product = karatsuba(x, y)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        prod_str = str(product)
        return (
            f"Input Digits : {len(str(x))} digits × {len(str(y))} digits\n"
            f"Result Digits: {len(prod_str)} digits\n"
            f"Time Taken   : {elapsed_ms:.3f} ms\n"
            f"Answer       :\n{prod_str}"
        )


if __name__ == "__main__":
    app = AlgorithmRunnerApp()
    app.mainloop()