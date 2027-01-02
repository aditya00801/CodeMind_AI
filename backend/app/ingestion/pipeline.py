
import logging
import tokenize

from app.ingestion.scanner import scan_repository
from app.ingestion.chunker import chunk_python_file, CodeChunk


logger = logging.getLogger(__name__)


def ingest_repository(repo_path: str) -> list[CodeChunk]:
    """Scan a repository and generate code chunks from Python files."""

    files = scan_repository(repo_path)
    chunks = []

    for file in files:
        try:
            with tokenize.open(file.absolute_path) as source_file:
                source = source_file.read()
        except (OSError, UnicodeError, SyntaxError, LookupError) as error:
            logger.warning("Skipping unreadable file %s: %s", file.relative_path, error)
            continue

        file_chunks = chunk_python_file(
            source=source,
            file_path=str(file.relative_path),
        )

        chunks.extend(file_chunks)

    return chunks
