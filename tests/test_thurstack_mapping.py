from pathlib import Path

from agent_playbooks.validate import validate_file
from thurstack_mapping import map_playbook

THURSTACK_PLAYBOOKS = sorted((Path(__file__).parent / "thurstack" / "playbooks").glob("*.md"))


def test_vendored_thurstack_playbooks_are_the_ten_pinned():
    assert [path.stem for path in THURSTACK_PLAYBOOKS] == [
        "alert", "bugfix", "design", "eval", "feature",
        "health-sweep", "incident", "investigate", "release", "review",
    ]


def test_every_mapped_thurstack_playbook_validates(tmp_path: Path):
    mapped = {}
    for path in THURSTACK_PLAYBOOKS:
        mapped.update(map_playbook(path.read_text()))
    for name, text in mapped.items():
        (tmp_path / f"{name}.md").write_text(text)

    problems = {path.stem: validate_file(path) for path in sorted(tmp_path.glob("*.md"))}

    assert len(problems) == 12
    assert {"feature-refactor", "feature-upgrade"} <= problems.keys()
    assert problems == {name: [] for name in problems}
