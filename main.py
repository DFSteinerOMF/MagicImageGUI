from asyncio import sleep

from wand.image import Image

from pathlib import Path

from textual import work, on
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Label, Button, RadioButton, RadioSet
from textual.containers import Vertical, Horizontal
from textual.screen import ModalScreen
from textual.message import Message

from textual_fspicker import SelectDirectory

class FileOperation(ModalScreen):

    class Progress(Message):
        def __init__(self, done: int, total: int) -> None:
            super().__init__()
            self.done = done
            self.total = total

    class FilesFound(Message):
        def __init__(self, files: list[Path]) -> None:
            super().__init__()
            self.files = files

    def __init__(self, inputPath, outputPath, extension, desiredWidth):
        self.inputPath = inputPath
        self.outputPath = outputPath
        self.extension = extension
        self.desiredWidth = desiredWidth
        self.extensions = {".png", ".jpg", ".jpeg", ".bmp"}
        self.files = []
        self.filesDone = 0
        self.totalFiles = 0
        self.done = False
        super().__init__()

    def compose(self) -> ComposeResult:
        yield Label("Processing...")
        yield Label("0 files done", id="done-count")
        yield Label("Total: " + str(self.totalFiles), id="total-files")

    def on_mount(self):
        self.scan_files()
        self.start()

    @work(thread=True)
    def scan_files(self) -> None:
        files = [
            path
            for path in Path(self.inputPath).rglob("*")
            if path.is_file()
            and path.suffix.lower() in self.extensions
        ]
        self.post_message(self.FilesFound(files))

    def start(self):
        self.process_files()

    @work(thread=True)
    def process_files(self):
        output_dir = Path(self.outputPath)
        output_dir.mkdir(parents=True, exist_ok=True)
        desired_width = int(self.desiredWidth)

        for f in self.files:
            with Image(filename=str(f)) as img:
                output_file = output_dir / f"{f.stem}_resized{"." + self.extension}"
                if img.width > desired_width:
                    img.transform(resize=f"{desired_width}x")
                img.format = self.extension
                img.compression_quality = 90
                img.save(filename=str(output_file))
            self.filesDone += 1
            self.post_message(self.Progress(self.filesDone, self.totalFiles))
            if self.filesDone == self.totalFiles:
                self.dismiss()

    @on(Progress)
    def on_progress(self, event: Progress) -> None:
        self.query_one("#done-count", Label).update(
            f"Processed: {event.done} / {event.total}"
        )

    @on(FilesFound)
    def on_files_found(self, event: FilesFound) -> None:
        self.files = event.files
        self.totalFiles = len(self.files)
        self.query_one("#total-files", Label).update(
            f"Total: {self.totalFiles}"
        )
        self.start()

class MagickGUI(App):
    CSS_PATH = "main.tcss"

    def compose(self) -> ComposeResult:
        yield Header()
        yield InputChooser()
        yield OutputChooser()
        yield FormatPicker()
        yield DesiredWidth()
        yield Button("Run", id="run", variant="primary")
        yield Footer()

    def on_button_pressed(self, event):
        if event.button.id == "run":
            inputPath = self.query_one("#input-path").query_one(Input).value
            outputPath = self.query_one("#output-path").query_one(Input).value
            ext = self.query_one(FormatPicker).value
            desiredWidth = self.query_one("#desired-width").value

            modal = FileOperation(inputPath, outputPath, ext, desiredWidth)
            self.push_screen(modal)

class OutputChooser(Horizontal):

    def compose(self) -> ComposeResult:
        yield FilePathLabel(False, id="output-path")
        with Vertical(classes="button-container"):
            yield Button(id="dir_chooser_output", label="Select Directory", variant="primary")

    @on(Button.Pressed)
    @work
    async def pick_a_directory(self) -> None:
        filepath = self.query_one("#output-path")
        current_loc = filepath.query_one(Input).value
        location = current_loc if current_loc else Path.home()
        if opened := await self.app.push_screen_wait(
            SelectDirectory(location=location)
        ):
            filepath = self.query_one("#output-path")
            filepath.query_one(Input).value = str(opened)

class InputChooser(Horizontal):

    def compose(self) -> ComposeResult:
        yield FilePathLabel(True, id="input-path")
        with Vertical(classes="button-container"):
            yield Button(id="dir_chooser_input", label="Select Directory", variant="primary")

    @on(Button.Pressed)
    @work
    async def pick_a_directory(self) -> None:
        filepath = self.query_one("#input-path")
        current_loc = filepath.query_one(Input).value
        location = current_loc if current_loc else Path.home()
        if opened := await self.app.push_screen_wait(
            SelectDirectory(location=location)
        ):
            filepath = self.query_one("#input-path")
            filepath.query_one(Input).value = str(opened)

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

class DesiredWidth(Horizontal):

    def compose(self) -> ComposeResult:
        yield Label("Desired Width: ")
        yield Input(
            value="2000",
            type="integer",
            restrict=r"[0-9]*",
            id="desired-width",
        )

class FilePathLabel(Horizontal):

    def __init__(self, is_input: bool, id: str = None):
        self.is_input = is_input
        super().__init__(id=id)

    def compose(self) -> ComposeResult:
        yield Input("", id="path")

    def on_mount(self) -> None:
        if self.is_input:
            self.border_title = "Input Folder"
        else:
            self.border_title = "Output Folder"
        
    

if __name__ == "__main__":
    app = MagickGUI()
    app.run()