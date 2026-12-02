import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
ENGINE_WORD = re.compile(r"\b(Fleet|fleet|Task|forge|thurbox|runtime-mux)")


def spec_files() -> list[Path]:
    return [
        ROOT / "SPEC.md",
        *sorted((ROOT / "schema").rglob("*")),
        *sorted((ROOT / "examples").rglob("*")),
        *site_sources(),
    ]


def site_sources() -> list[Path]:
    own_files = [path for path in (ROOT / "website").rglob("*") if not path.is_symlink()]
    return [ROOT / "mkdocs.yml", *sorted(own_files)]


def engine_words(paths: list[Path]) -> list[tuple[Path, int, str]]:
    return [
        (path, number, match[0])
        for path in paths
        if path.is_file()
        for number, line in enumerate(path.read_text().splitlines(), start=1)
        for match in ENGINE_WORD.finditer(line)
    ]


def test_spec_schema_and_examples_name_no_engine():
    assert engine_words(spec_files()) == []


def test_scanner_flags_a_planted_engine_word(tmp_path: Path):
    planted = tmp_path / "SPEC.md"
    planted.write_text("Each stage runs\nin its own Task.\n")
    assert engine_words([planted]) == [(planted, 2, "Task")]
