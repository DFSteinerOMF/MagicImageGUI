from textual import on
from textual.app import App, ComposeResult
from textual.widgets import Button, Footer, Header, Input

from messages import FileErrorMessage
from screens.messages import FileErrorScreen
from screens.processing import FileOperation
from widgets import DesiredWidth, FormatPicker, InputChooser, OutputChooser


class MagickGUI(App):
    CSS_PATH = "main.tcss"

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
            inputPath = self.query_one("#input-path").query_one(Input).value
            outputPath = self.query_one("#output-path").query_one(Input).value
            ext = self.query_one(FormatPicker).value
            desiredWidth = self.query_one("#desired-width").value

            modal = FileOperation(inputPath, outputPath, ext, desiredWidth)
            self.push_screen(modal)

    @on(FileErrorMessage)
    def on_file_error(self, event: FileErrorMessage) -> None:
        self.pop_screen()
        self.push_screen(FileErrorScreen(event.errorstr))