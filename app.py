from pathlib import Path

from textual import on
from textual.app import App, ComposeResult
from textual.widgets import Button, Footer, Header, Input

from messages import FileErrorMessage
from screens.messages import FileErrorScreen
from screens.processing import FileOperation
from widgets import DesiredWidth, FormatPicker, InputChooser, OutputChooser


class MagickGUI(App):
    CSS_PATH = Path(__file__).parent / "screens" / "main.tcss"

    def __init__(self, driver_class = None, css_path = None, watch_css = False, ansi_color = None, input_valid:bool = False, output_valid: bool = False, width_valid = True):
        self.input_valid = input_valid
        self.output_valid = output_valid
        self.width_valid = width_valid
        super().__init__(driver_class, css_path, watch_css, ansi_color)

    def compose(self) -> ComposeResult:
        yield Header()
        yield InputChooser()
        yield OutputChooser()
        yield FormatPicker()
        yield DesiredWidth()
        yield Button("Run", id="run", variant="primary", disabled=True)
        yield Footer()

    def on_button_pressed(self, event) -> None:
        if event.button.id == "run":
            inputPath = self.query_one("#input-path").query_one("#path", Input).value
            outputPath = self.query_one("#output-path").query_one("#path", Input).value
            ext = self.query_one(FormatPicker).value
            desiredWidth = self.query_one("#desired-width", Input).value

            modal = FileOperation(inputPath, outputPath, ext, desiredWidth)
            self.push_screen(modal)

    @on(FileErrorMessage)
    def on_file_error(self, event: FileErrorMessage) -> None:
        self.pop_screen()
        self.push_screen(FileErrorScreen(event.errorstr))

    def set_button_state(self) -> None:
        btn = self.query_one("#run")
        if (self.input_valid and self.output_valid and self.width_valid):
            btn.disabled = False
        else:
            btn.disabled = True