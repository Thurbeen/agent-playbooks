import re
from dataclasses import dataclass, field

import yaml

FRONTMATTER = re.compile(r"\A---\n(?P<frontmatter>.*?)^---[ \t]*$", re.DOTALL | re.MULTILINE)
GATE_DECIDER = {"person": "person", "forge": "external"}


@dataclass
class MappedPlaybook:
    name: str
    text: str
    new_skills: list[str] = field(default_factory=list)
    lost_shared_context: list[str] = field(default_factory=list)
    outputs_to_split: list[str] = field(default_factory=list)


def map_playbook(text: str) -> list[MappedPlaybook]:
    source = yaml.safe_load(FRONTMATTER.match(text)["frontmatter"])
    stages, new_skills, lost_shared_context, outputs_to_split, gate_moves = [], [], [], [], {}
    for stage in source["stages"]:
        mapped = {"id": stage["id"], **run_of(stage, source["name"], new_skills)}
        mapped.update({key: stage[key] for key in ("when", "outputs") if key in stage})
        if stage.get("mode") == "inline":
            lost_shared_context.append(stage["id"])
        stages.append(mapped)
        if "then" in stage:
            follower = {"id": stage["then"], "skill": stage["then"]}
            follower.update({key: stage[key] for key in ("when",) if key in stage})
            stages.append(follower)
            if "outputs" in stage:
                outputs_to_split.append(stage["id"])
            lost_shared_context.append(stage["then"])
            gate_moves[stage["id"]] = stage["then"]
    playbook = {
        "name": source["name"],
        "description": source["when"],
        "metadata": {"group": source["group"]},
        "stages": stages,
        **({"gates": [map_gate(gate, gate_moves) for gate in source["gates"]]} if "gates" in source else {}),
        "done_when": source["done_when"],
    }
    variants = [
        {**playbook, "name": f"{playbook['name']}-{variant}", "description": line}
        for variant, line in source.get("variants", {}).items()
    ]
    return [
        MappedPlaybook(
            name=frontmatter["name"],
            text=f"---\n{yaml.safe_dump(frontmatter, sort_keys=False)}---\n",
            new_skills=new_skills,
            lost_shared_context=lost_shared_context,
            outputs_to_split=outputs_to_split,
        )
        for frontmatter in [playbook, *variants]
    ]


def run_of(stage: dict, playbook_name: str, new_skills: list[str]) -> dict:
    if "playbook" in stage:
        return {"playbook": stage["playbook"]}
    skill = stage["skill"].replace("#", "-") if "skill" in stage else f"{playbook_name}-{stage['id']}"
    if skill != stage.get("skill"):
        new_skills.append(skill)
    return {"skill": skill}


def map_gate(gate: dict, gate_moves: dict[str, str]) -> dict:
    mapped = {**gate, "after": gate_moves.get(gate["after"], gate["after"])}
    if "by" in gate:
        mapped["by"] = GATE_DECIDER[gate["by"]]
    return mapped
