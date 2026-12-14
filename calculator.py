import ast
import operator
import tkinter as tk

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_eval(expression: str) -> float:
    expression = expression.replace("×", "*").replace("÷", "/")

    def calculate(node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](calculate(node.left), calculate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](calculate(node.operand))
        raise ValueError("Biểu thức không hợp lệ")

    return calculate(ast.parse(expression, mode="eval").body)


class CalculatorApp:
    """Giao diện máy tính bỏ túi cơ bản."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Máy tính bỏ túi")
        self.root.resizable(True, True)
        self.root.configure(bg="#1e1e1e", padx=12, pady=12)

        self.display_var = tk.StringVar(value="0")
        self.just_evaluated = False

        self._build_ui()
        self._bind_keys()

    def _build_ui(self) -> None:
        for column in range(4):
            self.root.columnconfigure(column, weight=1)
        for row in range(6):
            self.root.rowconfigure(row, weight=1)

        display = tk.Entry(
            self.root,
            textvariable=self.display_var,
            font=("Segoe UI", 24, "bold"),
            justify="right",
            bd=0,
            bg="#2d2d2d",
            fg="#ffffff",
            readonlybackground="#2d2d2d",
            state="readonly",
            width=15,
        )
        display.grid(row=0, column=0, columnspan=4, pady=(0, 12), ipady=12, sticky="we")

        buttons = [
            [("C", 2), ("⌫", 1), ("÷", 1)],
            [("7", 1), ("8", 1), ("9", 1), ("×", 1)],
            [("4", 1), ("5", 1), ("6", 1), ("-", 1)],
            [("1", 1), ("2", 1), ("3", 1), ("+", 1)],
            [("0", 2), (".", 1), ("=", 1)],
        ]

        for row, buttons_in_row in enumerate(buttons, start=1):
            column = 0
            for text, colspan in buttons_in_row:
                color = (
                    "#d9534f" if text == "C" else
                    "#555555" if text == "⌫" else
                    "#28a745" if text == "=" else
                    "#ff9f0a" if text in "+-×÷" else
                    "#3a3a3a"
                )
                tk.Button(
                    self.root, text=text, font=("Segoe UI", 16, "bold"),
                    bg=color, fg="white", activebackground="#666666",
                    activeforeground="white", bd=0, height=2,
                    command=lambda value=text: self._on_press(value),
                ).grid(row=row, column=column, columnspan=colspan, padx=4, pady=4, sticky="nsew")
                column += colspan

    def _bind_keys(self) -> None:
        self.root.bind("<Return>", lambda _: self._on_press("="))
        self.root.bind("<KP_Enter>", lambda _: self._on_press("="))
        self.root.bind("<BackSpace>", lambda _: self._on_press("⌫"))
        self.root.bind("<Escape>", lambda _: self._on_press("C"))
        for key in "0123456789.+-*/":
            mapped = {"*": "×", "/": "÷"}.get(key, key)
            self.root.bind(key, lambda _, ch=mapped: self._on_press(ch))

    def _on_press(self, key: str) -> None:
        current = self.display_var.get()

        if key == "C":
            self.display_var.set("0")
            self.just_evaluated = False
            return

        if key == "⌫":
            if current in ("0", "Lỗi") or len(current) == 1:
                self.display_var.set("0")
            else:
                self.display_var.set(current[:-1])
            self.just_evaluated = False
            return

        if key == "=":
            try:
                result = round(safe_eval(current), 10)
                formatted = str(int(result)) if result.is_integer() else str(result)
                self.display_var.set(formatted)
            except (ZeroDivisionError, SyntaxError, ValueError):
                self.display_var.set("Lỗi")
            self.just_evaluated = True
            return

        is_operator = key in "+-×÷"
        if current == "Lỗi" or (self.just_evaluated and not is_operator):
            current = "0"
        self.just_evaluated = False

        if key.isdigit():
            operand = current
            for operator_symbol in "+-×÷":
                operand = operand.rsplit(operator_symbol, 1)[-1]
            if sum(character.isdigit() for character in operand) >= 18:
                return

        if current == "0" and not is_operator and key != ".":
            self.display_var.set(key)
        elif is_operator and current[-1] in "+-×÷":
            self.display_var.set(current[:-1] + key)
        else:
            self.display_var.set(current + key)


def main() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
