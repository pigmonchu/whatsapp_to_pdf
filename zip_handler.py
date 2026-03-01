from __future__ import annotations

import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from models import ZipContents


_MEDIA_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".mp4", ".3gp", ".mov", ".avi",
    ".mp3", ".ogg", ".opus", ".m4a",
    ".pdf", ".vcf", ".doc", ".docx",
}


class ZipHandler:

    def extract(self, zip_path: str) -> ZipContents:
        temp_dir = tempfile.mkdtemp(prefix="whatsapp_chat_")
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(temp_dir)

        txt_path = self._find_txt(temp_dir)
        media_dir = os.path.dirname(txt_path)
        media_files = self._list_media(media_dir, txt_path)

        return ZipContents(
            txt_path=txt_path,
            media_dir=media_dir,
            media_files=media_files,
            temp_dir=temp_dir,
        )

    def repackage(
        self,
        txt_path: str,
        pdf_path: str,
        media_files: list[str],
        output_zip_path: str,
    ) -> None:
        with zipfile.ZipFile(output_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(txt_path, os.path.basename(txt_path))
            zf.write(pdf_path, os.path.basename(pdf_path))
            for media_path in media_files:
                zf.write(media_path, f"_multimedia/{os.path.basename(media_path)}")

    def cleanup(self, zip_contents: ZipContents) -> None:
        if os.path.isdir(zip_contents.temp_dir):
            shutil.rmtree(zip_contents.temp_dir)

    def _find_txt(self, directory: str) -> str:
        for root, _dirs, files in os.walk(directory):
            for f in files:
                if f.lower().endswith(".txt"):
                    return os.path.join(root, f)
        raise FileNotFoundError(
            "No se encontró ningún fichero .txt en el ZIP"
        )

    def _list_media(self, directory: str, txt_path: str) -> list[str]:
        media: list[str] = []
        for entry in sorted(os.listdir(directory)):
            full_path = os.path.join(directory, entry)
            if full_path == txt_path or not os.path.isfile(full_path):
                continue
            ext = Path(entry).suffix.lower()
            if ext in _MEDIA_EXTENSIONS:
                media.append(full_path)
        return media
