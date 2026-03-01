from __future__ import annotations

import html
import os
from typing import Protocol

from pypdf import PdfWriter
from pypdf.generic import FloatObject
from weasyprint import HTML

from models import ChatConversation, ChatMessage


class PdfGenerator(Protocol):
    def generate(
        self, conversation: ChatConversation, owner: str, output_path: str,
        media_dir: str = "",
    ) -> None: ...


_CSS = """
@page {
    size: A4;
    margin: 20mm;
}

body {
    font-family: Helvetica, Arial, "Noto Sans", sans-serif,
                 "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji";
    font-size: 10pt;
    line-height: 1.4;
    margin: 0;
    padding: 0 16px;
    background: #E5DDD5;
    text-align: left;
}

.date-separator {
    text-align: center;
    margin: 12px 0;
}

.date-chip {
    display: inline-block;
    background: #E1F0FA;
    color: #4A4A4A;
    font-size: 8.5pt;
    font-weight: bold;
    padding: 4px 14px;
    border-radius: 12px;
}

.bubble-row {
    display: flex;
    margin: 3px 0;
    page-break-inside: avoid;
}

.bubble-row.owner {
    justify-content: flex-end;
}

.bubble-row.other {
    justify-content: flex-start;
}

.bubble {
    max-width: 65%;
    padding: 6px 10px 4px 10px;
    border-radius: 8px;
    position: relative;
    word-wrap: break-word;
    overflow-wrap: break-word;
}

.bubble.owner {
    background: #DCF8C6;
}

.bubble.other {
    background: #FFFFFF;
    border: 0.5px solid #D5D5D5;
}

.bubble .author {
    font-size: 8pt;
    font-weight: bold;
    color: #075E54;
    margin-bottom: 2px;
}

.bubble .content {
    color: #111111;
    white-space: pre-wrap;
}

.bubble .time {
    text-align: right;
    font-size: 7.5pt;
    color: #999999;
    margin-top: 2px;
}

.bubble .continuation {
    font-style: italic;
    color: #888888;
    font-size: 9pt;
}

.system-message {
    text-align: center;
    margin: 6px 0;
}

.system-chip {
    display: inline-block;
    background: #FFF9C4;
    color: #8C8C8C;
    font-size: 8pt;
    padding: 4px 12px;
    border-radius: 8px;
    max-width: 70%;
}

.attachment-card {
    background: #F5F0E8;
    border: 0.5px solid #D4C9B8;
    border-radius: 6px;
    padding: 8px 10px;
    margin-top: 4px;
}

.attachment-card .filename {
    font-weight: bold;
    font-size: 9.5pt;
    color: #111111;
}

.attachment-card .filename a {
    color: #075E54;
    text-decoration: none;
}

.attachment-card .fileinfo {
    font-size: 7.5pt;
    color: #999999;
    margin-top: 2px;
}
"""

_MAX_CHARS_PER_BUBBLE = 3000


