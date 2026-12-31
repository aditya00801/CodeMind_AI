
from tree_sitter import Language, Parser
import tree_sitter_python


python_language = Language(tree_sitter_python.language())
parser = Parser(python_language)


def parse_python(source: str):
    """Parse Python source code and return the syntax tree."""

    source_bytes = source.encode("utf-8")
    return parser.parse(source_bytes)
