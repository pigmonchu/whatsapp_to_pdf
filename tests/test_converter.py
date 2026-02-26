import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from converter import ChatToPdfConverter
from models import ChatConversation, ChatMessage

from datetime import datetime


def _make_conversation():
    return ChatConversation(
        messages=(
            ChatMessage(
                timestamp=datetime(2026, 1, 15, 10, 30),
                author="Ana",
                content="Hola",
            ),
        ),
        participants=("Ana",),
    )


class FakeParser:
    def __init__(self, conversation: ChatConversation):
        self._conversation = conversation
        self.received_content: str | None = None

    def parse(self, content: str) -> ChatConversation:
        self.received_content = content
        return self._conversation


class FakeGenerator:
    def __init__(self):
        self.received_conversation: ChatConversation | None = None
        self.received_owner: str | None = None
        self.received_output_path: str | None = None

    def generate(
        self, conversation: ChatConversation, owner: str, output_path: str
    ) -> None:
        self.received_conversation = conversation
        self.received_owner = owner
        self.received_output_path = output_path


class TestConverterOrchestration:

    def test_parser_receives_file_content(self, tmp_path):
        expected_content = "contenido del fichero"
        input_file = tmp_path / "chat.txt"
        input_file.write_text(expected_content, encoding="utf-8")

        conversation = _make_conversation()
        fake_parser = FakeParser(conversation)
        fake_generator = FakeGenerator()

        converter = ChatToPdfConverter(fake_parser, fake_generator)
        converter.load(str(input_file))

        assert fake_parser.received_content == expected_content

    def test_generator_receives_conversation(self, tmp_path):
        input_file = tmp_path / "chat.txt"
        input_file.write_text("contenido", encoding="utf-8")

        conversation = _make_conversation()
        fake_parser = FakeParser(conversation)
        fake_generator = FakeGenerator()

        converter = ChatToPdfConverter(fake_parser, fake_generator)
        loaded = converter.load(str(input_file))
        converter.convert(loaded, "Ana", "/tmp/out.pdf")

        assert fake_generator.received_conversation == conversation

    def test_generator_receives_owner(self, tmp_path):
        input_file = tmp_path / "chat.txt"
        input_file.write_text("contenido", encoding="utf-8")

        fake_parser = FakeParser(_make_conversation())
        fake_generator = FakeGenerator()

        converter = ChatToPdfConverter(fake_parser, fake_generator)
        loaded = converter.load(str(input_file))
        converter.convert(loaded, "Pedro", "/tmp/out.pdf")

        assert fake_generator.received_owner == "Pedro"

    def test_generator_receives_output_path(self, tmp_path):
        input_file = tmp_path / "chat.txt"
        input_file.write_text("contenido", encoding="utf-8")

        fake_parser = FakeParser(_make_conversation())
        fake_generator = FakeGenerator()

        converter = ChatToPdfConverter(fake_parser, fake_generator)
        loaded = converter.load(str(input_file))
        converter.convert(loaded, "Ana", "/tmp/resultado.pdf")

        assert fake_generator.received_output_path == "/tmp/resultado.pdf"
