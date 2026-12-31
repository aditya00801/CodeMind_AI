from app.ingestion.scanner import scan_repository
from app.ingestion.chunker import chunk_python_file, CodeChunk


def ingest_repository(repo_path: str) -> list[CodeChunk]:
    """Scan a repository and generate code chunks from Python files."""

    files = scan_repository(repo_path)
    chunks = []

    for file in files:
        source = file.absolute_path.read_text(encoding="utf-8")

        file_chunks = chunk_python_file(
            source=source,
            file_path=str(file.relative_path),
        )

        chunks.extend(file_chunks)

    return chunks