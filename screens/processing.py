
from pathlib import Path

from textual import on, work
from textual.app import ComposeResult
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Label
from wand.exceptions import WandException
from wand.image import Image

from messages import FileErrorMessage
from screens.messages import NoFilesFound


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

    @work(thread=True)
    def scan_files(self) -> None:
        try:
            input_path = Path(self.inputPath)
            if not self.inputPath.strip():
                raise ValueError("Input folder is empty")
            if not input_path.is_dir():
                raise FileNotFoundError(f"Input folder not found: {input_path}")
            files = [
                        path
                        for path in input_path.glob("*")
                        if path.is_file()
                        and path.suffix.lower() in self.extensions
                    ]
            self.post_message(self.FilesFound(files))
        except FileNotFoundError as error: 
            self.post_message(
                FileErrorMessage(f"Input folder not found: {error}")
            )
        except ValueError as error:
            self.post_message(FileErrorMessage(str(error)))
        except PermissionError as error:
            self.post_message(
                FileErrorMessage(f"Cannot read input file or folder: {error}")
            )

    def start(self):
        self.process_files()

    @work(thread=True)
    def process_files(self):
        try:    
            output_dir = Path(self.outputPath)
            if not self.outputPath.strip():
                raise ValueError("Output folder is empty")
            output_dir.mkdir(parents=True, exist_ok=True)
            desired_width = int(self.desiredWidth)
            for f in self.files:
                with Image(filename=str(f)) as img:
                    output_file = output_dir / f"{f.stem}_resized.{self.extension}"
                    if img.width > desired_width:
                        img.transform(resize=f"{desired_width}x")
                    img.format = self.extension
                    img.compression_quality = 90
                    img.save(filename=str(output_file))
                self.filesDone += 1
                self.post_message(self.Progress(self.filesDone, self.totalFiles))
        except FileNotFoundError as error: 
            self.post_message(
                FileErrorMessage(f"Output folder not found: {error}")
            )
        except ValueError as error:
            self.post_message(FileErrorMessage(str(error)))
        except PermissionError as error:
            self.post_message(
                FileErrorMessage(f"Cannot save in output folder: {error}")
            )
        except WandException as error:
            self.post_message(
                FileErrorMessage(f"Image processing failed: {error}")
            )
        except OSError as error:
            self.post_message(
                FileErrorMessage(f"Cannot access output folder: {error}")
            )

    @on(Progress)
    def on_progress(self, event: Progress) -> None:
        self.query_one("#done-count", Label).update(
            f"Processed: {event.done} / {event.total}"
        )
        if event.done == event.total:
            self.dismiss()

    @on(FilesFound)
    def on_files_found(self, event: FilesFound) -> None:
        self.files = event.files
        self.totalFiles = len(self.files)
        self.query_one("#total-files", Label).update(
            f"Total: {self.totalFiles}"
        )
        if not self.files:
            self.dismiss()
            self.app.push_screen(NoFilesFound())
            return
        self.start()
