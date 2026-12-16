# llm-context-planner

A local Python CLI for estimating the token count of a text file before adding it to an LLM context. Tokenization runs on your computer; file contents are not sent to an API.

[Русская версия](README.md) · [Project page](https://devsvyatoslav.github.io/llm-context-planner/)

## Features

- Count tokens in one UTF-8 text file.
- Tokenize with [`tiktoken`](https://github.com/openai/tiktoken), using `o200k_base` by default.
- Work locally after the tokenizer vocabulary has been downloaded and cached once.

> This is currently a CLI application, not a browser-based counter: the project website does not upload or process files in the browser.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

## Install and run

```bash
git clone https://github.com/DevSvyatoslav/llm-context-planner.git
cd llm-context-planner
uv sync
uv run llm-context-planner pyproject.toml
```

Example output:

```text
pyproject.toml: 158 tokens
```

On its first run, `tiktoken` may download the encoding vocabulary. It is cached locally; later runs can work without a network connection.

## Tests

```bash
uv run pytest
```

## Project history

Svyatoslav built the first MVP, including single-file counting and the initial tests. AI tools assist with the ongoing development; changes and tests remain part of the repository history.

## License

No license has been selected for this repository yet. Until one is added, the code should not be assumed to be explicitly licensed for reuse.
