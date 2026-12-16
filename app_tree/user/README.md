# app_tree/user

This folder is the one home for what the PROGRAM keeps for a person:

- what the program carries around: journals (recovery files), undo history, buffers, anything intermediate that must survive a dead run;
- what belongs to the END USER of the finished product: saved configuration, choices, an account on the deployed system.

The rule: if the program needs to remember it for a person and it is not code or shared project data, it goes here.

- Owner: the project's own program. Zygote made the folder and this README and does not list or touch what is inside.
- `.zygote/user` is Zygote's own place (chat box, profiles, trash, settings). A product never writes there.
- Git keeps this README only. The contents stay on this computer and are never put in a ZIP.
- A product may make this folder when it is missing, never delete it.
