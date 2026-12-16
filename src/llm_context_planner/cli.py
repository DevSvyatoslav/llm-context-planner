import argparse
import codecs
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import Iterator

import tiktoken


IGNORED_DIRS = {".git", ".venv"}


@lru_cache(maxsize=None)
def _get_encoding(encoding_name: str) -> tiktoken.Encoding:
    return tiktoken.get_encoding(encoding_name)


def _read_utf8_text(file_path: Path) -> str:
    with file_path.open("r", encoding="utf-8", newline="") as file:
        return file.read()


def count_tokens_in_file(file_path: Path, encoding_name: str = "o200k_base") -> int:
    text = _read_utf8_text(file_path)
    encoding = _get_encoding(encoding_name)
    return len(encoding.encode(text, disallowed_special=()))


def is_binary_file(file_path: Path) -> bool:
    with file_path.open("rb") as file:
        sample = file.read(8192)

    if b"\x00" in sample:
        return True

    decoder = codecs.getincrementaldecoder("utf-8")()
    try:
        decoder.decode(sample, final=False)
    except UnicodeDecodeError:
        return True
    return False


def iter_text_files(root: Path) -> Iterator[Path]:
    def report_walk_error(error: OSError) -> None:
        print(f"warning: cannot scan {error.filename}: {error.strerror}", file=sys.stderr)

    for directory, dirnames, filenames in os.walk(
        root,
        topdown=True,
        onerror=report_walk_error,
        followlinks=False,
    ):
        dirnames[:] = [
            name
            for name in dirnames
            if name not in IGNORED_DIRS and not (Path(directory) / name).is_symlink()
        ]

        for filename in filenames:
            file_path = Path(directory) / filename
            if file_path.is_symlink() or not file_path.is_file():
                continue

            try:
                if not is_binary_file(file_path):
                    yield file_path
            except OSError as error:
                print(f"warning: cannot read {file_path}: {error}", file=sys.stderr)


def get_largest_files(
    root: Path,
    top_n: int,
    encoding_name: str = "o200k_base",
) -> list[tuple[Path, int]]:
    if top_n <= 0:
        raise ValueError("top_n must be a positive integer")

    encoding = _get_encoding(encoding_name)
    results: list[tuple[Path, int]] = []

    for file_path in iter_text_files(root):
        try:
            text = _read_utf8_text(file_path)
        except (OSError, UnicodeDecodeError) as error:
            print(f"warning: cannot count {file_path}: {error}", file=sys.stderr)
            continue
        token_count = len(encoding.encode(text, disallowed_special=()))
        results.append((file_path, token_count))

    results.sort(
        key=lambda result: (
            -result[1],
            result[0].as_posix().casefold(),
            result[0].as_posix(),
        )
    )
    return results[:top_n]


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Estimate token usage in a text file or project directory."
    )
    parser.add_argument("path", type=Path, help="File or directory to scan")
    parser.add_argument(
        "--top",
        type=positive_int,
        default=10,
        help="Number of largest files to show when scanning a directory (default: 10)",
    )
    parser.add_argument(
        "--encoding",
        default="o200k_base",
        help="tiktoken encoding name (default: o200k_base)",
    )
    args = parser.parse_args()

    path: Path = args.path
    if not path.exists():
        parser.error(f"path does not exist: {path}")
    if not path.is_file() and not path.is_dir():
        parser.error(f"path is not a regular file or directory: {path}")

    try:
        _get_encoding(args.encoding)
    except (KeyError, ValueError):
        parser.error(f"unknown tiktoken encoding: {args.encoding}")

    if path.is_file():
        try:
            token_count = count_tokens_in_file(path, args.encoding)
        except (OSError, UnicodeDecodeError) as error:
            parser.error(f"cannot read UTF-8 text file {path}: {error}")
        print(f"{path}: {token_count} tokens")
        return

    results = get_largest_files(path, args.top, args.encoding)
    if not results:
        print("No UTF-8 text files found.")
        return

    for file_path, token_count in results:
        relative_path = file_path.relative_to(path)
        print(f"{token_count:>8} tokens  {relative_path}")


if __name__ == "__main__":
    main()
