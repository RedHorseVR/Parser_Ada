"""AdaToFlow - the tree of an Ada file (AdaTree) and its text (AdaScan) as the rows of a flow code file. The parser's one pass: it walks the tree once and writes the rows. It writes no Ada and no commented copy of the source.
A row is a line of the source: the text of a row is the line as it stands in the source (white space at both ends off, a -- comment cut off into the row's comment), never rebuilt from the tree. The tree decides only what a line IS (a header, an else, an end).
The mapping (ADA.key of Luis, 2026-12-12; the key joins an opener to its closer with $|$: the first piece opens, the last closes, any piece between is a path):
	procedure / function / package / task body ... is ... end X;      input(header) ... end(end X;)       a nested one is an input inside the input
	record type  type R is record ... end record;                  input(header) ... end(end record;)   (a class: an input with an end, everything inside)
	begin                                                           output(begin)                        (the key lists begin as an output; open until Luis sends more examples)
	if c then ... elsif c then ... else ... end if;                 branch(if c) path(then) ... path(elsif c then) ... path(else) ... bend(end if;)
	case x is when a => ... end case;                               branch(case x is) path(when a =>) ... bend(end case;)
	loop / for ... loop / while ... loop ... end loop;              loop(header) ... lend(end loop;)
	exception when h => ...                                         branch(exception) path(when h =>) ... bend()    (a blank bend: the end of the procedure closes the input)
	a call, a pragma                                                process(...)
	return                                                          output(return ...)
	accept E;                                                       event(...)
	with, use, declarations, assignments, null, exit, raise, delay  set(the line)
	a comment on its own line                                       a set row with no text and the comment; a -- comment after code: the comment of that row
A header over several lines is one row for its first line and a generic row for each line after it. The `then` of an if is a path of its own that the export writes back at the end of the line of its branch (the key says `if ( ) $|$ then $|$ ...`).
Anything the walk does not draw (a block statement, a select, an accept with a body, a task type, a generic, a statement whose parts share a line with its header or its end, two statements on one line) is written as it stands: one generic row for one line, or a note line `;@beginvar`, one generic row for each line, a note line `;@endvar` (VFlow draws that as one box). It is counted and printed (`boxes`); never dropped, never silent.
Every line of the source lands in exactly one row, or is a blank line (not carried), or is a line of a box. A line that no statement of the tree places (a `private` for one) is a generic row and is counted in `flat`."""

import collections

import AdaTree
from FlowFile import BEGIN_VAR, END_VAR, NOTE, Row

Tree = AdaTree.Tree
Mark = collections.namedtuple("Mark", "kind line last cut")  #   a row of the plan: its kind, its first line (None: a blank row), the last line of its header, the column where `then` begins (None: no cut)
Body = collections.namedtuple("Body", "nodes")  #   the statements or declarations that stand between two marks
END = 10**9  #   a line number after every line of any file
WRAPPERS = ("non_empty_declarative_part", "declarative_part", "sequence_of_statements")  #   Ada's own words: parts that only hold declarations or statements
CALLS = ("procedure_call_statement", "pragma_g", "entry_call_statement")
RETURNS = ("simple_return_statement",)
EVENTS = ("accept_statement",)


