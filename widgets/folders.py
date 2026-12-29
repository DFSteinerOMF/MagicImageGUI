from pathlib import Path
from typing import TYPE_CHECKING, cast

from textual import on, work
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Input
from textual_fspicker import SelectDirectory

if TYPE_CHECKING:
    from app import MagickGUI


class InputChooser(Horizontal):

    def compose(self) -> ComposeResult:
        yield FilePathLabel(True, id="input-path")
        with Vertical(classes="button-container"):
            yield Button(id="dir_chooser_input", label="Select Directory", variant="primary")

    @on(Button.Pressed)
    @work
    async def pick_a_directory(self) -> None:
        filepath = self.query_one("#input-path")
        current_loc = filepath.query_one("#path", Input).value
        location = current_loc if current_loc else Path.home()
        if opened := await self.app.push_screen_wait(
            SelectDirectory(location=location)
        ):
            filepath = self.query_one("#input-path")
            filepath.query_one("#path", Input).value = str(opened)

class OutputChooser(Horizontal):

    def compose(self) -> ComposeResult:
        yield FilePathLabel(False, id="output-path")
        with Vertical(classes="button-container"):
            yield Button(id="dir_chooser_output", label="Select Directory", variant="primary")

    @on(Button.Pressed)
    @work
    async def pick_a_directory(self) -> None:
        filepath = self.query_one("#output-path")
        current_loc = filepath.query_one("#path", Input).value
        location = current_loc if current_loc else Path.home()
        if opened := await self.app.push_screen_wait(
            SelectDirectory(location=location)
        ):
            filepath = self.query_one("#output-path")
            filepath.query_one("#path", Input).value = str(opened)

class FilePathLabel(Horizontal):

    def __init__(self, is_input: bool, id: str | None = None):
        self.is_input = is_input
        super().__init__(id=id)

    def compose(self) -> ComposeResult:
        yield Input("", id="path")

    def on_mount(self) -> None:
        if self.is_input:
            self.border_title = "Input Folder"
        else:
            self.border_title = "Output Folder"
    @on(Input.Changed)
    def validate(self, event: Input.Changed) -> None:
        path_input = self.query_one("#path", Input)
        path_str:str = path_input.value
        input_str_valid = self.user_input_valid(path_str)
        app = cast("MagickGUI", self.app)
        if self.is_input:
            app.input_valid = input_str_valid
        else:
            app.output_valid = input_str_valid
        app.set_button_state()

    def user_input_valid(self, str_path:str) -> bool:
        value = str_path.strip()
        if not value:
            return False
        path = Path(value).expanduser()
        return path.is_dir()

        
