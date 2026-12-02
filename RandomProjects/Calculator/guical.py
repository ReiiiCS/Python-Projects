from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label


class myApp(App):
    def build(self):
        root_widget = BoxLayout(orientation="vertical")
        output_label = Label(size_hint_y=0.75, font_size=50)
        button_symbols = (
            "1",
            "2",
            "3",
            "+",
            "4",
            "5",
            "6",
            "-",
            "7",
            "8",
            "9",
            ".",
            "0",
            "*",
            "/",
            "=",
        )
        button_grid = GridLayout(cols=4, size_hint_y=2)
        for symbol in button_symbols:
            button = Button(text=symbol)
            if symbol == "=":
                button.bind(on_press=self.evaluate_result(output_label))
            else:
                button.bind(on_press=self.print_button_text(output_label))
            button_grid.add_widget(button)

        clear_button = Button(text="Clear", size_hint_y=None, height=100)

        def clear_label(instance):
            output_label.text = ""

        clear_button.bind(on_press=clear_label)

        root_widget.add_widget(output_label)
        root_widget.add_widget(button_grid)
        root_widget.add_widget(clear_button)
        return root_widget

    @staticmethod
    def print_button_text(output_label):
        def on_press(instance):
            output_label.text += instance.text

        return on_press

    @staticmethod
    def evaluate_result(output_label):
        def on_press(instance):
            try:
                output_label.text = str(eval(output_label.text))
            except (SyntaxError, NameError):
                output_label.text = "Invalid expression"
            except ZeroDivisionError:
                output_label.text = "Cannot divide by zero"

        return on_press


myApp().run()