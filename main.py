import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton, QGridLayout
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

class CalculatorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.current_input = ""
        self.first_operand = None
        self.pending_operation = None
        self.initUI()

    def initUI(self):
        self.setWindowTitle('PyQt5 Calculator')
        self.setFixedSize(300, 400) # Window size

        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(10, 10, 10, 10) # Margins
        self.layout.setSpacing(10) # Spacing between widgets

        self.display = QLineEdit()
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight)
        self.display.setFont(QFont('Arial', 24))
        self.display.setFixedHeight(60) # Display height
        self.layout.addWidget(self.display)

        grid_layout = QGridLayout()
        grid_layout.setSpacing(5) # Spacing within grid

        buttons = [
            ('7', 0, 0, 'num'), ('8', 0, 1, 'num'), ('9', 0, 2, 'num'), ('/', 0, 3, 'op'),
            ('4', 1, 0, 'num'), ('5', 1, 1, 'num'), ('6', 1, 2, 'num'), ('*', 1, 3, 'op'),
            ('1', 2, 0, 'num'), ('2', 2, 1, 'num'), ('3', 2, 2, 'num'), ('-', 2, 3, 'op'),
            ('0', 3, 0, 'num'), ('C', 3, 1, 'clear'), ('=', 3, 2, 'eq'), ('+', 3, 3, 'op')
        ]

        button_font = QFont('Arial', 16)
        button_height = 60

        for text, row, col, type_ in buttons:
            button = QPushButton(text)
            button.setFont(button_font)
            button.setFixedHeight(button_height)
            button.clicked.connect(self.on_button_click)

            # Basic Styling (can be expanded with stylesheets)
            if type_ == 'num':
                button.setStyleSheet("background-color: #e0e0e0; color: black;")
            elif type_ == 'op':
                button.setStyleSheet("background-color: #ff9500; color: white;")
            elif type_ == 'clear':
                button.setStyleSheet("background-color: #d3d3d3; color: black;")
            elif type_ == 'eq':
                button.setStyleSheet("background-color: #4CAF50; color: white;")

            grid_layout.addWidget(button, row, col)

        self.layout.addLayout(grid_layout)
        self.setLayout(self.layout)
        self.show()

    def on_button_click(self):
        button = self.sender()
        text = button.text()

        if text.isdigit() or text == '.':
            self.current_input += text
            self.display.setText(self.current_input)
        elif text == 'C':
            self.current_input = ""
            self.first_operand = None
            self.pending_operation = None
            self.display.clear()
        elif text in ['+', '-', '*', '/']:
            if self.current_input: # An operand is available
                if self.first_operand is not None and self.pending_operation:
                    # Calculate intermediate result
                    try:
                        second_operand = float(self.current_input)
                        result = self.calculate(self.first_operand, self.pending_operation, second_operand)
                        self.display.setText(str(result))
                        self.first_operand = result
                    except ValueError:
                        self.display.setText("Error")
                        self.current_input = ""
                        self.first_operand = None
                        self.pending_operation = None
                        return
                    except ZeroDivisionError:
                        self.display.setText("Error: Division by zero")
                        self.current_input = ""
                        self.first_operand = None
                        self.pending_operation = None
                        return

                else: # No pending operation, so store current input as first operand
                    try:
                        self.first_operand = float(self.current_input)
                    except ValueError:
                        self.display.setText("Error")
                        self.current_input = ""
                        self.first_operand = None
                        self.pending_operation = None
                        return

            # In all cases where an operator is pressed (and input was valid or an intermediate calc was done)
            # set the pending operation and clear current_input for next number.
            # This also handles the case where an operator is pressed right after '=', using the result as first_operand.
            if self.first_operand is not None: # Ensure first_operand is set (either from previous input or calculation)
                self.pending_operation = text
                self.current_input = ""
                # Optionally, display the first operand and operator: self.display.setText(str(self.first_operand) + self.pending_operation)
                # For now, we'll just clear current_input and wait for the second number.

        elif text == '=':
            if self.first_operand is not None and self.pending_operation and self.current_input:
                try:
                    second_operand = float(self.current_input)
                    result = self.calculate(self.first_operand, self.pending_operation, second_operand)
                    self.display.setText(str(result))
                    self.first_operand = result # Result becomes the new first operand for chained calculations
                    self.current_input = "" # Clear current input, wait for new number or operator
                    self.pending_operation = None # Operation complete
                except ValueError:
                    self.display.setText("Error")
                except ZeroDivisionError:
                    self.display.setText("Error: Division by zero")
                finally: # Reset for next independent calculation if error or success
                    if "Error" in self.display.text():
                        self.current_input = ""
                        self.first_operand = None
                        self.pending_operation = None
            elif not self.pending_operation and self.current_input: # Pressing = with only one number entered
                 self.display.setText(self.current_input) # Just show the current number
                 self.first_operand = float(self.current_input)
                 self.current_input = ""


    def calculate(self, operand1, operation, operand2):
        if operation == '+':
            return operand1 + operand2
        elif operation == '-':
            return operand1 - operand2
        elif operation == '*':
            return operand1 * operand2
        elif operation == '/':
            if operand2 == 0:
                raise ZeroDivisionError("Division by zero")
            return operand1 / operand2
        return None


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CalculatorApp()
    sys.exit(app.exec_())
