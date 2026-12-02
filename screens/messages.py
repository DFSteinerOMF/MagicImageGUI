from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label


class NoFilesFound(ModalScreen):
    def compose(self) -> ComposeResult:
        with Vertical(classes="modal-content"):
            yield Label("No files found")
            with Horizontal(classes="modal-button-row"):
                yield Button("OK", id="ok")

    def on_button_pressed(self, event):
        if event.button.id == "ok":
            self.dismiss()

class FileErrorScreen(ModalScreen):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__()
    
    def compose(self):
        with Vertical(classes="modal-content"):
            yield Label(self.message, id="error_msg")
            with Horizontal(classes="modal-button-row"):
                yield Button("OK", id="ok") 

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "ok":
            self.dismiss()