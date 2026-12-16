"""AdaTree - the tree of an Ada source, read by tree-sitter with the Ada grammar (Python packages tree-sitter and tree-sitter-ada, both MIT) inside this program: a library call, no process, no file written.
The tree is only structure: where a subprogram, a package, an if, a case or a loop begins and ends, which tokens it holds (is, begin, then, end ...) and which statements stand inside it. Comments are left out of it (AdaScan reads them), and the text of every row comes from the lines of the source (AdaToFlow), never from the tree.
tree-sitter always returns a tree; a text it could not read has error nodes in it. That is refused here (SyntaxProblem) with the line, the column and the line of the file: no tree with holes is ever walked.
The libraries are imported when the first tree is asked for, so a computer that does not have them is asked to install them (Needs.py, Install.py) and does not get a traceback."""

COMMENT = "comment"
ERROR = "ERROR"


class SyntaxProblem(Exception):
    """The text is not Ada the grammar can read; the message names the line and the column."""


class Tree:
    """The tree of a text, with the line of every node. Lines count from 1."""

    def __init__(self, root, lines):
        self.root = root
        self.lines = lines  #   the lines of the text, to turn a byte column into a character column

    @staticmethod
    def first_line(node):
        return node.start_point[0] + 1

    @staticmethod
    def last_line(node):
        row = node.end_point[0]
        if node.end_point[1] == 0 and row > node.start_point[0]:
            row -= 1  #   a node that ends at the start of a line ends on the line before
        return row + 1

    def column(self, line, point):
        """The character column in `line` of a tree point (tree-sitter counts bytes)."""
        raw = self.lines[line - 1].encode("utf-8")
        return len(raw[: point[1]].decode("utf-8", errors="ignore"))

    @staticmethod
    def named(node):
        """The named children of a node that are not comments: the statements, declarations and parts inside it."""
        return [child for child in node.children if child.is_named and child.type != COMMENT]

    @staticmethod
    def token(node, word):
        """The first child of the node that is the word (is, begin, then, end ...), not a named part; None when there is none."""
        for child in node.children:
            if not child.is_named and child.type == word:
                return child
        return None

    @staticmethod
    def tokens(node, word):
        return [child for child in node.children if not child.is_named and child.type == word]

    @staticmethod
    def part(node, name):
        """The first named child of this type; None when there is none."""
        for child in node.children:
            if child.is_named and child.type == name:
                return child
        return None

    @staticmethod
    def parts(node, name):
        return [child for child in node.children if child.is_named and child.type == name]


def first_error(node):
    """The first error node (an ERROR or a missing token) in document order, the deepest one when errors stand inside errors, so the line named is the line where the text goes wrong; None when there is none."""
    for child in node.children:
        found = first_error(child)
        if found is not None:
            return found
    if node.type == ERROR or node.is_missing:
        return node
    return None


def parse(text):
    """The Tree of the text. SyntaxProblem when the grammar cannot read it; an empty text is an empty Tree."""
    import tree_sitter_ada  #   here, after the check of what is installed
    from tree_sitter import Language, Parser

    lines = text.split("\n")
    root = Parser(Language(tree_sitter_ada.language())).parse(text.encode("utf-8")).root_node
    if root.has_error:
        bad = first_error(root) or root
        line, end = bad.start_point[0] + 1, Tree.last_line(bad)
        shown = lines[line - 1].strip() if line <= len(lines) else ""
        where = "line %d" % line if end == line else "lines %d to %d" % (line, end)  #   tree-sitter marks the region it could not read; the break is somewhere in it
        raise SyntaxProblem("Syntax error at %s, column %d: %s" % (where, bad.start_point[1] + 1, shown))
    return Tree(root, lines)


def shape(tree):
    """The kinds of the named nodes of the tree, in order: what a text says about its structure, whatever its spacing. Comments are left out."""
    names = []
    stack = [tree.root]
    while stack:
        node = stack.pop()
        if node.is_named and node.type != COMMENT:
            names.append(node.type)
        stack.extend(reversed(node.children))
    return names
