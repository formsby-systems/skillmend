# Contributing

Start with a reproducible problem and a small synthetic example. Explain what an
agent did, what it should have done, and which evidence distinguishes them.
Remove identifying details before opening an issue. Do not upload your memory
database, source captures, credentials, private conversations, or project archives.

Use Python 3.10 or newer. There are no runtime or test dependencies to install:

```sh
python3 -m unittest discover -s tests -v
python3 tools/demo.py
```

For a memory change, test a useful case and the nearest misleading case. Preserve
history and make limitations visible. Larger graphs, extra agents, embeddings,
and new record types need a demonstrated use before adding infrastructure.

For an evaluation, report failures, missing outcomes, maintenance effort and the
baseline alongside wins. See [the evaluation guide](docs/evaluation.md).

Contributions are licensed under the repository's MIT license. Do not contribute
third-party code or data without the right to redistribute it.
