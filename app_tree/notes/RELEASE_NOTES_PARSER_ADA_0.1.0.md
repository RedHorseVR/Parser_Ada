# Release notes - PARSER_ADA_0.1.0 (2026-12-12)

**DELETE FIRST: `app\main.py`** (the starter placeholder; the Run settings now point to `app\parse_ADA.py`). Nothing else to delete.

## What changed
- The first Ada parser. `python app\parse_ADA.py <file.ada>` writes `<file>.vfc` next to the file and checks it with a round trip (Ada -> rows -> Ada, line by line and by the nodes tree-sitter reads). Last console line: `PARSED: ... PERFECT`, exit 0; anything else exits non-zero with `FAILED (step): reason`.
- Reader: tree-sitter 0.27.0 with tree-sitter-ada 0.9.2 (MIT), in the parser's own process, pinned in `app_tree\requirements.txt` and `app_tree\dependencies.json`. The project builds its own `app_tree\env` on one button, as in the stem cell.
- The harness of the stem cell is carried whole (14 files). The Ada layer is new: `AdaScan`, `AdaTree`, `AdaToFlow`, `FlowToAda`, `RoundTrip`, `parse_ADA`. The language is named in `app_tree\language\ADA\language.json` (`.ada`, `.adb`, `.ads`; key `ADA.key`).
- Project settings (Run): entry `app\parse_ADA.py`, command line input `test_files\TEST.ADA` (the pin).
- `test_files\TEST.ADA` is Luis's test file, as he sent it.
- Doctrine: the rule "a one-time file goes at the root" was missing from Parts 1 to 3 of this copy and is added; Part 4 holds nine written exceptions for Luis to approve or refuse.
- `app_tree\tests\test_smoke.py`: the one smoke test (critical files exist and are not empty; TEST.ADA parses with a perfect round trip). `python app_tree\tests\test_smoke.py`.

## The mapping (ADA.key, first generation; the top of `app\AdaToFlow.py` has the same)
- procedure, function, package, package body, task body: `input` ... `end`. A header over several lines is the first row and generic rows.
- record type: `input` ... `end` (the class rule: an input with an end, everything inside).
- `begin`: `output`. `return`: `output`.
- if: `branch(if c)`, `path(then)`, `path(elsif c then)`, `path(else)`, `bend(end if;)`. The `then` is written back on the line of its branch.
- case: `branch(case x is)`, `path(when a =>)` ..., `bend(end case;)`.
- loop, for, while: `loop` ... `lend(end loop;)`.
- exception: `branch(exception)`, `path(when h =>)` ..., blank `bend`.
- call, pragma: `process`. accept without a body: `event`. with, use, declarations, assignments, null, exit, raise: `set`.
- Comment alone on a line: a set row with no text and the comment on the right. Runs of set and process rows are combined into inline boxes (the default of the stem cell).
- Not drawn, written as they stand (a generic row, or a box `;@beginvar ... ;@endvar`, counted and printed): block statement, select, accept with a body, task and protected types, generic, record with a variant part, a statement whose header or end shares a line with other code.

## Quick checks
1. PROJECT SETTINGS: the Run entry is app\parse_ADA.py and the command line input is test_files\TEST.ADA.
2. ZYGOTE RUN: Run ends with `PARSED: 32 rows written to test_files\TEST.ADA.vfc, the round trip is PERFECT`.
3. CONSOLE FIRST RUN: with no env folder, the build-environment window (or the YES question) appears; after it, the run goes on.
4. VFLOW: open `test_files\TEST.ADA.vfc` with the ADA key; the procedure and the function are inputs with ends, the if is a branch with then and else, the exception is a branch with one path, the two FOR loops are loops.
5. VFLOW: the `WITH ... USE ...` line and the `PRAGMA` line are two sets/processes in one inline box at the top.
6. CONSOLE: `python app\parse_ADA.py` with no file prints the help and waits for Enter.
7. CONSOLE: `python app\parse_ADA.py test_files\TEST.ADA --no-combine` writes no inline boxes.

## Regression-test list (before deploy)
1. test_smoke: critical files exist and are not empty.
2. test_smoke: TEST.ADA gives PARSED with a perfect round trip.
3. By hand, in the sandbox, not shipped (my own Ada, not Luis's): a package with a record type, a package body, a task body with an accept, while and plain loops, case, if with elsif and else, a block statement, an exception part, a multi-line header, two statements on one line, an if on one line, a `--` inside a string, a character literal, a labelled loop, CRLF line ends, an empty file, a text with a syntax error: all PERFECT, the error one FAILED (parse) with exit 1.

## What was not exercised
- Windows, the real Tk windows (extension, install, environment), the OpenFile association, Zygote's Run button, VFlow reading the rows and the new key.
- Python 3.11 and 3.12 (only 3.13 on Linux; Windows wheels for 3.11 and 3.12 exist for both packages).
- Real, large Ada files: only TEST.ADA is Luis's.
