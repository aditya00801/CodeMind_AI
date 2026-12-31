from dataclasses import dataclass
from pathlib import Path

from app.ingestion.parser import parse_python


@dataclass
class CodeChunk:
    chunk_type: str
    name: str
    content: str
    file_path: str
    start_line: int
    end_line: int


def chunk_python_file(source: str, file_path: str) -> list[CodeChunk]:
    """Split Python source into top-level class and function chunks."""

    tree = parse_python(source)
    chunks = []

    for node in tree.root_node.named_children:
        definition = node

        if node.type == "decorated_definition":
            definition = next(
                (
                    child for child in node.named_children
                    if child.type in {"class_definition", "function_definition"}
                ),
                None,
            )

        if definition is None or definition.type not in {
            "class_definition",
            "function_definition",
        }:
            continue

        name_node = definition.child_by_field_name("name")

        chunks.append(
            CodeChunk(
                chunk_type=definition.type,
                name=name_node.text.decode("utf-8"),
                content=node.text.decode("utf-8"),
                file_path=str(Path(file_path)),
                start_line=node.start_point.row + 1,
                end_line=node.end_point.row + 1,
            )
        )

    return chunks