import pytest
from datetime import datetime

from models import ChatMessage, ChatConversation


@pytest.fixture
def sample_chat_ios() -> str:
    return (
        "[15/1/26, 10:30:00] Ana García: Hola, ¿qué tal?\n"
        "[15/1/26, 10:31:15] Pedro López: ¡Bien! ¿Y tú?\n"
        "[15/1/26, 10:32:00] Ana García: Todo genial, gracias\n"
    )


@pytest.fixture
def sample_chat_android() -> str:
    return (
        "15/1/26, 10:30 - Ana García: Hola, ¿qué tal?\n"
        "15/1/26, 10:31 - Pedro López: ¡Bien! ¿Y tú?\n"
    )


@pytest.fixture
def sample_chat_multiline() -> str:
    return (
        "[15/1/26, 10:30:00] Ana García: Primera línea\n"
        "Segunda línea del mismo mensaje\n"
        "Tercera línea\n"
        "[15/1/26, 10:31:00] Pedro López: Otro mensaje\n"
    )


@pytest.fixture
def sample_chat_with_system() -> str:
    return (
        "[15/1/26, 10:00:00] Ana García creó el grupo\n"
        "[15/1/26, 10:01:00] Ana García: Hola a todos\n"
    )


@pytest.fixture
def sample_chat_date_change() -> str:
    return (
        "[15/1/26, 23:59:00] Ana García: Buenas noches\n"
        "[16/1/26, 08:00:00] Pedro López: Buenos días\n"
    )


@pytest.fixture
def sample_conversation() -> ChatConversation:
    return ChatConversation(
        messages=(
            ChatMessage(
                timestamp=datetime(2026, 1, 15, 10, 30),
                author="Ana García",
                content="Hola, ¿qué tal?",
            ),
            ChatMessage(
                timestamp=datetime(2026, 1, 15, 10, 31),
                author="Pedro López",
                content="¡Bien! ¿Y tú?",
            ),
            ChatMessage(
                timestamp=datetime(2026, 1, 15, 10, 32),
                author="Ana García",
                content="Todo genial, gracias",
            ),
        ),
        participants=("Ana García", "Pedro López"),
    )


@pytest.fixture
def long_message_text() -> str:
    return " ".join(["Texto de prueba repetido."] * 200)


@pytest.fixture
def sample_chat_with_encryption() -> str:
    return (
        "[15/1/26, 10:00:00] Ana García: \u200eLos mensajes y las llamadas están cifrados de extremo a extremo. Solo las personas en este chat pueden leerlos, escucharlos o compartirlos.\n"
        "[15/1/26, 10:01:00] Ana García: Hola a todos\n"
    )


@pytest.fixture
def sample_chat_with_invisible_chars() -> str:
    return (
        "\u200e[15/1/26, 10:30:00] Ana García: Hola\n"
        "\u200e[15/1/26, 10:31:00] Pedro López: \u200e<adjunto: 00000021-PHOTO.jpg>\n"
    )


@pytest.fixture
def sample_chat_with_attachment() -> str:
    return (
        "[15/1/26, 10:30:00] Ana García: DOCUMENTO.pdf • 2 páginas <adjunto: 00000035-DOCUMENTO.pdf>\n"
    )


@pytest.fixture
def sample_chat_with_photo_attachment() -> str:
    return (
        "[15/1/26, 10:30:00] Ana García: <adjunto: 00000021-PHOTO-2025-08-27.jpg>\n"
    )


@pytest.fixture
def sample_chat_with_combining_accents() -> str:
    # U+0301 combining acute accent after O and A (decomposed form)
    return (
        "[15/1/26, 10:30:00] Ana García: RECLAMACIO\u0301N SOFA\u0301.pdf\n"
    )


@pytest.fixture
def sample_attachment_conversation() -> ChatConversation:
    return ChatConversation(
        messages=(
            ChatMessage(
                timestamp=datetime(2026, 1, 15, 10, 30),
                author="Ana García",
                content="DOCUMENTO.pdf • 2 páginas",
                attachment_name="DOCUMENTO.pdf",
            ),
        ),
        participants=("Ana García",),
    )
