"""AdaScan - what the tree does not decide, read from the text of an Ada source: where the comments are.
The tree (tree-sitter-ada, AdaTree) says what a statement IS and on which lines it stands. The text of every row is the line of the source, so the comments are read here, once, character by character:
  comments   a `--` comment after code (trailing) and a `--` comment on a line of its own (standalone). Ada has no block comments.
Strings ("..." with "" inside for a quote) and character literals ('a') are skipped, so a `--` inside "a--b" is not a comment. A tick that follows a name or a closing bracket is an attribute (Integer'IMAGE), not a character literal.
Nothing here looks at the tree and nothing here writes a row. Lines count from 1. A column is a character of the line.
This is the character scan of Parser_SCAD (ScadScan) with the Ada comment mark, the Ada string rule and the character literal."""

import re

NEWLINES = re.compile(r"\r\n|\r|\n")
MARK = "--"


class Scan:
    def __init__(self, text):
        self.lines = NEWLINES.split(text)
        self.trailing = {}  #   line -> text after -- of a comment that follows code
        self.standalone = {}  #   line -> text after -- of a line that holds only a comment
        self.comment_col = {}  #   line -> column of the -- of both kinds
        Reader(self).read()

    def code_of(self, line):
        """The line as code: its comment cut off, white space at both ends removed."""
        text = self.lines[line - 1]
        cut = self.comment_col.get(line)
        if cut is not None and line in self.trailing:
            text = text[:cut]
        return text.strip()

    def body_of(self, line):
        """The line up to its trailing comment, white space at the right removed, the indentation kept (columns of the line stay true)."""
        text = self.lines[line - 1]
        cut = self.comment_col.get(line)
        if cut is not None and line in self.trailing:
            text = text[:cut]
        return text.rstrip()

    def indent(self, line):
        text = self.lines[line - 1]
        return len(text) - len(text.lstrip())


class Reader:
    """One pass over the lines. It only fills the Scan it is given."""

    def __init__(self, scan):
        self.scan = scan

    def read(self):
        for number, line in enumerate(self.scan.lines, 1):
            self.one_line(number, line)

    def one_line(self, number, line):
        i = 0
        code = False  #   code was seen on this line before position i
        while i < len(line):
            char = line[i]
            if char in " \t":
                i += 1
            elif line.startswith(MARK, i):
                self.comment(number, line, i, code)
                return
            elif char == '"':
                i = Reader.quoted(line, i)
                code = True
            elif char == "'" and Reader.is_character(line, i):
                i += 3
                code = True
            else:
                code = True
                i += 1

    def comment(self, number, line, i, code):
        text = line[i + len(MARK) :].rstrip()
        self.scan.comment_col[number] = i
        if code:
            self.scan.trailing[number] = text
        else:
            self.scan.standalone[number] = text

    @staticmethod
    def is_character(line, i):
        """True when the tick at `i` opens a character literal ('a'): a closing tick two places on, and no name or closing bracket before it (that would be an attribute tick, as in Integer'IMAGE)."""
        if line[i + 2 : i + 3] != "'":
            return False
        return i == 0 or not (line[i - 1].isalnum() or line[i - 1] in "_)")

    @staticmethod
    def quoted(line, i):
        """The position after a string that starts at `i`; a doubled quote is a quote inside the string; the end of the line when it is not closed there."""
        j = i + 1
        while j < len(line):
            if line[j] == '"':
                if line[j + 1 : j + 2] == '"':
                    j += 2
                else:
                    return j + 1
            else:
                j += 1
        return len(line)
