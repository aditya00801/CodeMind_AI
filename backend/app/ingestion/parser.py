
from tree_sitter import Language, Parser
import tree_sitter_python


python_language = Language(tree_sitter_python.language())
parser = Parser(python_language)


def parse_python(source: str):
    """Parse Python source code and return the syntax tree."""

    source_bytes = source.encode("utf-8")
    return parser.parse(source_bytes)

def extract_definitions(tree):
    """Extract class and function definitions from a syntax tree."""

    definitions = []

    def traverse(node):
        if node.type in {"class_definition", "function_definition"}:
            name_node = node.child_by_field_name("name")

            definitions.append({
                "type": node.type,
                "name": name_node.text.decode("utf-8"),
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
            })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)
    return definitions

def extract_imports(tree):
    """Extract import statements from a syntax tree."""

    imports = []

    def traverse(node):
        if node.type in {"import_statement", "import_from_statement"}:
            imports.append({
                "type": node.type,
                "code": node.text.decode("utf-8"),
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
            })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)
    return imports

def extract_function_calls(tree):
    """Extract function and method calls from a Python syntax tree."""

    calls = []

    def traverse(node):
        if node.type == "call":
            function_node = node.child_by_field_name("function")

            calls.append({
                "name": function_node.text.decode("utf-8"),
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
            })

        for child in node.children:
            traverse(child)

    traverse(tree.root_node)
    return calls