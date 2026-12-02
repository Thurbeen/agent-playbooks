import subprocess
import zipfile
from pathlib import Path

import pytest

from agent_playbooks.validate import validate_file

TESTS = Path(__file__).parent
INVALID = sorted((TESTS / "invalid").glob("*/*.md"))
VALID = sorted((TESTS / "valid").glob("*.md"))


@pytest.mark.parametrize("path", INVALID, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_invalid_playbook_fails_with_its_rule_only(path: Path):
    rules = {problem.rule for problem in validate_file(path)}
    assert rules == {path.parent.name}


@pytest.mark.parametrize("path", VALID, ids=lambda p: p.name)
def test_valid_playbook_passes(path: Path):
    assert validate_file(path) == []


def run_cli(*paths: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["agent-playbooks", "validate", *map(str, paths)],
        capture_output=True,
        text=True,
    )


def test_cli_reports_each_problem_and_fails():
    path = TESTS / "invalid" / "duplicate-stage-id" / "twice.md"
    result = run_cli(path)
    assert result.returncode == 1
    assert f"{path}: duplicate-stage-id:" in result.stdout


def test_cli_passes_valid_files():
    result = run_cli(*VALID)
    assert result.returncode == 0, result.stdout


def test_installed_package_carries_its_schema(tmp_path: Path):
    subprocess.run(["uv", "build", "--wheel", "--out-dir", str(tmp_path)], check=True, capture_output=True)
    [wheel] = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        assert "agent_playbooks/playbook.schema.json" in archive.namelist()


def test_cli_reports_an_unreadable_file_and_fails(tmp_path: Path):
    missing = tmp_path / "missing.md"
    result = run_cli(missing)
    assert result.returncode == 1
    assert f"{missing}: unreadable:" in result.stdout
