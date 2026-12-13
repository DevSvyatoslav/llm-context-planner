import argparse
from pathlib import Path

import tiktoken


def count_tokens_in_file(file_path: Path, encoding_name: str = "o200k_base") -> int:
    text = file_path.read_text(encoding="utf-8")
    enc = tiktoken.get_encoding(encoding_name)
    tokens = enc.encode(text, disallowed_special=())
    return len(tokens)


def main() -> None:
    parser = argparse.ArgumentParser(description="Count tokens in a text file offline.")
    _ = parser.add_argument("path", type=Path, help="Path to the text file")

    args = parser.parse_args()
    file_path: Path = args.path

    token_count = count_tokens_in_file(file_path)
    print(f"{file_path}: {token_count} tokens")


if __name__ == "__main__":
    main()
