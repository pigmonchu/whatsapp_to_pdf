import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pdf_generator import WhatsAppPdfGenerator
from models import ChatConversation, ChatMessage

from datetime import datetime


class TestGenerateCreatesFile:

    def test_creates_pdf_file(self, sample_conversation):
        generator = WhatsAppPdfGenerator()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            output_path = f.name

        generator.generate(sample_conversation, "Ana García", output_path)
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
        os.unlink(output_path)


class TestGenerateWithEmptyConversation:

    def test_does_not_fail(self):
        generator = WhatsAppPdfGenerator()
        empty = ChatConversation(messages=(), participants=())
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            output_path = f.name

        generator.generate(empty, "", output_path)
        assert os.path.exists(output_path)
        os.unlink(output_path)


class TestSplitLongMessage:

    def test_short_message_not_split(self):
        generator = WhatsAppPdfGenerator()
        chunks = generator._split_long_message("Mensaje corto.")
        assert len(chunks) == 1

    def test_very_long_message_is_split(self, long_message_text):
        generator = WhatsAppPdfGenerator()
        chunks = generator._split_long_message(long_message_text)
        assert len(chunks) > 1


class TestGenerateWithAttachment:

    def test_attachment_creates_valid_pdf(self, sample_attachment_conversation):
        generator = WhatsAppPdfGenerator()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            output_path = f.name

        generator.generate(
            sample_attachment_conversation, "Ana García", output_path
        )
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
        os.unlink(output_path)


class TestGenerateWithEmojis:

    def test_emoji_message_creates_valid_pdf(self):
        generator = WhatsAppPdfGenerator()
        conversation = ChatConversation(
            messages=(
                ChatMessage(
                    timestamp=datetime(2026, 1, 15, 10, 30),
                    author="Ana",
                    content="👍 Todo bien 😊",
                ),
            ),
            participants=("Ana",),
        )
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            output_path = f.name

        generator.generate(conversation, "Ana", output_path)
        assert os.path.exists(output_path)
        assert os.path.getsize(output_path) > 0
        os.unlink(output_path)


class TestAttachmentLinkGeneration:

    def test_html_contains_link_when_media_dir_has_file(self, tmp_path):
        media_file = tmp_path / "PHOTO.jpg"
        media_file.write_text("fake")

        conversation = ChatConversation(
            messages=(
                ChatMessage(
                    timestamp=datetime(2026, 1, 15, 10, 30),
                    author="Ana",
                    content="PHOTO.jpg",
                    attachment_name="PHOTO.jpg",
                ),
            ),
            participants=("Ana",),
        )
        generator = WhatsAppPdfGenerator()
        html_out = generator._build_html(conversation, "Ana", str(tmp_path))
        assert '<a href="./_multimedia/PHOTO.jpg">' in html_out
        assert "📎" in html_out

    def test_html_no_link_without_media_dir(self):
        conversation = ChatConversation(
            messages=(
                ChatMessage(
                    timestamp=datetime(2026, 1, 15, 10, 30),
                    author="Ana",
                    content="PHOTO.jpg",
                    attachment_name="PHOTO.jpg",
                ),
            ),
            participants=("Ana",),
        )
        generator = WhatsAppPdfGenerator()
        html_out = generator._build_html(conversation, "Ana")
        assert '<a href=' not in html_out
        assert "📎" in html_out

    def test_pdf_contains_clickable_link(self, tmp_path):
        media_file = tmp_path / "PHOTO.jpg"
        media_file.write_text("fake image")

        conversation = ChatConversation(
            messages=(
                ChatMessage(
                    timestamp=datetime(2026, 1, 15, 10, 30),
                    author="Ana",
                    content="PHOTO.jpg",
                    attachment_name="PHOTO.jpg",
                ),
            ),
            participants=("Ana",),
        )
        output_path = str(tmp_path / "test.pdf")
        generator = WhatsAppPdfGenerator()
        generator.generate(conversation, "Ana", output_path, str(tmp_path))

        with open(output_path, "rb") as f:
            pdf_bytes = f.read()
        assert b"/Annot" in pdf_bytes
        assert b"/URI" in pdf_bytes
