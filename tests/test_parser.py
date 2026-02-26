import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from parser import WhatsAppChatParser


class TestParseSingleMessage:

    def test_extracts_author(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        assert conversation.messages[0].author == "Ana García"

    def test_extracts_content(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        assert conversation.messages[0].content == "Hola, ¿qué tal?"

    def test_extracts_timestamp(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        msg = conversation.messages[0]
        assert msg.time_display == "10:30"

    def test_not_system_message(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        assert not conversation.messages[0].is_system


class TestParseMultilineMessage:

    def test_continuation_appended_to_previous(self, sample_chat_multiline):
        conversation = WhatsAppChatParser().parse(sample_chat_multiline)
        first = conversation.messages[0]
        assert "Segunda línea" in first.content
        assert "Tercera línea" in first.content

    def test_message_count(self, sample_chat_multiline):
        conversation = WhatsAppChatParser().parse(sample_chat_multiline)
        assert conversation.message_count == 2


class TestParseSystemMessage:

    def test_detected_as_system(self, sample_chat_with_system):
        conversation = WhatsAppChatParser().parse(sample_chat_with_system)
        assert conversation.messages[0].is_system

    def test_system_has_no_author(self, sample_chat_with_system):
        conversation = WhatsAppChatParser().parse(sample_chat_with_system)
        assert conversation.messages[0].author == ""


class TestParseMultipleParticipants:

    def test_extracts_unique_participants(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        assert len(conversation.participants) == 2
        assert "Ana García" in conversation.participants
        assert "Pedro López" in conversation.participants

    def test_preserves_order(self, sample_chat_ios):
        conversation = WhatsAppChatParser().parse(sample_chat_ios)
        assert conversation.participants[0] == "Ana García"
        assert conversation.participants[1] == "Pedro López"


class TestParseDateChange:

    def test_different_dates(self, sample_chat_date_change):
        conversation = WhatsAppChatParser().parse(sample_chat_date_change)
        assert conversation.messages[0].date_key != conversation.messages[1].date_key

    def test_date_display(self, sample_chat_date_change):
        conversation = WhatsAppChatParser().parse(sample_chat_date_change)
        assert conversation.messages[0].date_display == "15 de enero de 2026"
        assert conversation.messages[1].date_display == "16 de enero de 2026"


class TestParseEmptyContent:

    def test_empty_string(self):
        conversation = WhatsAppChatParser().parse("")
        assert conversation.is_empty

    def test_no_participants(self):
        conversation = WhatsAppChatParser().parse("")
        assert len(conversation.participants) == 0


class TestParseAndroidFormat:

    def test_parses_android_format(self, sample_chat_android):
        conversation = WhatsAppChatParser().parse(sample_chat_android)
        assert conversation.message_count == 2
        assert conversation.messages[0].author == "Ana García"


class TestEncryptionNoticeFiltered:

    def test_encryption_message_ignored(self, sample_chat_with_encryption):
        conversation = WhatsAppChatParser().parse(sample_chat_with_encryption)
        assert conversation.message_count == 1
        assert conversation.messages[0].content == "Hola a todos"


class TestInvisibleCharactersSanitized:

    def test_parses_lines_with_lrm(self, sample_chat_with_invisible_chars):
        conversation = WhatsAppChatParser().parse(sample_chat_with_invisible_chars)
        assert conversation.message_count == 2
        assert conversation.messages[0].author == "Ana García"

    def test_messages_not_merged(self, sample_chat_with_invisible_chars):
        conversation = WhatsAppChatParser().parse(sample_chat_with_invisible_chars)
        assert conversation.messages[0].content == "Hola"
        assert conversation.messages[1].has_attachment


class TestAttachmentFormatting:

    def test_attachment_with_description(self, sample_chat_with_attachment):
        conversation = WhatsAppChatParser().parse(sample_chat_with_attachment)
        msg = conversation.messages[0]
        assert msg.has_attachment
        assert msg.attachment_name == "DOCUMENTO.pdf"
        assert "DOCUMENTO.pdf" in msg.content
        assert "<adjunto:" not in msg.content

    def test_bare_attachment(self, sample_chat_with_photo_attachment):
        conversation = WhatsAppChatParser().parse(sample_chat_with_photo_attachment)
        msg = conversation.messages[0]
        assert msg.has_attachment
        assert msg.attachment_name == "PHOTO-2025-08-27.jpg"
        assert "<adjunto:" not in msg.content


class TestCombiningAccentsNormalized:

    def test_combining_accents_converted_to_precomposed(
        self, sample_chat_with_combining_accents
    ):
        conversation = WhatsAppChatParser().parse(
            sample_chat_with_combining_accents
        )
        content = conversation.messages[0].content
        assert "Ó" in content  # precomposed, not O + U+0301
        assert "Á" in content
        assert "\u0301" not in content  # no combining accents remain
