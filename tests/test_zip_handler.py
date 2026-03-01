import sys
import os
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from zip_handler import ZipHandler


def _create_test_zip(tmp_path, files: dict[str, str]) -> str:
    zip_path = str(tmp_path / "test_chat.zip")
    with zipfile.ZipFile(zip_path, "w") as zf:
        for name, content in files.items():
            zf.writestr(name, content)
    return zip_path


class TestExtractFindsTxt:

    def test_finds_txt_file(self, tmp_path):
        zip_path = _create_test_zip(tmp_path, {
            "_chat.txt": "[15/1/26, 10:30:00] Ana: Hola",
            "PHOTO-001.jpg": "fake image data",
        })
        handler = ZipHandler()
        contents = handler.extract(zip_path)

        assert contents.txt_path.endswith(".txt")
        assert os.path.exists(contents.txt_path)
        handler.cleanup(contents)

    def test_raises_when_no_txt(self, tmp_path):
        zip_path = _create_test_zip(tmp_path, {
            "PHOTO-001.jpg": "fake image data",
        })
        handler = ZipHandler()
        try:
            handler.extract(zip_path)
            assert False, "Should have raised FileNotFoundError"
        except FileNotFoundError:
            pass


class TestExtractListsMedia:

    def test_media_excludes_txt(self, tmp_path):
        zip_path = _create_test_zip(tmp_path, {
            "_chat.txt": "chat content",
            "PHOTO-001.jpg": "fake",
            "VIDEO-001.mp4": "fake",
        })
        handler = ZipHandler()
        contents = handler.extract(zip_path)

        filenames = [os.path.basename(f) for f in contents.media_files]
        assert "PHOTO-001.jpg" in filenames
        assert "VIDEO-001.mp4" in filenames
        assert "_chat.txt" not in filenames
        handler.cleanup(contents)

    def test_empty_media_list_when_only_txt(self, tmp_path):
        zip_path = _create_test_zip(tmp_path, {
            "_chat.txt": "chat content",
        })
        handler = ZipHandler()
        contents = handler.extract(zip_path)

        assert contents.media_files == []
        handler.cleanup(contents)


class TestRepackage:

    def test_creates_valid_zip_with_all_files(self, tmp_path):
        txt_file = tmp_path / "chat.txt"
        txt_file.write_text("chat content")

        pdf_file = tmp_path / "chat.pdf"
        pdf_file.write_text("fake pdf")

        media_file = tmp_path / "PHOTO.jpg"
        media_file.write_text("fake image")

        output_zip = str(tmp_path / "output.zip")

        handler = ZipHandler()
        handler.repackage(
            str(txt_file), str(pdf_file), [str(media_file)], output_zip
        )

        assert os.path.exists(output_zip)
        with zipfile.ZipFile(output_zip, "r") as zf:
            names = zf.namelist()
            assert "chat.txt" in names
            assert "chat.pdf" in names
            assert "_multimedia/PHOTO.jpg" in names


class TestCleanup:

    def test_removes_temp_dir(self, tmp_path):
        zip_path = _create_test_zip(tmp_path, {
            "_chat.txt": "content",
        })
        handler = ZipHandler()
        contents = handler.extract(zip_path)

        assert os.path.isdir(contents.temp_dir)
        handler.cleanup(contents)
        assert not os.path.isdir(contents.temp_dir)
