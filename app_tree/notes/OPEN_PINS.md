# Open pins

One line per open item, each starting with "- " at the left edge (Zygote counts those lines). Test findings and design decisions go here; the chatbot reads this file first.

- Run command line input is test_files/TEST.ADA: the runtime args in the project settings name it (built in PARSER_ADA_0.1.0, to test; Luis, 2026-12-12)
- Class mappings: a class-like structure is an input row with an end row, everything inside; later Luis shows examples to map certain structures into column format (built for package, package body, task body and record type in PARSER_ADA_0.1.0, to test; Luis, 2026-12-12)
- Key syntax from ADA.key: the token $|$ joins an opener to its closer, the first piece opens, the last closes, any piece between is a path (the if, case and loop rows of PARSER_ADA_0.1.0 follow it, to test; Luis, 2026-12-12)
- Begin, return and exception mapping is a draft: begin is an output row (the key lists it), return is an output row, exception is a branch whose paths are the handlers with a blank bend; Luis sends more examples for the begins and ends
- Not drawn yet, written as boxes: block statement (declare), accept with a body, select, task type, protected type, generic, record with a variant part; each waits for Luis's examples
- Undecided: does Ada get the normalization gate (one statement to a line)? Today a line with two statements is one row and a block that shares lines is a box
- To confirm: tree-sitter's licence is MIT in its published listing but the licence field of its pip metadata is empty; run the parser on Python 3.11 and 3.12 (only 3.13 was run)
- A syntax error names the region tree-sitter could not read (lines S to E) and not the exact line; improve if it bothers Luis
