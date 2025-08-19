import io
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional
from contextlib import redirect_stdout

from .quine_mccluskey import QuineMcCluskey, Implicant


def parse_int_list(text: str) -> List[int]:
    if not text.strip():
        return []
    parts = [p.strip() for p in text.replace(",", " ").split() if p.strip()]
    values: List[int] = []
    for p in parts:
        try:
            values.append(int(p))
        except ValueError:
            raise ValueError(f"Giá trị không hợp lệ trong danh sách: '{p}'")
    return values


def parse_var_names(text: str) -> Optional[List[str]]:
    names = [n.strip() for n in text.split(",") if n.strip()]
    return names if names else None


class QuineMcCluskeyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Quine–McCluskey (SOP) – GUI")
        self.geometry("820x560")
        self.minsize(720, 480)
        self._build_ui()

    def _build_ui(self) -> None:
        root = ttk.Frame(self)
        root.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Input form
        form = ttk.Frame(root)
        form.pack(fill=tk.X, pady=(0, 8))

        # Row 1: minterms, don't cares
        ttk.Label(form, text="Minterms").grid(row=0, column=0, sticky=tk.W, padx=(0, 6), pady=4)
        self.minterms_entry = ttk.Entry(form)
        self.minterms_entry.grid(row=0, column=1, sticky=tk.EW, padx=(0, 16), pady=4)
        self.minterms_entry.insert(0, "0 1 2 5 6 7")

        ttk.Label(form, text="Don't cares").grid(row=0, column=2, sticky=tk.W, padx=(0, 6), pady=4)
        self.dont_entry = ttk.Entry(form)
        self.dont_entry.grid(row=0, column=3, sticky=tk.EW, pady=4)

        # Row 2: num vars, var names, show steps
        ttk.Label(form, text="Số biến (-n)").grid(row=1, column=0, sticky=tk.W, padx=(0, 6), pady=4)
        self.num_vars_entry = ttk.Entry(form, width=8)
        self.num_vars_entry.grid(row=1, column=1, sticky=tk.W, padx=(0, 16), pady=4)

        ttk.Label(form, text="Tên biến (A,B,C)").grid(row=1, column=2, sticky=tk.W, padx=(0, 6), pady=4)
        self.vars_entry = ttk.Entry(form)
        self.vars_entry.grid(row=1, column=3, sticky=tk.EW, pady=4)
        self.vars_entry.insert(0, "A,B,C")

        self.show_steps_var = tk.BooleanVar(value=False)
        self.show_steps_chk = ttk.Checkbutton(form, text="Hiện bước (Petrick/PI)", variable=self.show_steps_var)
        self.show_steps_chk.grid(row=1, column=4, sticky=tk.W, padx=(16, 0))

        for col in (1, 3):
            form.columnconfigure(col, weight=1)

        # Actions
        btns = ttk.Frame(root)
        btns.pack(fill=tk.X, pady=(0, 8))
        self.run_btn = ttk.Button(btns, text="Tối thiểu hóa", command=self.on_run)
        self.run_btn.pack(side=tk.LEFT)

        # Output notebook
        self.nb = ttk.Notebook(root)
        self.nb.pack(fill=tk.BOTH, expand=True)

        self.result_text = tk.Text(self.nb, wrap=tk.NONE, height=18)
        self.result_text.configure(state=tk.DISABLED)
        self.nb.add(self.result_text, text="Kết quả")

        self.steps_text = tk.Text(self.nb, wrap=tk.NONE, height=18)
        self.steps_text.configure(state=tk.DISABLED)
        self.nb.add(self.steps_text, text="Bước thực hiện")

        # Footer
        footer = ttk.Frame(root)
        footer.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(footer, text="Lưu ý: tên biến theo thứ tự từ bit cao đến thấp (MSB→LSB)").pack(side=tk.LEFT)

        # Bind Enter to run
        self.bind("<Return>", lambda _e: self.on_run())

    def _set_text(self, widget: tk.Text, content: str) -> None:
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, content)
        widget.configure(state=tk.DISABLED)

    def on_run(self) -> None:
        try:
            minterms = parse_int_list(self.minterms_entry.get())
            dont_cares = parse_int_list(self.dont_entry.get())
            num_vars_text = self.num_vars_entry.get().strip()
            num_vars = int(num_vars_text) if num_vars_text else None
            var_names = parse_var_names(self.vars_entry.get())

            qm = QuineMcCluskey(show_steps=self.show_steps_var.get())

            # Capture steps if requested
            steps_buf = io.StringIO()
            if self.show_steps_var.get():
                with redirect_stdout(steps_buf):
                    essential, additional = qm.minimize(minterms, num_vars, dont_cares)
            else:
                essential, additional = qm.minimize(minterms, num_vars, dont_cares)

            # Determine number of variables for formatting
            if num_vars is not None:
                final_n = num_vars
            else:
                all_terms = minterms + dont_cares
                max_term = max(all_terms) if all_terms else 0
                final_n = max(1, max_term.bit_length())

            expr = qm.format_sop([*essential, *additional], final_n, var_names)

            result_lines: List[str] = []
            result_lines.append("Minimal SOP / Biểu thức tổng tối thiểu:")
            result_lines.append(expr)
            result_lines.append("")
            result_lines.append("Essential prime implicants (PI thiết yếu):")
            if essential:
                for imp in essential:
                    result_lines.append(f"  {imp}")
            else:
                result_lines.append("  (không có / none)")
            if additional:
                result_lines.append("")
                result_lines.append("Additional implicants (qua Petrick) / PI bổ sung:")
                for imp in additional:
                    result_lines.append(f"  {imp}")

            self._set_text(self.result_text, "\n".join(result_lines))

            if self.show_steps_var.get():
                self._set_text(self.steps_text, steps_buf.getvalue())
                self.nb.select(self.result_text)
            else:
                self._set_text(self.steps_text, "(Bật 'Hiện bước' để xem chi tiết)")
                self.nb.select(self.result_text)

        except Exception as exc:
            messagebox.showerror("Lỗi", str(exc))


def main() -> None:
    app = QuineMcCluskeyApp()
    app.mainloop()


if __name__ == "__main__":
    main()