class Layouts:
    """The plan of a statement: the rows it is drawn as, in order, as Marks (a row at a line of the source) and Bodys (the nodes between rows). None when the statement is not drawn (its parts share lines, or it is a kind the walk does not know). One place decides what a kind of statement looks like."""

    @staticmethod
    def plan(tree, node):
        builder = Layouts.BUILDERS.get(node.type)
        return builder(tree, node) if builder else None

    @staticmethod
    def span(node, after, before):
        """The statements or declarations of `node` that stand between two of its tokens, the wrapper parts opened up."""
        found = []
        for child in Tree.named(node):
            if child.start_byte >= after.end_byte and child.end_byte <= before.start_byte:
                found.extend(Layouts.opened(child))
        return found

    @staticmethod
    def opened(node):
        """The node itself, or what a wrapper part holds."""
        if node.type not in WRAPPERS:
            return [node]
        found = []
        for child in Tree.named(node):
            found.extend(Layouts.opened(child))
        return found

    @staticmethod
    def inside(node, name):
        """What a part of the node (named `name`) holds; empty when it has no such part."""
        part = Tree.part(node, name)
        return Layouts.opened(part) if part is not None else []

    @staticmethod
    def frame(tree, node):
        """procedure, function, package, task body: header up to `is`, the declarations, begin and the statements, end."""
        opening, closing = Tree.token(node, "is"), Tree.tokens(node, "end")
        if opening is None or not closing:
            return None
        closing = closing[-1]
        first, begin = tree.first_line(node), Tree.token(node, "begin")
        if tree.last_line(closing) != tree.last_line(node):
            return None
        plan = [Mark("input", first, tree.last_line(opening), None), Body(Layouts.span(node, opening, begin or closing))]
        if begin is not None:
            plan.append(Mark("output", tree.first_line(begin), None, None))
            handled = Tree.part(node, "handled_sequence_of_statements")
            if handled is not None:
                more = Layouts.handled(tree, handled)
                if more is None:
                    return None
                plan.extend(more)
        plan.append(Mark("end", tree.first_line(closing), None, None))
        return plan

    @staticmethod
    def handled(tree, node):
        """The statements of a body and, after the word exception, its handlers: a branch whose paths are the handlers and whose bend is blank."""
        plan = [Body(Layouts.inside(node, "sequence_of_statements"))]
        word = Tree.token(node, "exception")
        if word is None:
            return plan
        plan.append(Mark("branch", tree.first_line(word), None, None))
        for handler in Tree.parts(node, "exception_handler"):
            head, arrow = Tree.token(handler, "when"), Tree.token(handler, "=>")
            if head is None or arrow is None or tree.first_line(head) != tree.first_line(arrow):
                return None
            statements = Layouts.inside(handler, "sequence_of_statements")
            if statements and tree.first_line(statements[0]) == tree.first_line(head):
                if tree.last_line(handler) != tree.first_line(head):
                    return None
                statements = []  #   the statements stand on the line of the handler: that row holds them
            plan.extend([Mark("path", tree.first_line(head), None, None), Body(statements)])
        plan.append(Mark("bend", None, None, None))
        return plan

    @staticmethod
    def record(tree, node):
        """type R is record ... end record;"""
        definition = Tree.part(node, "record_type_definition")
        definition = Tree.part(definition, "record_definition") if definition is not None else None
        if definition is None or Tree.token(definition, "record") is None or not Tree.tokens(definition, "end"):
            return None
        closing = Tree.tokens(definition, "end")[-1]
        if tree.last_line(closing) != tree.last_line(node):
            return None
        fields = Tree.part(definition, "component_list")
        return [
            Mark("input", tree.first_line(node), tree.first_line(Tree.token(definition, "record")), None),
            Body(Tree.named(fields) if fields is not None else []),
            Mark("end", tree.first_line(closing), None, None),
        ]

    @staticmethod
    def branch_if(tree, node):
        """if ... then ... elsif ... then ... else ... end if;"""
        plan = []
        for child in node.children:
            if not child.is_named and child.type == "then" and not plan:
                line = tree.first_line(child)
                plan.append(Mark("branch", tree.first_line(node), line, tree.column(line, child.start_point)))
            elif child.is_named and child.type == "sequence_of_statements":
                plan.append(Body(Layouts.opened(child)))
            elif child.is_named and child.type == "elsif_statement_item":
                word, then = Tree.token(child, "elsif"), Tree.token(child, "then")
                if then is None or tree.first_line(word) != tree.first_line(then):
                    return None
                plan.extend([Mark("path", tree.first_line(word), None, None), Body(Layouts.inside(child, "sequence_of_statements"))])
            elif not child.is_named and child.type == "else":
                plan.append(Mark("path", tree.first_line(child), None, None))
            elif not child.is_named and child.type == "end":
                plan.append(Mark("bend", tree.first_line(child), None, None))
        closed = plan and isinstance(plan[-1], Mark) and plan[-1].kind == "bend"
        return plan if closed and isinstance(plan[0], Mark) else None

    @staticmethod
    def branch_case(tree, node):
        """case x is when a => ... end case;"""
        opening, closing = Tree.token(node, "is"), Tree.tokens(node, "end")
        if opening is None or not closing:
            return None
        plan = [Mark("branch", tree.first_line(node), tree.last_line(opening), None)]
        for alternative in Tree.parts(node, "case_statement_alternative"):
            head, arrow = Tree.token(alternative, "when"), Tree.token(alternative, "=>")
            if head is None or arrow is None or tree.first_line(head) != tree.first_line(arrow):
                return None
            statements = Layouts.inside(alternative, "sequence_of_statements")
            if statements and tree.first_line(statements[0]) == tree.first_line(head):
                if tree.last_line(alternative) != tree.first_line(head):
                    return None
                statements = []
            plan.extend([Mark("path", tree.first_line(head), None, None), Body(statements)])
        plan.append(Mark("bend", tree.first_line(closing[-1]), None, None))
        return plan

    @staticmethod
    def loop(tree, node):
        """loop ... end loop; with or without for or while"""
        word, closing = Tree.token(node, "loop"), Tree.tokens(node, "end")
        if word is None or not closing:
            return None
        return [
            Mark("loop", tree.first_line(node), tree.first_line(word), None),
            Body(Layouts.inside(node, "sequence_of_statements")),
            Mark("lend", tree.first_line(closing[-1]), None, None),
        ]

    @staticmethod
    def valid(tree, plan):
        """True when every row of the plan stands on a line of its own, in order, and every body lies between its two rows: only then is the statement drawn; otherwise it is written as it stands."""
        at = 0
        for item in plan:
            if isinstance(item, Mark) and item.line is not None:
                if item.line <= at:
                    return False
                at = max(item.last or item.line, item.line)
            elif isinstance(item, Body):
                base = at  #   statements that share a line with each other are one unit (Walker.groups); each must still stand after the row above
                for node in item.nodes:
                    if tree.first_line(node) <= base:
                        return False
                    at = max(at, tree.last_line(node))
        return True

    @staticmethod
    def kind_of(node):
        if node.type in CALLS:
            return "process"
        if node.type in RETURNS:
            return "output"
        if node.type in EVENTS:
            return "event"
        return "set"


