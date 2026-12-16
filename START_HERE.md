# START HERE — Parser_Ada

> **Project:** Parser_Ada, an Ada parser built from the Parser_SCAD stem cell, using tree-sitter with the Ada grammar. **Version:** read `.zygote\VERSION.txt` (first line). This file is the running build log; started from the folder Parser_Ada on 2026-12-12.

## Next (the open pins, in OPEN_PINS.md)
1. Test PARSER_ADA_0.1.0: Run (it parses `test_files\TEST.ADA`), open `test_files\TEST.ADA.vfc` in VFlow with the new ADA key.
2. Luis sends more Ada examples for the begins and ends and for the class structures (task type, protected type, generic, block statement, accept with a body); those are boxes today.
3. Decide the normalization gate (one statement to a line) for Ada.

## State
- PARSER_ADA_0.0.1: the Zygote tree (`.zygote`) was added to the folder on 2026-12-12. Nothing that was already there was changed.
- PARSER_ADA_0.1.0 (2026-12-12): the first parser. The harness of the stem cell (`app`: Combine, Console, EnvPanel, ExtensionPanel, FlowFile, Install, InstallPanel, Language, Needs, OpenFile, Progress, ProjectEnv, Stamp, WindowPlace) is carried whole; the Ada layer is new: `AdaScan` (comments, strings), `AdaTree` (tree-sitter-ada), `AdaToFlow` (tree to rows), `FlowToAda` (rows back to Ada), `RoundTrip` (the check), `parse_ADA` (the entry). The language is named in `app_tree\language\ADA\language.json`. The starter `app\main.py` is gone. `test_files\TEST.ADA` (Luis's) is the command line input of the run. Doctrine Part 4 has nine written exceptions for Luis to approve.
- Mapping, in one line each: procedure, function, package, task body and record type are an input with an end; `begin` and `return` are outputs; if, case and exception are a branch with paths and a bend; loops are a loop with a lend; calls and pragmas are processes; accept is an event; everything else is a set; what the walk does not draw is a box. Details: the top of `app\AdaToFlow.py`.
- The environment: `app_tree\requirements.txt` names tree-sitter 0.27.0 and tree-sitter-ada 0.9.2; the project builds its own `app_tree\env` on one button (or one typed YES), as in the stem cell.
- Proven in the sandbox (Python 3.13, Linux, no screen): TEST.ADA, and three samples of mine (not Luis's), all with a PERFECT round trip. Not proven: Windows, the real Tk windows, VFlow reading the rows, Python 3.11 and 3.12.
