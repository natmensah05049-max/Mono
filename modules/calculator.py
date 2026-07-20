from typing import Optional

class Calculator:
    def __init__(self):
        pass
    def calculate(self, expression: str) -> str:
        try:
            return str(eval(expression))
        except Exception as e:
            return f"Calculation error: {e}"