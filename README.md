# llm-context-planner

An offline-first Python CLI for estimating how many tokens your project files use with OpenAI's `tiktoken` encodings. Scan a single file or find the largest text files in a project before choosing what to add to an LLM context.

The scanner stays local: it does not upload or send your files to an API. On its first run, `tiktoken` may need to download and cache the selected vocabulary; later runs can use that cached vocabulary offline.

## Features

- Count tokens in one UTF-8 text file.
- Recursively scan a directory and show the largest files first.
- During directory scans, skip `.git` and `.venv` directories at any depth, symbolic links, and binary files.
- Limit directory results with `--top` and select a `tiktoken` encoding with `--encoding`.
- Continue past unreadable files while reporting warnings to standard error.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)

## Install

```bash
git clone https://github.com/DevSvyatoslav/llm-context-planner.git
cd llm-context-planner
uv sync
```

Run the CLI from the repository with `uv run`, or install it as a tool:

```bash
uv run llm-context-planner --help
# Optional: install the command into the uv tools directory
uv tool install .
```

## Usage

Count one file:

```bash
uv run llm-context-planner pyproject.toml
```

Example:

```text
pyproject.toml: 158 tokens
```

Scan a project and show its 10 largest files (the default):

```bash
uv run llm-context-planner .
```

Show only the five largest files, using a specific encoding:

```bash
uv run llm-context-planner ./src --top 5 --encoding o200k_base
```

Directory results are sorted by token count, largest first. Files with equal counts are sorted by path. Hidden directories are included unless they are `.git` or `.venv`; symbolic links are skipped. A file is treated as binary if its initial sample contains a NUL byte or invalid UTF-8. Files are read as UTF-8, and files that cannot be decoded are skipped with a warning.

## Encodings

The default encoding is `o200k_base`. Pass another encoding supported by `tiktoken` with `--encoding`, for example:

```bash
uv run llm-context-planner . --encoding cl100k_base
```

Token counts are estimates for the selected tokenizer; they are not a guarantee of how every model or API will account for a complete prompt.

## Development

Install the project and development dependencies, then run the test suite:

```bash
uv sync
uv run pytest
```

## Project history

Svyatoslav created the initial MVP, including single-file counting and the first tests. The directory-scanning iteration was developed with AI assistance; the project remains maintained by its author.

## License

No license has been added yet. Until one is selected, the repository's code is not explicitly licensed for reuse.