Layouts.BUILDERS = {
    "subprogram_body": Layouts.frame,
    "package_declaration": Layouts.frame,
    "package_body": Layouts.frame,
    "task_body": Layouts.frame,
    "protected_body": Layouts.frame,
    "full_type_declaration": Layouts.record,
    "if_statement": Layouts.branch_if,
    "case_statement": Layouts.branch_case,
    "loop_statement": Layouts.loop,
}


class Walker:
    def __init__(self, scan, tree, progress=None):
        self.scan = scan
        self.tree = tree
        self.lines = scan.lines
        self.progress = progress  #   Progress.py: told the line of each statement as it is written (None: nobody is told)
        self.rows = []
        self.row_lines = []  #   the source line each row came from (parallel to rows)
        self.last = 0  #   the last line of the source that has been written
        self.flat = []  #   lines that no statement placed: generic rows
        self.boxed = []  #   (first, last) of each statement written as a box

    def walk(self):
        """The rows of a file."""
        nodes = []
        for unit in Tree.named(self.tree.root):
            nodes.extend(Tree.named(unit))
        self.items(nodes)
        self.fill(END)
        return self.rows

    def add(self, kind, text, comment=None, line=0):
        self.rows.append(Row(kind, text, comment))
        self.row_lines.append(line)

    def code(self, line):
        return self.scan.code_of(line)

    def reach(self, line):
        if self.progress is not None:
            self.progress.reach(line)

    # ---- lines that are not statements ------------------------------------------------------------------
    def fill(self, before):
        """Write what stands in the source between the last written line and line `before`: comments, and any code line that no statement placed."""
        limit = min(before, len(self.lines) + 1)
        for number in range(self.last + 1, limit):
            if number in self.scan.standalone:
                self.add("set", "", self.scan.standalone[number], number)
            elif self.lines[number - 1].strip():
                self.add("generic", self.code(number), self.scan.trailing.get(number), number)
                self.flat.append(number)
            self.last = number

    def box(self, first, last):
        """Several lines as one box: the begin mark, each line a generic row (the white space in front of the first line is left off, each three spaces inside become one tab, the export puts the indentation back from where the box stands), the end mark."""
        self.add(NOTE, BEGIN_VAR, None, first)
        base = self.lines[first - 1][: self.scan.indent(first)]
        for number in range(first, last + 1):
            line = self.lines[number - 1]
            line = line[len(base) :] if line.startswith(base) else line.lstrip()
            run = len(line) - len(line.lstrip(" "))
            self.add("generic", "\t" * (run // 3) + " " * (run % 3) + line[run:].rstrip(), None, number)
        self.add(NOTE, END_VAR, None, last)

    # ---- statements -------------------------------------------------------------------------------------
    def items(self, nodes):
        """Write a list of statements or declarations. Nodes that share a line are one unit."""
        for group in self.groups(nodes):
            if len(group) == 1:
                self.one(group[0])
            else:
                self.shared(group)

    def groups(self, nodes):
        found = []
        for node in nodes:
            if found and self.tree.first_line(node) <= self.tree.last_line(found[-1][-1]):
                found[-1].append(node)
            else:
                found.append([node])
        return found

    def one(self, node):
        plan = Layouts.plan(self.tree, node)
        if plan is not None and Layouts.valid(self.tree, plan):
            self.draw(plan)
        else:
            self.plain([node])

    def plain(self, group):
        """Written as it stands: one row for one line, a box for several; the kind of a one-line statement comes from its words."""
        first, last = self.tree.first_line(group[0]), max(self.tree.last_line(node) for node in group)
        self.fill(first)
        self.reach(first)
        if first == last:
            drawn = len(group) == 1 and Layouts.plan(self.tree, group[0]) is not None  #   a statement that is drawn when it has lines for it, written as one generic row when it all stands on one line
            self.add("generic" if drawn else Layouts.kind_of(group[0]), self.code(first), self.scan.trailing.get(first), first)
        else:
            self.box(first, last)
            self.boxed.append((first, last))
        self.last = max(self.last, last)

    def shared(self, group):
        self.plain(group)

    def draw(self, plan):
        for item in plan:
            if isinstance(item, Mark):
                self.mark(item)
            else:
                self.items(item.nodes)

    def mark(self, mark):
        """The rows of one Mark: its line (and the lines of a header over several lines), with `then` cut off into a path of its own."""
        if mark.line is None:
            self.add(mark.kind, "", None, self.last)  #   a blank row: the end of what stands in it is the end of the body above
            return
        self.fill(mark.line)
        self.reach(mark.line)
        last = mark.last or mark.line
        for number in range(mark.line, last + 1):
            self.header_line(mark, number, last)
        self.last = max(self.last, last)

    def header_line(self, mark, number, last):
        """One line of a Mark: the first is the row of its kind, the others generic rows; on the last line the part from `then` on is a path."""
        body = self.scan.body_of(number)
        cut = mark.cut if number == last else None
        text = body[:cut].strip() if cut is not None else self.code(number)
        comment = None if cut is not None else self.scan.trailing.get(number)
        self.add(mark.kind if number == mark.line else "generic", text, comment, number)
        if cut is not None:
            self.add("path", body[cut:].strip(), self.scan.trailing.get(number), number)


def rows_of(scan, tree, progress=None):
    """(rows, walker) of a scanned and parsed text."""
    walker = Walker(scan, tree, progress)
    return walker.walk(), walker
