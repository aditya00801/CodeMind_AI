
from app.ingestion.parser import parse_python


def test_parse_python():
    source = """
def greet(name):
    return f"Hello {name}"
"""

    tree = parse_python(source)

    assert tree.root_node.type == "module"
    assert not tree.root_node.has_error
