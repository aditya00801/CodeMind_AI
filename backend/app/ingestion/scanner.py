
from dataclasses import dataclass
from pathlib import Path
import os


IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".pytest_cache",
}

SUPPORTED_EXTENSIONS = {".py"}
MAX_FILE_SIZE = 5 * 1024 * 1024


@dataclass
class FileMetadata:
    absolute_path: Path
    relative_path: Path
    extension: str
    size_bytes: int


def scan_repository(repo_path: str) -> list[FileMetadata]:
    """Scan a repository and collect metadata for supported files."""

    root = Path(repo_path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"Repository not found: {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    files = []

    for current_root, dirs, filenames in os.walk(root):
        dirs[:] = [
            directory
            for directory in dirs
            if directory not in IGNORE_DIRS
            and not directory.startswith(".")
        ]

        for filename in filenames:
            if filename.startswith("."):
                continue

            path = Path(current_root) / filename

            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            try:
                size_bytes = path.stat().st_size
            except OSError:
                continue

            if size_bytes > MAX_FILE_SIZE:
                continue

            files.append(
                FileMetadata(
                    absolute_path=path,
                    relative_path=path.relative_to(root),
                    extension=path.suffix.lower(),
                    size_bytes=size_bytes,
                )
            )

    return sorted(files, key=lambda file: file.relative_path)
