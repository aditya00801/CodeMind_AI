from app.ingestion.pipeline import ingest_repository
import tokenize

def test_ingest_repository(tmp_path):
    source_file = tmp_path / "example.py"

    source_file.write_text(
        """class User:
    def greet(self):
        return "Hello"

def calculate():
    return 10
""",
        encoding="utf-8",
    )

    chunks = ingest_repository(str(tmp_path))

    assert len(chunks) == 2
    assert chunks[0].name == "User"
    assert chunks[1].name == "calculate"
    assert chunks[0].file_path == "example.py"


def test_ingest_empty_repository(tmp_path):
    chunks = ingest_repository(str(tmp_path))

    assert chunks == []

def test_ingest_file_with_encoding_declaration(tmp_path):
    source_file = tmp_path / "encoded.py"
    source_file.write_bytes(
        "# -*- coding: latin-1 -*-\ndef greet():\n    return 'caf\xe9'\n".encode("latin-1")
    )

    chunks = ingest_repository(str(tmp_path))

    assert len(chunks) == 1
    assert "café" in chunks[0].content

def test_skip_unreadable_file(tmp_path, monkeypatch):
    from pathlib import Path

    (tmp_path / "valid.py").write_text("def valid(): pass")
    (tmp_path / "unreadable.py").write_text("def invalid(): pass")

    original_open = tokenize.open

    def mock_open(path):
        if Path(path).name == "unreadable.py":
            raise PermissionError("Access denied")
        return original_open(path)

    monkeypatch.setattr(tokenize, "open", mock_open)

    chunks = ingest_repository(str(tmp_path))

    assert len(chunks) == 1
    assert chunks[0].name == "valid"