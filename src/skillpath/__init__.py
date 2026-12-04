"""Skillpath: turns a developer's skills and a goal into a learning path.

Layers, outermost first. Imports may only point down this list:

    main          wires everything together (the composition root)
    web, adapters HTTP in; files, database and LLM out (they never import each other)
    application   use cases
    domain        the model and its rules; standard library only

`make check` enforces this with import-linter (see pyproject.toml).
"""
