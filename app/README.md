# app
The source of Parser_Ada. Entry file: `parse_ADA.py` (`python app\parse_ADA.py <file.ada>`).

The harness (same names and jobs as in Parser_SCAD, Parser_Python and Parser_Cpp, language-free): Combine, Console, EnvPanel, ExtensionPanel, FlowFile, Install, InstallPanel, Language, Needs, OpenFile, Progress, ProjectEnv, Stamp, WindowPlace.
The language layer (Ada):
- `AdaScan.py` - the character pass: comments (`--`), strings and character literals.
- `AdaTree.py` - the Python libraries tree-sitter and tree-sitter-ada in this process: the tree of the text, and the line where each statement begins and ends. A tree with an error in it is refused.
- `AdaToFlow.py` - the one walk: tree + scan -> rows. The mapping of Ada to the row kinds is described at the top of the file.
- `FlowToAda.py` - rows -> Ada again (the check, and what VFlow's Export must match).
- `RoundTrip.py` - the check: the lines of the export and the source, then the nodes the grammar reads in both. No formatter, no process.
Needs (read from `app_tree\dependencies.json`): the pip packages `tree-sitter==0.27.0` and `tree-sitter-ada==0.9.2` (MIT).
