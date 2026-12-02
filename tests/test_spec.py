import json
import re
from pathlib import Path

import pytest
import yaml

from agent_playbooks.validate import validate_file

ROOT = Path(__file__).parent.parent
SPEC = ROOT / "SPEC.md"
EXAMPLES = sorted((ROOT / "examples").glob("*.md"))
FENCED_BLOCK = re.compile(r"^```[a-z]*\n(?P<content>.*?)^```$", re.DOTALL | re.MULTILINE)


def spec_text() -> str:
    return SPEC.read_text()


def full_playbooks_in_spec() -> list[str]:
    return [
        block["content"]
        for block in FENCED_BLOCK.finditer(spec_text())
        if block["content"].startswith("---\n")
    ]


def schema_property_names(node) -> set[str]:
    if isinstance(node, dict):
        names = set(node.get("properties", {}))
        return names.union(*(schema_property_names(child) for child in node.values()))
    if isinstance(node, list):
        return set().union(*(schema_property_names(child) for child in node))
    return set()


def test_there_are_examples():
    assert EXAMPLES


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example_validates(path: Path):
    assert validate_file(path) == []


def test_every_full_playbook_in_the_spec_validates(tmp_path: Path):
    playbooks = full_playbooks_in_spec()
    assert playbooks
    for text in playbooks:
        name = yaml.safe_load(text.split("---\n")[1])["name"]
        path = tmp_path / f"{name}.md"
        path.write_text(text)
        assert validate_file(path) == [], name


def test_every_schema_property_is_documented_in_the_spec():
    names = schema_property_names(json.loads((ROOT / "schema" / "playbook.schema.json").read_text()))
    undocumented = {name for name in names if f"`{name}`" not in spec_text()}
    assert undocumented == set()


@pytest.mark.parametrize("heading", ["Layout", "Fields", "Engine duties", "No-engine fallback"])
def test_spec_has_section(heading: str):
    assert re.search(rf"^## {heading}$", spec_text(), re.MULTILINE)