class WhatsAppPdfGenerator:

    def generate(
        self, conversation: ChatConversation, owner: str, output_path: str,
        media_dir: str = "",
    ) -> None:
        body_html = self._build_html(conversation, owner, media_dir)
        full_html = self._wrap_in_page(body_html)
        base_url = media_dir if media_dir else None
        doc = HTML(string=full_html, base_url=base_url).render()
        doc.write_pdf(output_path)
        if media_dir:
            self._inject_links(output_path, doc)

    def _wrap_in_page(self, body: str) -> str:
        return (
            "<!DOCTYPE html><html><head>"
            "<meta charset='utf-8'>"
            f"<style>{_CSS}</style>"
            "</head><body>"
            f"{body}"
            "</body></html>"
        )

    def _build_html(
        self, conversation: ChatConversation, owner: str, media_dir: str = "",
    ) -> str:
        parts: list[str] = []
        current_date_key: str | None = None

        for message in conversation.messages:
            if message.date_key != current_date_key:
                parts.append(self._date_separator_html(message.date_display))
                current_date_key = message.date_key

            if message.is_system:
                parts.append(self._system_message_html(message))
            elif message.has_attachment:
                is_owner = message.author == owner
                parts.append(
                    self._attachment_bubble_html(message, is_owner, media_dir)
                )
            else:
                is_owner = message.author == owner
                bubbles = self._message_bubbles_html(message, is_owner)
                parts.extend(bubbles)

        return "\n".join(parts)

    def _date_separator_html(self, date_text: str) -> str:
        escaped = html.escape(date_text)
        return (
            f'<div class="date-separator">'
            f'<span class="date-chip">{escaped}</span>'
            f'</div>'
        )

    def _system_message_html(self, message: ChatMessage) -> str:
        escaped = html.escape(message.content)
        return (
            f'<div class="system-message">'
            f'<span class="system-chip">{escaped}</span>'
            f'</div>'
        )

    def _message_bubbles_html(
        self, message: ChatMessage, is_owner: bool
    ) -> list[str]:
        chunks = self._split_long_message(message.content)
        side = "owner" if is_owner else "other"
        bubbles: list[str] = []

        for i, chunk in enumerate(chunks):
            is_continuation = i > 0
            author_label = html.escape(message.author)
            if is_continuation:
                author_label += ' <span class="continuation">(cont.)</span>'

            content = html.escape(chunk)
            time_str = html.escape(message.time_display)

            bubble = (
                f'<div class="bubble-row {side}">'
                f'<div class="bubble {side}">'
                f'<div class="author">{author_label}</div>'
                f'<div class="content">{content}</div>'
                f'<div class="time">{time_str}</div>'
                f'</div></div>'
            )
            bubbles.append(bubble)

        return bubbles

    def _attachment_bubble_html(
        self, message: ChatMessage, is_owner: bool, media_dir: str = "",
    ) -> str:
        side = "owner" if is_owner else "other"
        author = html.escape(message.author)
        filename = html.escape(message.attachment_name)
        time_str = html.escape(message.time_display)

        if media_dir and os.path.isfile(
            os.path.join(media_dir, message.attachment_name)
        ):
            filename_html = (
                f'<a href="./_multimedia/{html.escape(message.attachment_name)}">'
                f'📎 {filename}</a>'
            )
        else:
            filename_html = f'📎 {filename}'

        info_html = ""
        if message.content != message.attachment_name:
            info = html.escape(message.content)
            info_html = f'<div class="fileinfo">{info}</div>'

        return (
            f'<div class="bubble-row {side}">'
            f'<div class="bubble {side}">'
            f'<div class="author">{author}</div>'
            f'<div class="attachment-card">'
            f'<div class="filename">{filename_html}</div>'
            f'{info_html}'
            f'</div>'
            f'<div class="time">{time_str}</div>'
            f'</div></div>'
        )

    def _split_long_message(self, content: str) -> list[str]:
        if len(content) <= _MAX_CHARS_PER_BUBBLE:
            return [content]

        chunks: list[str] = []
        remaining = content
        while remaining:
            if len(remaining) <= _MAX_CHARS_PER_BUBBLE:
                chunks.append(remaining)
                break

            split_at = remaining.rfind("\n", 0, _MAX_CHARS_PER_BUBBLE)
            if split_at == -1:
                split_at = remaining.rfind(" ", 0, _MAX_CHARS_PER_BUBBLE)
            if split_at == -1:
                split_at = _MAX_CHARS_PER_BUBBLE

            chunks.append(remaining[:split_at])
            remaining = remaining[split_at:].lstrip("\n")

        return chunks if chunks else [content]

    def _inject_links(self, pdf_path: str, doc) -> None:
        writer = PdfWriter(clone_from=pdf_path)

        for pdf_page in writer.pages:
            annots = pdf_page.get("/Annots")
            if not annots:
                continue
            for annot_ref in annots:
                annot = annot_ref.get_object()
                if annot.get("/Subtype") != "/Link":
                    continue
                rect = annot.get("/Rect")
                if not rect or len(rect) < 4:
                    continue
                y1 = float(rect[1])
                y2 = float(rect[3])
                if y1 > y2:
                    rect[1] = FloatObject(y2)
                    rect[3] = FloatObject(y1)

        with open(pdf_path, "wb") as f:
            writer.write(f)
