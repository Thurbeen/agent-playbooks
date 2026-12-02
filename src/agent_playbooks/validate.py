import json
import re
from collections import Counter
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA = files("agent_playbooks") / "playbook.schema.json"
FRONTMATTER = re.compile(r"\A---\n(?P<frontmatter>.*?)^---[ \t]*$\n?(?P<body>.*)", re.DOTALL | re.MULTILINE)
SECTION_HEADING = re.compile(r"^## (?P<title>.+?)\s*$", re.MULTILINE)
END_OF_PLAYBOOK = "end"


@dataclass(frozen=True)
class Problem:
    rule: str
    message: str


@cache
def schema_validator() -> Draft202012Validator:
    return Draft202012Validator(json.loads(SCHEMA.read_text()))


def validate_file(path: Path) -> list[Problem]:
    return validate_text(path.read_text(), file_name=path.stem)


def validate_text(text: str, file_name: str) -> list[Problem]:
    match = FRONTMATTER.match(text)
    if not match:
        return [Problem("frontmatter", "the file must open with YAML frontmatter between --- lines")]
    try:
        playbook = yaml.safe_load(match["frontmatter"])
    except yaml.YAMLError as error:
        return [Problem("frontmatter", f"the frontmatter is not valid YAML: {error}")]
    schema_problems = [
        Problem("schema", f"{error.json_path}: {error.message}")
        for error in schema_validator().iter_errors(playbook)
    ]
    if schema_problems:
        return schema_problems
    body_sections = set(SECTION_HEADING.findall(match["body"]))
    return [
        *name_problems(playbook, file_name),
        *duplicate_id_problems(playbook),
        *gate_problems(playbook),
        *body_problems(playbook, body_sections),
    ]


def name_problems(playbook: dict, file_name: str) -> list[Problem]:
    if playbook["name"] == file_name:
        return []
    return [Problem("name-mismatch", f"name {playbook['name']!r} differs from the file name {file_name!r}")]


def duplicate_id_problems(playbook: dict) -> list[Problem]:
    return [
        Problem(f"duplicate-{kind}-id", f"{kind} id {item_id!r} is used {count} times")
        for kind, items in (("stage", playbook["stages"]), ("gate", playbook.get("gates", [])))
        for item_id, count in Counter(item["id"] for item in items).items()
        if count > 1
    ]


def gate_problems(playbook: dict) -> list[Problem]:
    stage_ids = {stage["id"] for stage in playbook["stages"]}
    problems = []
    for gate in playbook.get("gates", []):
        if gate["after"] not in stage_ids:
            problems.append(
                Problem("unknown-gate-stage", f"gate {gate['id']!r} follows unknown stage {gate['after']!r}")
            )
        problems.extend(on_reject_problems(gate, stage_ids))
    return problems


def on_reject_problems(gate: dict, stage_ids: set[str]) -> list[Problem]:
    if "options" not in gate:
        return []
    continuing, *rejecting = gate["options"]
    routes = gate.get("on_reject", {})
    problems = [
        Problem("on-reject", f"gate {gate['id']!r}: option {option!r} has no on_reject route")
        for option in rejecting
        if option not in routes
    ]
    for option, target in routes.items():
        if option == continuing:
            problems.append(
                Problem("on-reject", f"gate {gate['id']!r}: the first option {option!r} continues and takes no route")
            )
        elif option not in rejecting:
            problems.append(Problem("on-reject", f"gate {gate['id']!r}: {option!r} is not one of its options"))
        if target != END_OF_PLAYBOOK and target not in stage_ids:
            problems.append(
                Problem("on-reject", f"gate {gate['id']!r}: {option!r} goes to unknown stage {target!r}")
            )
    return problems


def body_problems(playbook: dict, body_sections: set[str]) -> list[Problem]:
    return [
        Problem("missing-body", f"stage {stage['id']!r} has neither skill nor playbook and no '## {stage['id']}' section")
        for stage in playbook["stages"]
        if "skill" not in stage and "playbook" not in stage and stage["id"] not in body_sections
    ]
