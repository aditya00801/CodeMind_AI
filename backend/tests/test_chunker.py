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