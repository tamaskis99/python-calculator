import math
import types
import tkinter as tk
from tkinter import messagebox

def szamologep():

    class SciCalc:
        def __init__(self, root):
            self.root = root
            self.root.title("Tudományos számológép")
            self.mode = "DEG"

            self.entry = tk.Entry(root, width=28, font=("Times New Roman", 25),
                                  borderwidth=5, relief="ridge", justify="right")
            self.entry.grid(row=0, column=0, columnspan=8, padx=8, pady=8, ipady=6)

            self.status = tk.Label(root, text=f"Mód: {self.mode}", anchor="e")
            self.status.grid(row=1, column=0, columnspan=8, sticky="we", padx=8)

            buttons = [
                (2,0,"(", lambda: self.put("(")),
                (2,1,")", lambda: self.put(")")),
                (2,2,"⌫", self.backspace),
                (2,3,"C", self.clear),
                (2,4,"DEG/RAD", self.toggle_mode),
                (2,5,"π", lambda: self.put("pi")),
                (2,6,"e", lambda: self.put("e")),
                (2,7,"1/x", self.reciprocal),

                (3,0,"sin", lambda: self.func("sin(")),
                (3,1,"cos", lambda: self.func("cos(")),
                (3,2,"tan", lambda: self.func("tan(")),
                (3,3,"√",  lambda: self.func("sqrt(")),
                (3,4,"x²", self.square),
                (3,5,"xʸ", lambda: self.put("^")),
                (3,6,"ln", lambda: self.func("ln(")),
                (3,7,"log", lambda: self.func("log(")),

                (4,0,"7", lambda: self.put("7")),
                (4,1,"8", lambda: self.put("8")),
                (4,2,"9", lambda: self.put("9")),
                (4,3,"/", lambda: self.put("/")),
                (4,4,"%", self.percent),
                (4,5,"!", lambda: self.put("!")),
                (4,6,"±", self.negate),
                (4,7,"^", lambda: self.put("^")),

                (5,0,"4", lambda: self.put("4")),
                (5,1,"5", lambda: self.put("5")),
                (5,2,"6", lambda: self.put("6")),
                (5,3,"*", lambda: self.put("*")),

                (6,0,"1", lambda: self.put("1")),
                (6,1,"2", lambda: self.put("2")),
                (6,2,"3", lambda: self.put("3")),
                (6,3,"-", lambda: self.put("-")),

                (7,0,"0", lambda: self.put("0")),
                (7,1,".", lambda: self.put(".")),
                (7,2,"=", self.equals),
                (7,3,"+", lambda: self.put("+")),
            ]

            for r,c,t,cmd in buttons:
                b = tk.Button(root, text=t, width=8, height=2, font=("Times New Roman", 20),
                              command=cmd)
                b.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            for i in range(8):
                root.grid_columnconfigure(i, weight=1)
            for i in range(2, 8):
                root.grid_rowconfigure(i, weight=1)

            root.bind("<Return>", lambda e: self.equals())
            root.bind("<BackSpace>", lambda e: self.backspace())

        def put(self, s): self.entry.insert(tk.END, s)
        def func(self, f_with_paren): self.put(f_with_paren)
        def clear(self): self.entry.delete(0, tk.END)

        def backspace(self):
            cur = self.entry.get()
            if cur:
                self.entry.delete(len(cur)-1, tk.END)

        def negate(self):
            txt = self.entry.get()
            if not txt:
                self.put("-"); return
            try:
                val = float(txt)
                self.entry.delete(0, tk.END)
                self.entry.insert(tk.END, str(-val))
            except:
                self.entry.delete(0, tk.END)
                self.entry.insert(tk.END, f"-({txt})")

        def reciprocal(self):
            txt = self.entry.get() or "0"
            self.entry.delete(0, tk.END)
            self.entry.insert(tk.END, f"1/({txt})")

        def square(self):
            txt = self.entry.get() or "0"
            self.entry.delete(0, tk.END)
            self.entry.insert(tk.END, f"({txt})^2")

        def percent(self):
            # egyszerű értelmezés: osztás 100-zal
            self.put("/100")

        def toggle_mode(self):
            self.mode = "RAD" if self.mode == "DEG" else "DEG"
            self.status.config(text=f"Mód: {self.mode}")

        def _rewrite_factorial(self, expr: str) -> str:
            # cseréljünk minden x! alakot factorial(x)-re (jobb-biztos megoldás)
            i = 0
            while i < len(expr):
                if expr[i] == "!":
                    # bal operandus keresése
                    j = i - 1
                    if j < 0:
                        raise ValueError("Hibás faktoriális jelölés")
                    if expr[j].isdigit() or expr[j] == ")":
                        depth = 0
                        start = j
                        while start >= 0:
                            ch = expr[start]
                            if ch == ")": depth += 1
                            elif ch == "(":
                                depth -= 1
                                if depth < 0: break
                            elif not (ch.isdigit() or ch == ".") and depth == 0:
                                break
                            start -= 1
                        start += 1
                        inner = expr[start:i]
                        expr = expr[:start] + f"factorial({inner})" + expr[i+1:]
                        i = start + len(f"factorial({inner})") - 1
                    else:
                        raise ValueError("Hibás faktoriális jelölés")
                i += 1
            return expr

        # Biztonságos kiértékelés
        def safe_eval(self, expr):
            # Normalizálás
            expr = expr.strip()
            expr = expr.replace("^", "**").replace("√", "sqrt")
            expr = self._rewrite_factorial(expr)
            # Engedélyezett környezet
            if self.mode == "DEG":
                sin = lambda x: math.sin(math.radians(x))
                cos = lambda x: math.cos(math.radians(x))
                tan = lambda x: math.tan(math.radians(x))
            else:
                sin, cos, tan = math.sin, math.cos, math.tan

            sqrt = math.sqrt
            log10 = math.log10
            ln = math.log
            pi = math.pi
            e = math.e
            floor = math.floor
            ceil = math.ceil
            factorial = lambda x: math.factorial(int(x))

            # Lehetővé tesszük a "math." előtagot is, de csak a biztonságos függvényekre
            math_ns = types.SimpleNamespace(
                sin=sin, cos=cos, tan=tan,
                sqrt=sqrt, log=ln, log10=log10,
                pi=pi, e=e, floor=floor, ceil=ceil, factorial=factorial
            )

            env = {
                # „sima” nevek
                "sin": sin, "cos": cos, "tan": tan,
                "sqrt": sqrt, "log": log10,  # „log” gomb = log10
                "ln": ln, "pi": pi, "e": e,
                "abs": abs, "round": round,
                "floor": floor, "ceil": ceil,
                "pow": pow, "factorial": factorial,
                # „math.” névtér (opcionális használathoz)
                "math": math_ns,
            }

            safe_globals = {"__builtins__": None}
            return eval(expr, safe_globals, env)

        def equals(self):
            expr = self.entry.get()
            if not expr:
                return
            try:
                result = self.safe_eval(expr)
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                self.entry.delete(0, tk.END)
                self.entry.insert(tk.END, str(result))
            except Exception as e:
                messagebox.showerror("Hiba", f"Érvénytelen művelet:\n{e}")

    root = tk.Tk()
    app = SciCalc(root)
    root.mainloop()

if __name__ == "__main__":
    szamologep()