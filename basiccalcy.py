import ast
import math
import tkinter as tk
from tkinter import messagebox

# --- Safe expression evaluator ---
ALLOWED_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Mod: lambda a, b: a % b,
    ast.Pow: lambda a, b: a ** b,
    ast.FloorDiv: lambda a, b: a // b,
}

ALLOWED_UNARYOPS = {
    ast.UAdd: lambda a: +a,
    ast.USub: lambda a: -a,
}

def safe_eval(expr: str):
    expr = expr.replace("^", "**")
    node = ast.parse(expr, mode='eval')
    def _eval(n):
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.BinOp):
            return ALLOWED_BINOPS[type(n.op)](_eval(n.left), _eval(n.right))
        if isinstance(n, ast.UnaryOp):
            return ALLOWED_UNARYOPS[type(n.op)](_eval(n.operand))
        raise ValueError("Unsupported expression")
    return _eval(node)

# --- GUI Calculator ---
class Calculator:
    def __init__(self, master):
        self.master = master
        master.title("Python GUI Calculator")
        master.config(bg="#222831")  # dark background
        master.resizable(False, False)
        self.memory = 0.0

        # --- Entry/Display ---
        self.display = tk.Entry(master, font=("Segoe UI", 22, "bold"), bd=0, bg="#393E46",
                                fg="white", insertbackground="white", justify="right")
        self.display.grid(row=0, column=0, columnspan=5, padx=10, pady=12, ipady=15, sticky="we")
        self.display.insert(0, "0")

        # --- Button Layout ---
        btn_texts = [
            ("MC", "MR", "M+", "M-","⌫"),
            ("7","8","9","/","√"),
            ("4","5","6","*","^"),
            ("1","2","3","-","n!"),
            ("0",".","C","+","="),
        ]

        for r, row in enumerate(btn_texts, start=1):
            for c, txt in enumerate(row):
                action = lambda t=txt: self.on_button(t)
                # default style
                color = "#00ADB5" if txt in ["+","-","*","/","="] else "#EEEEEE"
                fgcol = "white" if txt in ["+","-","*","/","="] else "black"
                b = tk.Button(master, text=txt, width=6, height=2, font=("Segoe UI", 14, "bold"),
                              bg=color, fg=fgcol, bd=0, relief="flat", activebackground="#393E46",
                              activeforeground="white", command=action)
                b.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                self.add_hover(b, color)

        # expand grid
        for i in range(5):
            master.grid_columnconfigure(i, weight=1)

        # keyboard bindings
        master.bind("<Return>", lambda e: self.calculate())
        master.bind("<BackSpace>", lambda e: self.backspace())
        master.bind("<Escape>", lambda e: self.clear())

    def add_hover(self, widget, base_color):
        def on_enter(e):
            widget["bg"] = "#FF5722" if widget["text"] == "=" else "#AAAAAA"
        def on_leave(e):
            widget["bg"] = base_color
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    # --- Button Handlers ---
    def on_button(self, char):
        if char == "C": self.clear()
        elif char == "⌫": self.backspace()
        elif char == "=": self.calculate()
        elif char == "MC": self.memory = 0.0; messagebox.showinfo("Memory", "Memory cleared")
        elif char == "MR": self.display_value(self.memory)
        elif char == "M+": self.memory += self.get_value()
        elif char == "M-": self.memory -= self.get_value()
        elif char == "√": self.do_sqrt()
        elif char == "n!": self.do_fact()
        else:
            cur = self.display.get()
            if cur == "0": cur = ""
            self.display.delete(0, tk.END)
            self.display.insert(0, cur + char)

    def clear(self):
        self.display.delete(0, tk.END); self.display.insert(0, "0")

    def backspace(self):
        cur = self.display.get()
        self.display.delete(0, tk.END)
        self.display.insert(0, cur[:-1] if len(cur) > 1 else "0")

    def calculate(self):
        try:
            val = safe_eval(self.display.get())
            self.display_value(val)
        except Exception:
            messagebox.showerror("Error", "Invalid expression")

    def do_sqrt(self):
        val = self.get_value()
        if val < 0:
            messagebox.showerror("Error", "Square root of negative not allowed")
        else:
            self.display_value(math.sqrt(val))

    def do_fact(self):
        val = self.get_value()
        if val < 0 or not float(val).is_integer():
            messagebox.showerror("Error", "Factorial requires a positive integer")
        elif val > 2000:
            messagebox.showerror("Error", "Too large number for factorial")
        else:
            self.display_value(math.factorial(int(val)))

    def get_value(self):
        try:
            return float(safe_eval(self.display.get()))
        except:
            return 0.0

    def display_value(self, value):
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        self.display.delete(0, tk.END)
        self.display.insert(0, str(value))

if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()
