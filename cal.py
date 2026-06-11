import re
import math
import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont

class ModernCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.geometry("620x660")
        self.root.resizable(False, False)
        self.root.configure(bg='#1e1e1e')

        self.display_font = tkFont.Font(family="Segoe UI", size=24, weight="bold")
        self.button_font = tkFont.Font(family="Segoe UI", size=16, weight="bold")
        self.status_font = tkFont.Font(family="Segoe UI", size=11)

        self.expression = ""
        self.memory = 0.0
        self.history = []
        self.create_ui()

    def create_ui(self):
        container = tk.Frame(self.root, bg='#1e1e1e')
        container.pack(fill=tk.BOTH, expand=True)

        calculator_frame = tk.Frame(container, bg='#1e1e1e')
        calculator_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(15, 7), pady=15)

        title_label = tk.Label(
            calculator_frame,
            text="Calculator",
            font=("Segoe UI", 18, "bold"),
            bg='#1e1e1e',
            fg='#ffffff'
        )
        title_label.pack(pady=(0, 10))

        display_frame = tk.Frame(calculator_frame, bg='#1e1e1e')
        display_frame.pack(pady=(0, 10), fill=tk.BOTH)

        self.display = tk.Entry(
            display_frame,
            font=self.display_font,
            bg='#2d2d2d',
            fg='#00ff00',
            border=0,
            justify='right',
            state='readonly'
        )
        self.display.pack(fill=tk.BOTH, ipady=15)

        self.status_label = tk.Label(
            calculator_frame,
            text="",
            font=self.status_font,
            bg='#1e1e1e',
            fg='#ffb74d',
            anchor='w',
            justify='left'
        )
        self.status_label.pack(fill=tk.X, pady=(5, 10))

        buttons_frame = tk.Frame(calculator_frame, bg='#1e1e1e')
        buttons_frame.pack(fill=tk.BOTH, expand=True)

        buttons = [
            ['MC', 'MR', 'M+', 'M-'],
            ['%', '√', 'x²', 'xⁿ'],
            ['7', '8', '9', '÷'],
            ['4', '5', '6', '×'],
            ['1', '2', '3', '-'],
            ['0', '.', '⌫', '+'],
            ['C', 'Copy', '=']
        ]

        for row in buttons:
            row_frame = tk.Frame(buttons_frame, bg='#1e1e1e')
            row_frame.pack(fill=tk.BOTH, expand=True, pady=6)
            for btn_text in row:
                if not btn_text:
                    spacer = tk.Label(row_frame, bg='#1e1e1e')
                    spacer.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)
                    continue
                btn = tk.Button(
                    row_frame,
                    text=btn_text,
                    font=self.button_font,
                    bg='#404040',
                    fg='#ffffff',
                    activebackground='#505050',
                    activeforeground='#ffffff',
                    border=0,
                    cursor='hand2'
                )
                if btn_text in ['=', '+', '-', '×', '÷']:
                    btn.configure(bg='#ff9800', fg='#000000', activebackground='#ffb74d')
                elif btn_text in ['C', '⌫']:
                    btn.configure(bg='#f44336', fg='#ffffff', activebackground='#ef5350')
                elif btn_text in ['MC', 'MR', 'M+', 'M-']:
                    btn.configure(bg='#607d8b', fg='#ffffff', activebackground='#78909c')
                elif btn_text in ['%', '√', 'x²', 'xⁿ', 'Copy']:
                    btn.configure(bg='#5c6bc0', fg='#ffffff', activebackground='#7986cb')

                btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=2)
                btn.config(command=lambda text=btn_text: self.on_button_click(text))

        history_frame = tk.Frame(container, bg='#121212', bd=1, relief=tk.SUNKEN)
        history_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(7, 15), pady=15)

        history_title = tk.Label(
            history_frame,
            text="History",
            font=("Segoe UI", 16, "bold"),
            bg='#121212',
            fg='#ffffff'
        )
        history_title.pack(pady=(10, 5))

        self.history_listbox = tk.Listbox(
            history_frame,
            font=self.status_font,
            bg='#212121',
            fg='#ffffff',
            bd=0,
            highlightthickness=0,
            activestyle='none'
        )
        self.history_listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        history_scrollbar = tk.Scrollbar(history_frame, command=self.history_listbox.yview)
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_listbox.config(yscrollcommand=history_scrollbar.set)

        self.update_display()
        self.root.bind('<Key>', self.on_key_press)

    def on_button_click(self, char):
        self.status_label.config(text="")
        if char == '=':
            self.calculate()
        elif char == 'C':
            self.clear()
        elif char == '⌫':
            self.backspace()
        elif char == '÷':
            self.append_operator('/')
        elif char == '×':
            self.append_operator('*')
        elif char == '%':
            self.apply_percentage()
        elif char == '√':
            self.apply_sqrt()
        elif char == 'x²':
            self.apply_square()
        elif char == 'xⁿ':
            self.apply_power()
        elif char == 'MC':
            self.memory_clear()
        elif char == 'MR':
            self.memory_recall()
        elif char == 'M+':
            self.memory_add()
        elif char == 'M-':
            self.memory_subtract()
        elif char == 'Copy':
            self.copy_result()
        else:
            self.append_character(char)

    def append_character(self, char):
        if char == '.' and self.expression and self.expression[-1] == '.':
            return
        self.expression += str(char)
        self.update_display()

    def append_operator(self, operator):
        if not self.expression:
            return
        if self.expression[-1] in '+-*/':
            self.expression = self.expression[:-1]
        self.expression += operator
        self.update_display()

    def apply_percentage(self):
        try:
            if not self.expression:
                return
            value = self.safe_eval(self.expression)
            result = value / 100.0
            self.add_history(self.expression, result)
            self.expression = str(result)
            self.update_display()
        except ZeroDivisionError:
            self.show_error("Cannot divide by zero.")
        except Exception:
            self.show_error("Invalid input.")

    def apply_sqrt(self):
        try:
            if not self.expression:
                return
            value = self.safe_eval(self.expression)
            if value < 0:
                raise ValueError("Negative number")
            result = math.sqrt(value)
            self.add_history(f"√({self.expression})", result)
            self.expression = str(result)
            self.update_display()
        except ValueError:
            self.show_error("Cannot sqrt negative value.")
        except Exception:
            self.show_error("Invalid input.")

    def apply_square(self):
        try:
            if not self.expression:
                return
            value = self.safe_eval(self.expression)
            result = value ** 2
            self.add_history(f"({self.expression})²", result)
            self.expression = str(result)
            self.update_display()
        except Exception:
            self.show_error("Invalid input.")

    def apply_power(self):
        if not self.expression:
            return
        if self.expression.endswith('**'):
            return
        self.expression += '**'
        self.update_display()

    def memory_clear(self):
        self.memory = 0.0
        self.status_label.config(text="Memory cleared")

    def memory_recall(self):
        self.expression = str(self.memory)
        self.update_display()

    def memory_add(self):
        try:
            if not self.expression:
                return
            value = self.safe_eval(self.expression)
            self.memory += value
            self.status_label.config(text=f"Memory: {self.memory}")
        except Exception:
            self.show_error("Invalid input.")

    def memory_subtract(self):
        try:
            if not self.expression:
                return
            value = self.safe_eval(self.expression)
            self.memory -= value
            self.status_label.config(text=f"Memory: {self.memory}")
        except Exception:
            self.show_error("Invalid input.")

    def calculate(self):
        try:
            if not self.expression:
                return
            result = self.safe_eval(self.expression)
            self.add_history(self.expression, result)
            self.expression = str(result)
            self.update_display()
        except ZeroDivisionError:
            self.show_error("Cannot divide by zero.")
        except Exception:
            self.show_error("Invalid input.")

    def clear(self):
        self.expression = ""
        self.update_display()
        self.status_label.config(text="")

    def backspace(self):
        if self.expression.endswith('**'):
            self.expression = self.expression[:-2]
        else:
            self.expression = self.expression[:-1]
        self.update_display()

    def copy_result(self):
        if self.expression:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.expression)
            self.status_label.config(text="Result copied to clipboard")

    def update_display(self):
        display_text = self.expression
        display_text = display_text.replace('/', '÷').replace('*', '×').replace('**', '^')
        self.display.config(state='normal')
        self.display.delete(0, tk.END)
        self.display.insert(0, display_text if display_text else "0")
        self.display.config(state='readonly')

    def add_history(self, expression, result):
        entry = f"{expression} = {self.format_number(result)}"
        self.history.insert(0, entry)
        if len(self.history) > 15:
            self.history.pop()
        self.history_listbox.delete(0, tk.END)
        for item in self.history:
            self.history_listbox.insert(tk.END, item)

    def show_error(self, message):
        self.status_label.config(text=message)
        self.expression = ""
        self.update_display()

    def safe_eval(self, expression):
        expression = expression.replace('÷', '/').replace('×', '*')
        if not re.fullmatch(r'[0-9.+\-*/() ]*(?:\*\*[0-9.+\-*/() ]*)?', expression):
            raise ValueError("Unsafe expression")
        return eval(expression, {'__builtins__': None}, {})

    @staticmethod
    def format_number(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def on_key_press(self, event):
        char = event.char
        handled = False
        if char in '0123456789.+-*/()':
            if char == '*':
                self.append_operator('*')
            else:
                self.append_character(char)
            handled = True
        elif char == '=':
            self.calculate()
            handled = True
        elif char == '^':
            self.apply_power()
            handled = True
        elif event.keysym in ('Return', 'KP_Enter'):
            self.calculate()
            handled = True
        elif event.keysym == 'BackSpace':
            self.backspace()
            handled = True
        elif event.keysym == 'Delete':
            self.clear()
            handled = True

        if handled:
            return "break"

if __name__ == "__main__":
    root = tk.Tk()
    calculator = ModernCalculator(root)
    root.mainloop()
