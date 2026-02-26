from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Protocol

from models import ChatConversation, ChatMessage, SYSTEM_AUTHOR


_ENCRYPTION_KEYWORDS = [
    "cifrados de extremo a extremo",
    "end-to-end encrypted",
    "messages and calls are end-to-end encrypted",
]

_ATTACHMENT_PATTERN = re.compile(r"<adjunto:\s*(.+?)>")

_UNICODE_INVISIBLE = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]")


class ChatParser(Protocol):
    def parse(self, content: str) -> ChatConversation: ...


_WHATSAPP_PATTERNS = [
    # [DD/MM/YY, HH:MM:SS] Author: Message
    re.compile(
        r"^\[(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2}:\d{2})\]\s+(.+?):\s(.+)$"
    ),
    # DD/MM/YY, HH:MM - Author: Message (some Android exports)
    re.compile(
        r"^(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2})\s*-\s*(.+?):\s(.+)$"
    ),
]

_SYSTEM_PATTERNS = [
    # [DD/MM/YY, HH:MM:SS] System message (no colon-separated author)
    re.compile(
        r"^\[(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2}:\d{2})\]\s+(.+)$"
    ),
    # DD/MM/YY, HH:MM - System message
    re.compile(
        r"^(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2})\s*-\s*(.+)$"
    ),
]

_DATE_FORMATS = [
    "%d/%m/%y %H:%M:%S",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%y %H:%M",
    "%d/%m/%Y %H:%M",
    "%m/%d/%y %H:%M:%S",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%y %H:%M",
    "%m/%d/%Y %H:%M",
]


class WhatsAppChatParser:

    def parse(self, content: str) -> ChatConversation:
        lines = self._sanitize_lines(content)
        messages = self._parse_lines(lines)
        participants = self._extract_participants(messages)
        return ChatConversation(
            messages=tuple(messages),
            participants=tuple(participants),
        )

    def _sanitize_lines(self, content: str) -> list[str]:
        raw_lines = content.splitlines()
        return [
            self._sanitize_line(line)
            for line in raw_lines
        ]

    def _sanitize_line(self, line: str) -> str:
        line = unicodedata.normalize("NFC", line)
        line = _UNICODE_INVISIBLE.sub("", line)
        return line.strip("\r")

    def _parse_lines(self, lines: list[str]) -> list[ChatMessage]:
        messages: list[ChatMessage] = []

        for line in lines:
            user_message = self._try_parse_user_message(line)
            if user_message is not None:
                messages.append(user_message)
                continue

            system_message = self._try_parse_system_message(line)
            if system_message is not None:
                messages.append(system_message)
                continue

            self._append_continuation_line(messages, line)

        return messages

    def _try_parse_user_message(self, line: str) -> ChatMessage | None:
        for pattern in _WHATSAPP_PATTERNS:
            match = pattern.match(line)
            if match:
                date_str, time_str, author, content = match.groups()
                if self._is_encryption_notice(content):
                    return None
                timestamp = self._parse_datetime(date_str, time_str)
                attachment_name, content = self._extract_attachment(content)
                return ChatMessage(
                    timestamp=timestamp,
                    author=author.strip(),
                    content=content,
                    is_system=False,
                    attachment_name=attachment_name,
                )
        return None

    def _try_parse_system_message(self, line: str) -> ChatMessage | None:
        for pattern in _SYSTEM_PATTERNS:
            match = pattern.match(line)
            if match:
                date_str, time_str, content = match.groups()
                if self._is_encryption_notice(content):
                    return None
                timestamp = self._parse_datetime(date_str, time_str)
                return ChatMessage(
                    timestamp=timestamp,
                    author=SYSTEM_AUTHOR,
                    content=content,
                    is_system=True,
                )
        return None

    def _append_continuation_line(
        self, messages: list[ChatMessage], line: str
    ) -> None:
        if not messages or not line.strip():
            return

        last = messages[-1]
        continued = ChatMessage(
            timestamp=last.timestamp,
            author=last.author,
            content=last.content + "\n" + line,
            is_system=last.is_system,
        )
        messages[-1] = continued

    def _parse_datetime(self, date_str: str, time_str: str) -> datetime:
        combined = f"{date_str} {time_str}"
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(combined, fmt)
            except ValueError:
                continue
        raise ValueError(f"No se pudo parsear la fecha: {combined}")

    def _extract_participants(self, messages: list[ChatMessage]) -> list[str]:
        seen: set[str] = set()
        participants: list[str] = []
        for message in messages:
            if message.is_system:
                continue
            if message.author not in seen:
                seen.add(message.author)
                participants.append(message.author)
        return participants

    def _is_encryption_notice(self, content: str) -> bool:
        content_lower = content.lower()
        return any(
            keyword in content_lower for keyword in _ENCRYPTION_KEYWORDS
        )

    def _extract_attachment(self, content: str) -> tuple[str, str]:
        match = _ATTACHMENT_PATTERN.search(content)
        if not match:
            return "", content
        filename = match.group(1)
        clean_name = re.sub(r"^\d+-", "", filename)
        prefix = content[:match.start()].strip()
        display_content = prefix if prefix else clean_name
        return clean_name, display_content
