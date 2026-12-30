
from app.ingestion.scanner import scan_repository


def test_scan_repository(tmp_path):
    (tmp_path / "main.py").write_text("print('hello')")

    ignored_dir = tmp_path / ".venv"
    ignored_dir.mkdir()
    (ignored_dir / "ignored.py").write_text("print('ignored')")

    (tmp_path / "notes.txt").write_text("Not Python")

    result = scan_repository(str(tmp_path))

    assert len(result) == 1
    assert result[0].name == "main.py"
