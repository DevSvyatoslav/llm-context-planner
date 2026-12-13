from pathlib import Path

from llm_context_planner.cli import count_tokens_in_file


def test_count_tokens_in_file_basic(tmp_path: Path) -> None:
    sample_file = tmp_path / "sample.txt"
    _ = sample_file.write_text("Hello, world!", encoding="utf-8")

    result = count_tokens_in_file(sample_file)

    assert result == 4


def test_count_tokens_in_empty_file(tmp_path: Path) -> None:
    empty_file = tmp_path / "empty.txt"
    _ = empty_file.write_text("", encoding="utf-8")

    assert count_tokens_in_file(empty_file) == 0
