from pathlib import Path

import yaml

from agent_playbooks.validate import validate_file
from thurstack_mapping import map_playbook

THURSTACK_PLAYBOOKS = sorted((Path(__file__).parent / "thurstack" / "playbooks").glob("*.md"))
SKILLS_THURSTACK_WOULD_ADD = [
    "alert-diagnose",
    "bugfix-reproduce",
    "build-learn",
    "design-design",
    "design-options",
    "eval-dispatch",
    "eval-grade",
    "eval-report",
    "eval-select",
    "incident-diagnose",
    "incident-learn",
    "incident-mitigate",
    "incident-page",
    "investigate-investigate",
]
STAGES_THAT_LOSE_SHARED_CONTEXT = [
    "alert/diagnose",
    "bugfix/fix",
    "bugfix/learn",
    "bugfix/publish",
    "bugfix/review",
    "design/design",
    "design/investigate",
    "design/options",
    "eval/dispatch",
    "eval/report",
    "feature/learn",
    "feature/publish",
    "feature/review",
    "incident/diagnose",
    "incident/mitigate",
    "incident/publish",
]


def mapped_playbooks():
    return [mapped for path in THURSTACK_PLAYBOOKS for mapped in map_playbook(path.read_text())]


def test_vendored_thurstack_playbooks_are_the_ten_pinned():
    assert [path.stem for path in THURSTACK_PLAYBOOKS] == [
        "alert", "bugfix", "design", "eval", "feature",
        "health-sweep", "incident", "investigate", "release", "review",
    ]


def test_every_mapped_thurstack_playbook_validates(tmp_path: Path):
    for mapped in mapped_playbooks():
        (tmp_path / f"{mapped.name}.md").write_text(mapped.text)

    problems = {path.stem: validate_file(path) for path in sorted(tmp_path.glob("*.md"))}

    assert len(problems) == 12
    assert {"feature-refactor", "feature-upgrade"} <= problems.keys()
    assert problems == {name: [] for name in problems}


def test_migration_notes_list_the_skills_thurstack_would_add():
    new_skills = {skill for mapped in mapped_playbooks() for skill in mapped.new_skills}
    assert sorted(new_skills) == SKILLS_THURSTACK_WOULD_ADD


def test_migration_notes_list_the_stages_that_lose_shared_context():
    lost = {
        f"{mapped.name}/{stage}"
        for mapped in mapped_playbooks()
        if mapped.name in {path.stem for path in THURSTACK_PLAYBOOKS}
        for stage in mapped.lost_shared_context
    }
    assert sorted(lost) == STAGES_THAT_LOSE_SHARED_CONTEXT


def test_migration_notes_list_the_outputs_to_split_with_the_stage_then_became():
    split = {
        f"{mapped.name}/{stage}"
        for mapped in mapped_playbooks()
        if mapped.name in {path.stem for path in THURSTACK_PLAYBOOKS}
        for stage in mapped.outputs_to_split
    }
    assert sorted(split) == ["bugfix/fix", "feature/build", "incident/fix"]


def test_then_keeps_outputs_on_the_original_stage():
    [feature, *_] = map_playbook((Path(__file__).parent / "thurstack" / "playbooks" / "feature.md").read_text())
    stages = {stage["id"]: stage for stage in yaml.safe_load(feature.text.split("---\n")[1])["stages"]}
    assert stages["build"]["outputs"] == {"changeUrl": "string!", "evidence": "array!"}
    assert "outputs" not in stages["publish"]
