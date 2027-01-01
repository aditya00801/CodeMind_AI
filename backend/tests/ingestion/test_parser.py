from app.ingestion.parser import (
    parse_python,
    extract_definitions,
    extract_imports,
    extract_function_calls,
)


def test_parse_python():
    source = """
def greet(name):
    return f"Hello {name}"
"""

    tree = parse_python(source)

    assert tree.root_node.type == "module"
    assert not tree.root_node.has_error


def test_extract_definitions():
    source = """
class User:
    def greet(self, name):
        return name
"""

    tree = parse_python(source)
    definitions = extract_definitions(tree)

    assert len(definitions) == 2
    assert definitions[0]["type"] == "class_definition"
    assert definitions[0]["name"] == "User"
    assert definitions[1]["type"] == "function_definition"
    assert definitions[1]["name"] == "greet"


def test_extract_imports():
    source = """
import os
import numpy as np
from pathlib import Path
from fastapi import FastAPI
"""

    tree = parse_python(source)
    imports = extract_imports(tree)

    assert len(imports) == 4
    assert imports[0]["code"] == "import os"
    assert imports[1]["code"] == "import numpy as np"
    assert imports[2]["code"] == "from pathlib import Path"
    assert imports[3]["code"] == "from fastapi import FastAPI"

def test_extract_function_calls():
    source = """
user = get_user(user_id)
result = model.predict(data)
print(result)
"""

    tree = parse_python(source)
    calls = extract_function_calls(tree)

    assert len(calls) == 3
    assert calls[0]["name"] == "get_user"
    assert calls[1]["name"] == "model.predict"
    assert calls[2]["name"] == "print"

def test_parse_empty_source():
    tree = parse_python("")

    assert tree.root_node.type == "module"
    assert not tree.root_node.has_error
def test_extract_nested_and_decorated_definitions():
    source = """
@staticmethod
def outer():
    def inner():
        pass
"""

    tree = parse_python(source)
    definitions = extract_definitions(tree)

    assert [item["name"] for item in definitions] == ["outer", "inner"]

def test_extract_definitions_with_invalid_syntax():
    source = "def broken(:"

    tree = parse_python(source)
    definitions = extract_definitions(tree)

    assert tree.root_node.has_error
    assert len(definitions) == 1
    assert definitions[0]["name"] == "broken"