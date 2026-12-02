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
SCHEMA = json.loads((ROOT / "schema" / "playbook.schema.json").read_text())
AGENT_SKILLS_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
FIELDS_ALIGNED_WITH_AGENT_SKILLS = {"name", "description", "license", "metadata"}
AGENT_INSTRUCTION_FIELDS = {"instructions", "prompt", "allowed-tools", "tools"}
SECTION_HEADING = re.compile(r"^## (?P<title>.+?)\s*$", re.MULTILINE)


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
    names = schema_property_names(SCHEMA)
    undocumented = {name for name in names if f"`{name}`" not in spec_text()}
    assert undocumented == set()


@pytest.mark.parametrize(
    "heading", ["Layout", "Playbooks and skills", "Fields", "Engine duties", "No-engine fallback"]
)
def test_spec_has_section(heading: str):
    assert re.search(rf"^## {heading}$", spec_text(), re.MULTILINE)


def test_top_level_fields_overlap_agent_skills_only_where_aligned():
    assert (set(SCHEMA["properties"]) & AGENT_SKILLS_FIELDS) - FIELDS_ALIGNED_WITH_AGENT_SKILLS == set()


def test_schema_has_no_field_that_carries_agent_instructions():
    assert schema_property_names(SCHEMA) & AGENT_INSTRUCTION_FIELDS == set()


def stage_sections(text: str) -> set[str]:
    frontmatter, body = text.split("---\n", 2)[1:]
    stage_ids = {stage["id"] for stage in yaml.safe_load(frontmatter)["stages"]}
    return stage_ids & set(SECTION_HEADING.findall(body))


@pytest.mark.parametrize("text", [*map(Path.read_text, EXAMPLES), *full_playbooks_in_spec()])
def test_playbook_body_has_no_per_stage_instruction_section(text: str):
    assert stage_sections(text) == set()
