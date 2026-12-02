from pathlib import Path

from textual.message import Message


class Progress(Message):
        def __init__(self, done: int, total: int) -> None:
            super().__init__()
            self.done = done
            self.total = total

class FilesFound(Message):
    def __init__(self, files: list[Path]) -> None:
        super().__init__()
        self.files = files

class FileErrorMessage(Message):
    def __init__(self, errorstr: str) -> None:
        super().__init__()
        self.errorstr = errorstr