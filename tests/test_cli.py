import re
from pathlib import Path

import pytest

import llm_context_planner.cli as cli


class FakeEncoding:
    def encode(
        self,
        text: str,
        *,
        disallowed_special: tuple[str, ...] = (),
    ) -> list[str]:
        assert disallowed_special == ()
        return re.findall(r"\w+|[^\w\s]", text)


@pytest.fixture(autouse=True)
def use_fake_encoding(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "_get_encoding", lambda _name: FakeEncoding())


def test_count_tokens_in_file_basic(tmp_path: Path) -> None:
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("Hello, world!", encoding="utf-8")

    assert cli.count_tokens_in_file(sample_file) == 4


def test_count_tokens_in_empty_file(tmp_path: Path) -> None:
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")

    assert cli.count_tokens_in_file(empty_file) == 0


def test_count_tokens_preserves_windows_line_endings(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sample_file = tmp_path / "windows.txt"
    sample_file.write_bytes(b"first\r\nsecond")
    received_text: list[str] = []

    class RecordingEncoding:
        def encode(
            self,
            text: str,
            *,
            disallowed_special: tuple[str, ...] = (),
        ) -> list[str]:
            received_text.append(text)
            return []

    monkeypatch.setattr(cli, "_get_encoding", lambda _name: RecordingEncoding())

    assert cli.count_tokens_in_file(sample_file) == 0
    assert received_text == ["first\r\nsecond"]


def test_directory_scan_recurses_and_skips_ignored_and_binary_files(
    tmp_path: Path,
) -> None:
    nested_file = tmp_path / "src" / "nested.txt"
    nested_file.parent.mkdir()
    nested_file.write_text("Hello, world!", encoding="utf-8")

    venv_file = tmp_path / ".venv" / "ignored.txt"
    venv_file.parent.mkdir()
    venv_file.write_text("must not be counted", encoding="utf-8")

    git_file = tmp_path / "src" / ".git" / "ignored.txt"
    git_file.parent.mkdir()
    git_file.write_text("must not be counted", encoding="utf-8")

    binary_file = tmp_path / "image.bin"
    binary_file.write_bytes(b"\x00\x01\x02")

    assert cli.get_largest_files(tmp_path, top_n=10) == [(nested_file, 4)]


def test_directory_scan_sorts_and_limits_results(tmp_path: Path) -> None:
    (tmp_path / "b.txt").write_text("Hello, world!", encoding="utf-8")
    (tmp_path / "a.txt").write_text("Hello, world!", encoding="utf-8")
    (tmp_path / "large.txt").write_text("Hello, world! " * 4, encoding="utf-8")

    results = cli.get_largest_files(tmp_path, top_n=2)

    assert [path.name for path, _ in results] == ["large.txt", "a.txt"]


def test_main_prints_top_files_for_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "sample.txt").write_text("Hello, world!", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["llm-context-planner", str(tmp_path), "--top", "1"])

    cli.main()

    assert capsys.readouterr().out.strip() == "4 tokens  sample.txt"


@pytest.mark.parametrize("value", ["0", "-1", "nope"])
def test_main_rejects_non_positive_top_values(
    value: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("sys.argv", ["llm-context-planner", ".", "--top", value])

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 2


def test_main_reports_missing_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing_path = tmp_path / "missing.txt"
    monkeypatch.setattr("sys.argv", ["llm-context-planner", str(missing_path)])

    with pytest.raises(SystemExit) as error:
        cli.main()

    assert error.value.code == 2
    assert f"path does not exist: {missing_path}" in capsys.readouterr().err
