
# llm-context-planner

A small offline CLI tool to inspect token usage in your project files and plan what actually fits into an LLM's context window—without sending your code to any external APIs.

I started building this because I wanted a fast, local way to check how heavy individual files are before pasting them into a prompt.

## Current Status (v0.1.0)

Right now, the tool does one thing well: it counts tokens in a single UTF-8 text file using OpenAI's `o200k_base` BPE encoding (`tiktoken`).


## Installation & Usage

Requires Python 3.12+ and [uv](https://astral.sh).

```bash
# Clone the repository
git clone https://github.com
cd llm-context-planner

# Count tokens in a file
uv run llm-context-planner pyproject.toml
```

Example output:

```text
pyproject.toml: 158 tokens
```

## Running Tests

```bash
uv run pytest
```

## Notes

* **Offline note:** `tiktoken` downloads the `o200k_base` vocabulary file on its very first run and caches it locally. After that, everything works completely offline.
* **Development:** Written by me; I used AI assistants to navigate library docs, debug errors, and review small changes.
