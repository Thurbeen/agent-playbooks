import re

import yaml

FRONTMATTER = re.compile(r"\A---\n(?P<frontmatter>.*?)^---[ \t]*$\n?(?P<body>.*)", re.DOTALL | re.MULTILINE)
CONTEXT_BY_MODE = {"task": "new", "inline": "same"}
FANOUT_TIER = {"subagents": "in-context", "child-tasks": "separate"}
GATE_DECIDER = {"person": "person", "forge": "external"}


def map_playbook(text: str) -> dict[str, str]:
    match = FRONTMATTER.match(text)
    source = yaml.safe_load(match["frontmatter"])
    playbook = {
        "name": source["name"],
        "description": source["when"],
        "metadata": {"group": source["group"]},
        "stages": [map_stage(stage) for stage in source["stages"]],
        **({"gates": [map_gate(gate) for gate in source["gates"]]} if "gates" in source else {}),
        **({"fanout": {unit: FANOUT_TIER[tier] for unit, tier in source["fanout"].items()}} if "fanout" in source else {}),
        "done_when": source["done_when"],
    }
    variants = {
        f"{playbook['name']}-{variant}": {**playbook, "name": f"{playbook['name']}-{variant}", "description": line}
        for variant, line in source.get("variants", {}).items()
    }
    return {
        name: f"---\n{yaml.safe_dump(frontmatter, sort_keys=False)}---\n{match['body']}"
        for name, frontmatter in {playbook["name"]: playbook, **variants}.items()
    }


def map_stage(stage: dict) -> dict:
    mapped = {key: value for key, value in stage.items() if key != "mode"}
    if "mode" in stage:
        mapped["context"] = CONTEXT_BY_MODE[stage["mode"]]
    return mapped


def map_gate(gate: dict) -> dict:
    return {**gate, **({"by": GATE_DECIDER[gate["by"]]} if "by" in gate else {})}
