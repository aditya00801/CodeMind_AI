from app.ingestion.parser import parse_python, extract_definitions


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