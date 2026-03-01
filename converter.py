from __future__ import annotations

import os
from typing import Protocol

from models import ChatConversation, ZipContents
from zip_handler import ZipHandler


class PdfGenerator(Protocol):
    def generate(
        self, conversation: ChatConversation, owner: str, output_path: str,
        media_dir: str = "",
    ) -> None: ...


class ChatToPdfConverter:

    def __init__(self, parser, generator) -> None:
        self._parser = parser
        self._generator = generator
        self._zip_handler = ZipHandler()

    def load(self, input_path: str) -> ChatConversation:
        content = self._read_file(input_path)
        return self._parser.parse(content)

    def load_from_zip(self, zip_path: str) -> tuple[ChatConversation, ZipContents]:
        zip_contents = self._zip_handler.extract(zip_path)
        content = self._read_file(zip_contents.txt_path)
        conversation = self._parser.parse(content)
        return conversation, zip_contents

    def convert(
        self,
        conversation: ChatConversation,
        owner: str,
        output_path: str,
        media_dir: str = "",
    ) -> None:
        self._generator.generate(conversation, owner, output_path, media_dir)

    def convert_and_package(
        self,
        conversation: ChatConversation,
        owner: str,
        zip_contents: ZipContents,
        output_zip_path: str,
    ) -> None:
        pdf_path = os.path.join(zip_contents.media_dir, "chat.pdf")
        self.convert(
            conversation, owner, pdf_path, zip_contents.media_dir,
        )
        self._zip_handler.repackage(
            zip_contents.txt_path,
            pdf_path,
            zip_contents.media_files,
            output_zip_path,
        )

    def cleanup(self, zip_contents: ZipContents) -> None:
        self._zip_handler.cleanup(zip_contents)

    def _read_file(self, path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

