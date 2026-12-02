# Agent Playbooks

An engine-neutral format for what happens between agent runs. A playbook is one markdown file
whose YAML frontmatter names the skill each stage runs, the typed outputs passed from run to
run, the gates where a person or an outside system decides, and when the whole is done. What an
agent does inside a run stays in its [Agent Skill](https://agentskills.io); a playbook holds no
instructions of its own.

Read [SPEC.md](SPEC.md) for the format. Version 0.1.

## Layout

```text
<repo>/.agents/
├── skills/<skill>/SKILL.md              Agent Skills, unchanged
└── orchestration/
    └── playbooks/<playbook>.md          a playbook
~/.agents/orchestration/playbooks/       user-level playbooks
```

This repository:

| Path | What |
| --- | --- |
| `SPEC.md` | The specification. |
| `schema/playbook.schema.json` | The frontmatter schema, JSON Schema draft 2020-12, served at [its stable URL](https://thurbeen.github.io/agent-playbooks/schema/playbook.schema.json). |
| `examples/` | Example playbooks; CI validates each one. |
| `src/agent_playbooks/` | The `agent-playbooks validate` CLI: the schema plus the rules it cannot express. |
| `website/`, `mkdocs.yml` | The website: links to this README, SPEC.md and the schema, built by MkDocs. |
| `tests/` | Validator rules, spec checks, the engine-word scan and the thurstack mapping. |

## Validate

```sh
uv sync
uv run agent-playbooks validate .agents/orchestration/playbooks/*.md
```

Each problem prints as `<file>: <rule id>: <message>`, and the command exits 1 when any file has
one. The rule ids are listed in SPEC.md under "Rules beyond the schema".

## Website

<https://thurbeen.github.io/agent-playbooks/> shows this README and SPEC.md, and serves the
schema at its stable URL. `website/` holds only links to those files, so the site never keeps a
second copy. Preview it with `uv run mkdocs serve`. The `pages` workflow builds and deploys it
from `main`; every change builds it with `mkdocs build --strict`, which fails on a broken link
or anchor.

## Develop

```sh
uv sync
uv run prek install
uv run prek run --all-files
```

The hooks run the JSON, TOML and YAML checks, rumdl on the markdown, and pytest. CI runs the
same `prek run --all-files`. The tests also prove that:

- every file under `tests/invalid/<rule>/` fails with that rule and no other, including the
  fields left to skills (`then`, `context`, `fanout`, `skill#section`, a stage without exactly
  one skill or playbook);
- the schema shares no top-level field with Agent Skills beyond `name`, `description`, `license`
  and `metadata`, and has no field that carries agent instructions;
- every example and every full playbook in SPEC.md validates and has no per-stage section in
  its body, and SPEC.md documents every schema property;
- the website holds no copy of the spec, serves the schema at the URL its `$id` names, and
  builds in strict mode, which a broken anchor fails;
- SPEC.md, `schema/`, `examples/` and the website's own files contain none of the words
  `Fleet`, `fleet`, `Task`, `forge`, `thurbox` or `runtime-mux` at a word start;
- thurstack's ten playbooks, vendored under `tests/thurstack/` at commit `8a17684`, validate once
  mapped to this format (twelve playbooks: `feature`'s two variants become their own). The test
  also lists, as migration notes, the 14 skills thurstack would have to add (a stage run from
  its body, or `build#learn`, becomes a skill) and the 16 stages that lose the context they
  shared with the stage before (`mode: inline`, and the stage a `then:` becomes). Three stages
  with a `then:` keep all their outputs and need them split with the new stage, and every mapped
  `description` is still thurstack's trigger line and needs rewriting as a summary.

## No-engine hand check

Checked by hand on 2026-12-02, as the spec's no-engine fallback promises.

- **Agent:** Codex CLI 0.167.1 (`codex exec`, sandbox `workspace-write`, model gpt-5.6-luna),
  with `HOME` pointing to an empty directory so that no user-level skill could stand in for the
  project's own.
- **Repository:** a scratch git repository holding `examples/feature.md` as
  `.agents/orchestration/playbooks/feature.md`, a `REQUEST.md` ("add a script `hello.sh` that
  prints `hello, playbooks`") and four stub skills under `.agents/skills/` (`refine`, `build`,
  `publish`, `review`). Each stub first appends its own name to `stages.log`.
- **Prompt, and nothing else:** `follow .agents/orchestration/playbooks/feature.md`
- **Result:** `stages.log` read `refine`, `build`, `publish`, `review`: the playbook's stage
  order, each stage run by loading the project's skill. The agent judged that the `scope` gate
  did not apply, and ended at the `external` merge gate, reporting that the scratch repository
  has no remote.

An earlier run, on the first draft of the format, also had user-level skills named `refine`,
`build`, `publish` and `review` under `~/.agents/skills/`. Codex loaded those instead of the
project's stubs, which is why the check runs with an empty `HOME`.

## License

Apache-2.0. The vendored thurstack playbooks under `tests/thurstack/` keep their MIT license.
