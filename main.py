from app import WhatsAppToPDFApp
from converter import ChatToPdfConverter
from parser import WhatsAppChatParser
from pdf_generator import WhatsAppPdfGenerator


def main() -> None:
    parser = WhatsAppChatParser()
    generator = WhatsAppPdfGenerator()
    converter = ChatToPdfConverter(parser, generator)
    app = WhatsAppToPDFApp(converter)
    app.run()


if __name__ == "__main__":
    main()
