from app.ingestion.pipeline import ingest_repository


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