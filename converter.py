from __future__ import annotations

from typing import Protocol

from models import ChatConversation


class PdfGenerator(Protocol):
    def generate(
        self, conversation: ChatConversation, owner: str, output_path: str,
        media_dir: str = "",
    ) -> None: ...


class ChatToPdfConverter:

    def __init__(self, parser, generator) -> None:
        self._parser = parser
        self._generator = generator

    def load(self, input_path: str) -> ChatConversation:
        content = self._read_file(input_path)
        return self._parser.parse(content)

    def convert(
        self,
        conversation: ChatConversation,
        owner: str,
        output_path: str,
    ) -> None:
        self._generator.generate(conversation, owner, output_path)

    def _read_file(self, path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
