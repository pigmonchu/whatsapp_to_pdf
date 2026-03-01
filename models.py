from dataclasses import dataclass
from datetime import datetime


SYSTEM_AUTHOR = ""


@dataclass(frozen=True)
class ChatMessage:
    timestamp: datetime
    author: str
    content: str
    is_system: bool = False
    attachment_name: str = ""

    @property
    def has_attachment(self) -> bool:
        return self.attachment_name != ""

    @property
    def date_display(self) -> str:
        months = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
        ]
        day = self.timestamp.day
        month = months[self.timestamp.month - 1]
        year = self.timestamp.year
        return f"{day} de {month} de {year}"

    @property
    def time_display(self) -> str:
        return self.timestamp.strftime("%H:%M")

    @property
    def date_key(self) -> str:
        return self.timestamp.strftime("%Y-%m-%d")


@dataclass(frozen=True)
class ChatConversation:
    messages: tuple[ChatMessage, ...]
    participants: tuple[str, ...]

    @property
    def message_count(self) -> int:
        return len(self.messages)

    @property
    def is_empty(self) -> bool:
        return self.message_count == 0


@dataclass
class ZipContents:
    txt_path: str
    media_dir: str
    media_files: list[str]
    temp_dir: str
