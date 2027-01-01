
from dataclasses import dataclass, field
from pathlib import Path

from app.ingestion.parser import parse_python, extract_imports

MAX_CHUNK_SIZE = 2000


@dataclass
class CodeChunk:
    chunk_type: str
    name: str
    content: str
    file_path: str
    start_line: int
    end_line: int
    qualified_name: str
    language: str = "python"
    imports: list[str] = field(default_factory=list)


def _create_chunk(
    node,
    chunk_type: str,
    name: str,
    content: str,
    file_path: str,
    imports: list[str],
    qualified_name: str,
) -> CodeChunk:
    """Create and return a CodeChunk with source location and metadata."""

    return CodeChunk(
        chunk_type=chunk_type,
        name=name,
        content=content,
        file_path=str(Path(file_path)),
        start_line=node.start_point.row + 1,
        end_line=node.end_point.row + 1,
        qualified_name=qualified_name,
        imports=imports.copy(),
    )


def _chunk_large_class(
    node,
    definition,
    file_path: str,
    imports: list[str],
) -> list[CodeChunk]:
    """Split an oversized class into method-level chunks."""

    body = definition.child_by_field_name("body")

    if body is None:
        return []

    class_name = definition.child_by_field_name("name").text.decode("utf-8")

    first_method = next(
        (
            child for child in body.named_children
            if child.type in {"function_definition", "decorated_definition"}
            and (
                child.type == "function_definition"
                or any(
                    nested.type == "function_definition"
                    for nested in child.named_children
                )
            )
        ),
        None,
    )

    if first_method is None:
        return []

    # Preserve the class declaration and all statements before its first method.
    class_context = node.text[
        :first_method.start_byte - node.start_byte
    ].decode("utf-8")

    chunks = []

    for method_node in body.named_children:
        method_definition = method_node

        if method_node.type == "decorated_definition":
            method_definition = next(
                (
                    child for child in method_node.named_children
                    if child.type == "function_definition"
                ),
                None,
            )

        if method_definition is None or method_definition.type != "function_definition":
            continue

        method_name = method_definition.child_by_field_name("name").text.decode("utf-8")

        chunks.append(
            _create_chunk(
                node=method_node,
                chunk_type="function_definition",
                name=method_name,
                content=class_context + method_node.text.decode("utf-8"),
                file_path=file_path,
                imports=imports,
                qualified_name=f"{class_name}.{method_name}",
            )
        )

    return chunks


def chunk_python_file(source: str, file_path: str) -> list[CodeChunk]:
    """Split Python source into chunks while handling oversized classes."""

    tree = parse_python(source)
    chunks = []

    imports = [
        item["code"]
        for item in extract_imports(tree)
    ]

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
        name = name_node.text.decode("utf-8")
        content = node.text.decode("utf-8")

        if (
            definition.type == "class_definition"
            and len(content) > MAX_CHUNK_SIZE
        ):
            class_chunks = _chunk_large_class(
                node=node,
                definition=definition,
                file_path=file_path,
                imports=imports,
            )

            if class_chunks:
                chunks.extend(class_chunks)
                continue

        chunks.append(
            _create_chunk(
                node=node,
                chunk_type=definition.type,
                name=name,
                content=content,
                file_path=file_path,
                imports=imports,
                qualified_name=name,
            )
        )

    return chunks
