from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.validation import Number
from textual.widgets import Input, Label, RadioButton, RadioSet


class DesiredWidth(Horizontal):

    def compose(self) -> ComposeResult:
        yield Label("Desired Width: ")
        yield Input(
            value="2000",
            type="integer",
            restrict=r"[0-9]*",
            id="desired-width",
            validators=[
                Number(minimum=1)
            ]
        )
        yield Label("px")
        yield Label("", id="error-width")

    @on(Input.Changed)
    def validate(self, event: Input.Changed) -> None:
        error = self.query_one("#error-width")
        run_button = self.app.query_one("#run")
        self.query_one("#desired-width")
        if not event.value or int(event.value) < 1:
            error.update("Must be greater than 0")
            run_button.disabled = True
        else:
            error.update("")
            run_button.disabled = False

class FormatPicker(Horizontal):

    def __init__(self):
        self.value = "jpg"
        super().__init__()

    def compose(self) -> ComposeResult:
            with RadioSet():
                yield RadioButton("JPG", value=True, id="jpg")
                yield RadioButton("PNG", id="png")
                yield RadioButton("WEBP", id="webp")

    def on_radio_set_changed(self, event):
        selected = event.pressed
        self.value = selected.id