# llm-context-planner

A local Python CLI for estimating token usage in project files before building an LLM context. Count one UTF-8 text file or scan a directory to find the largest files by token count.

[Русская версия](README.md) · [Project page](https://devsvyatoslav.github.io/llm-context-planner/)

## Features

- Count tokens in one UTF-8 text file.
- Recursively scan a directory and sort files by token count.
- Limit the results with `--top` and choose a `tiktoken` encoding with `--encoding`.
- During directory scans, skip `.git` and `.venv` directories, symbolic links, and binary files.
- Process files locally; file contents are not sent to an API.

> Token counting currently runs in the CLI on your computer. The project website is a landing page, not a browser-based file counter.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

## Install and run

```bash
git clone https://github.com/DevSvyatoslav/llm-context-planner.git
cd llm-context-planner
uv sync
```

Count tokens in one file:

```bash
uv run llm-context-planner pyproject.toml
```

Example:

```text
pyproject.toml: 158 tokens
```

Scan the current directory and show its 10 largest files:

```bash
uv run llm-context-planner .
```

Show only five files with a selected encoding:

```bash
uv run llm-context-planner ./src --top 5 --encoding o200k_base
```

Directory results are sorted by token count, largest first, with paths as the tie-breaker. `.git` and `.venv` directories are skipped at any depth. Binary files and symbolic links are ignored. Text files are read as UTF-8; unreadable files are skipped with a warning.

## Encodings

The default is `o200k_base`. Choose another encoding supported by `tiktoken`, such as `cl100k_base`:

```bash
uv run llm-context-planner . --encoding cl100k_base
```

Counts are estimates for the selected tokenizer, not a guarantee of how a particular model or API accounts for a complete prompt.

## Tests

```bash
uv run pytest
```

On first use, `tiktoken` may download its encoding vocabulary. It is cached locally; later runs can work without a network connection.

## Project history

Svyatoslav built the first MVP, including single-file counting and the initial tests. Recursive directory scanning was added in the next iteration with AI assistance; the project continues to evolve in the open repository history.

## License

No license has been selected for this repository yet. Until one is added, the code should not be assumed to be explicitly licensed for reuse.
