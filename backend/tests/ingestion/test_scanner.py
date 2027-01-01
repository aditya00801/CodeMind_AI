
import pytest

from app.ingestion.scanner import scan_repository


def test_scan_repository(tmp_path):
    (tmp_path / "main.py").write_text("print('hello')")

    ignored_dir = tmp_path / ".venv"
    ignored_dir.mkdir()
    (ignored_dir / "ignored.py").write_text("print('ignored')")

    (tmp_path / "notes.txt").write_text("Not Python")

    result = scan_repository(str(tmp_path))

    assert len(result) == 1
    assert result[0].relative_path.as_posix() == "main.py"
    assert result[0].extension == ".py"
    assert result[0].size_bytes > 0


def test_scan_nested_directories(tmp_path):
    nested_dir = tmp_path / "src" / "utils"
    nested_dir.mkdir(parents=True)
    (nested_dir / "helper.py").write_text("def helper(): pass")

    result = scan_repository(str(tmp_path))

    assert len(result) == 1
    assert result[0].relative_path.as_posix() == "src/utils/helper.py"


def test_ignore_hidden_files_and_directories(tmp_path):
    (tmp_path / ".hidden.py").write_text("print('hidden')")

    hidden_dir = tmp_path / ".config"
    hidden_dir.mkdir()
    (hidden_dir / "settings.py").write_text("DEBUG = True")

    result = scan_repository(str(tmp_path))

    assert result == []


def test_ignore_large_files(tmp_path):
    large_file = tmp_path / "large.py"
    large_file.write_bytes(b"a" * (5 * 1024 * 1024 + 1))

    result = scan_repository(str(tmp_path))

    assert result == []


def test_missing_repository():
    with pytest.raises(FileNotFoundError):
        scan_repository("non_existing_repository")


def test_path_is_file(tmp_path):
    file_path = tmp_path / "main.py"
    file_path.write_text("print('hello')")

    with pytest.raises(NotADirectoryError):
        scan_repository(str(file_path))

def test_include_file_at_max_size(tmp_path):
    from app.ingestion.scanner import MAX_FILE_SIZE

    file_path = tmp_path / "max_size.py"
    file_path.write_bytes(b"a" * MAX_FILE_SIZE)

    result = scan_repository(str(tmp_path))

    assert len(result) == 1
    assert result[0].size_bytes == MAX_FILE_SIZE

def test_skip_inaccessible_file(tmp_path, monkeypatch):
    from pathlib import Path

    (tmp_path / "accessible.py").write_text("print('hello')")
    (tmp_path / "inaccessible.py").write_text("print('blocked')")

    original_stat = Path.stat

    def mock_stat(self, *args, **kwargs):
        if self.name == "inaccessible.py":
            raise PermissionError("Access denied")
        return original_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", mock_stat)

    result = scan_repository(str(tmp_path))

    assert len(result) == 1
    assert result[0].relative_path.name == "accessible.py"