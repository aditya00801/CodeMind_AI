from pathlib import Path

from app.ingestion.chunker import chunk_python_file


def test_chunk_python_file():
    source = """class User:
    def create_user(self, name):
        return name

def calculate_age(birth_year):
    return 2026 - birth_year
"""

    chunks = chunk_python_file(source, "app/models/user.py")

    assert len(chunks) == 2

    assert chunks[0].chunk_type == "class_definition"
    assert chunks[0].name == "User"
    assert "create_user" in chunks[0].content
    assert chunks[0].start_line == 1
    assert chunks[0].end_line == 3

    assert chunks[1].chunk_type == "function_definition"
    assert chunks[1].name == "calculate_age"
    assert chunks[1].start_line == 5
    assert chunks[1].end_line == 6

    assert chunks[0].file_path == str(Path("app/models/user.py"))


def test_chunk_python_file_without_definitions():
    source = "import os\nimport sys\n"

    chunks = chunk_python_file(source, "app/utils.py")

    assert chunks == []


def test_chunk_decorated_definitions():
    source = '''@staticmethod
def helper():
    return True

class User:
    @property
    def name(self):
        return "Aditya"
'''

    chunks = chunk_python_file(source, "app/models/user.py")

    assert len(chunks) == 2

    assert chunks[0].name == "helper"
    assert "@staticmethod" in chunks[0].content
    assert chunks[0].start_line == 1

    assert chunks[1].name == "User"
    assert "@property" in chunks[1].content
    assert "def name(self)" in chunks[1].content

def test_chunk_nested_function():
    source = """def outer():
    def inner():
        return True

    return inner()
"""

    chunks = chunk_python_file(source, "app/utils.py")

    assert len(chunks) == 1
    assert chunks[0].name == "outer"
    assert "def inner():" in chunks[0].content


def test_chunk_empty_file():
    chunks = chunk_python_file("", "app/empty.py")

    assert chunks == []

def test_chunk_metadata():
    source = """import os
from pathlib import Path

class User:
    pass

def calculate_age():
    return 25
"""

    chunks = chunk_python_file(source, "app/models/user.py")

    assert len(chunks) == 2

    for chunk in chunks:
        assert chunk.language == "python"
        assert chunk.file_path == str(Path("app/models/user.py"))
        assert chunk.imports == [
            "import os",
            "from pathlib import Path",
        ]

    assert chunks[0].name == "User"
    assert chunks[0].qualified_name == "User"

    assert chunks[1].name == "calculate_age"
    assert chunks[1].qualified_name == "calculate_age"

    # Each chunk should have an independent imports list.
    assert chunks[0].imports is not chunks[1].imports

def test_chunk_oversized_class():
    method_body = "        value = 1\n" * 70

    source = (
        "class LargeClass:\n"
        "    def first_method(self):\n"
        + method_body
        + "\n    def second_method(self):\n"
        + method_body
    )

    chunks = chunk_python_file(source, "app/models/large.py")

    assert len(chunks) == 2

    assert chunks[0].name == "first_method"
    assert chunks[0].qualified_name == "LargeClass.first_method"

    assert chunks[1].name == "second_method"
    assert chunks[1].qualified_name == "LargeClass.second_method"

    for chunk in chunks:
        assert "class LargeClass:" in chunk.content
        assert chunk.chunk_type == "function_definition"

def test_chunk_oversized_class_preserves_class_context():
    method_body = "        value = 1\n" * 70

    source = (
        'class LargeClass:\n'
        '    """Handles large operations."""\n'
        '    category = "processing"\n'
        '    MAX_RETRIES = 3\n'
        '\n'
        '    def first_method(self):\n'
        + method_body
        + '\n    def second_method(self):\n'
        + method_body
    )

    chunks = chunk_python_file(source, "app/models/large.py")

    assert len(chunks) == 2

    for chunk in chunks:
        assert '"""Handles large operations."""' in chunk.content
        assert 'category = "processing"' in chunk.content
        assert "MAX_RETRIES = 3" in chunk.content

    assert chunks[0].name == "first_method"
    assert chunks[1].name == "second_method"

def test_oversized_class_preserves_decorated_methods():
    method_body = "        value = 1\n" * 70

    source = (
        "class LargeClass:\n"
        "    category = 'processing'\n\n"
        "    @staticmethod\n"
        "    def first_method():\n"
        + method_body
        + "\n    @classmethod\n"
        + "    def second_method(cls):\n"
        + method_body
    )

    chunks = chunk_python_file(source, "app/models/large.py")

    assert len(chunks) == 2
    assert "@staticmethod" in chunks[0].content
    assert "@classmethod" in chunks[1].content


def test_oversized_class_without_methods():
    source = (
        "class LargeClass:\n"
        + "    value = 1\n" * 500
    )

    chunks = chunk_python_file(source, "app/models/large.py")

    assert len(chunks) == 1
    assert chunks[0].name == "LargeClass"
    assert chunks[0].chunk_type == "class_definition"
    assert "value = 1" in chunks[0].content

def test_chunk_oversized_function():
    source = (
        "def large_function():\n"
        '    """A large function for testing."""\n'
        + "".join(
            f"    value_{i} = {i}\n"
            for i in range(500)
        )
    )

    chunks = chunk_python_file(source, "large.py")

    assert len(chunks) > 1
    assert all(chunk.chunk_type == "function_definition" for chunk in chunks)
    assert all(chunk.name == "large_function" for chunk in chunks)
    assert all(chunk.qualified_name == "large_function" for chunk in chunks)
    assert all("def large_function():" in chunk.content for chunk in chunks)
    assert all("A large function for testing." in chunk.content for chunk in chunks)


def test_chunk_oversized_decorated_function():
    source = (
        "@staticmethod\n"
        "def large_function():\n"
        '    """A decorated large function."""\n'
        + "".join(
            f"    value_{i} = {i}\n"
            for i in range(500)
        )
    )

    chunks = chunk_python_file(source, "large.py")

    assert len(chunks) > 1
    assert all("@staticmethod" in chunk.content for chunk in chunks)
    assert all("def large_function():" in chunk.content for chunk in chunks)
    assert all("A decorated large function." in chunk.content for chunk in chunks)

def test_oversized_function_with_single_large_statement():
    source = (
        "def large_function():\n"
        '    """A function with one large statement."""\n'
        "    if True:\n"
        + "".join(
            f"        value_{i} = {i}\n"
            for i in range(500)
        )
    )

    chunks = chunk_python_file(source, "large.py")

    assert len(chunks) == 1
    assert chunks[0].name == "large_function"
    assert "def large_function():" in chunks[0].content
    assert "if True:" in chunks[0].content
    assert "value_499 = 499" in chunks[0].content

def test_oversized_function_with_only_docstring():
    source = (
        "def large_function():\n"
        '    """'
        + ("This is a long docstring. " * 100)
        + '"""\n'
    )

    chunks = chunk_python_file(source, "large.py")

    assert len(chunks) == 1
    assert chunks[0].name == "large_function"
    assert "def large_function():" in chunks[0].content
    assert "This is a long docstring." in chunks[0].content

def test_oversized_function_line_metadata():
    source = (
        "def large_function():\n"
        '    """Large function."""\n'
        + "".join(
            f"    value_{i} = {i}\n"
            for i in range(500)
        )
    )

    chunks = chunk_python_file(source, "large.py")

    assert len(chunks) > 1
    assert all(chunk.start_line == 1 for chunk in chunks)
    assert all(chunk.end_line >= chunk.start_line for chunk in chunks)