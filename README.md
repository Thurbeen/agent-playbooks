# Agent Playbooks

An engine-neutral format for multi-stage agent flows. A playbook is one markdown file: YAML
frontmatter that an engine can schedule (stages, typed outputs, approval gates) and a body an
agent can follow with no engine at all. Playbooks chain [Agent Skills](https://agentskills.io);
they never contain them.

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
| `schema/playbook.schema.json` | The frontmatter schema, JSON Schema draft 2020-12. |
| `examples/` | Example playbooks; CI validates each one. |
| `src/agent_playbooks/` | The `agent-playbooks validate` CLI: the schema plus the rules it cannot express. |
| `tests/` | Validator rules, spec checks, the engine-word scan and the thurstack mapping. |

## Validate

```sh
uv sync
uv run agent-playbooks validate .agents/orchestration/playbooks/*.md
```

Each problem prints as `<file>: <rule id>: <message>`, and the command exits 1 when any file has
one. The rule ids are listed in SPEC.md under "Rules beyond the schema".

## Develop

```sh
uv sync
uv run prek install
uv run prek run --all-files
```

The hooks run the JSON, TOML and YAML checks, rumdl on the markdown, and pytest. CI runs the
same `prek run --all-files`. The tests also prove that:

- every file under `tests/invalid/<rule>/` fails with that rule and no other;
- every example and every full playbook in SPEC.md validates, and SPEC.md documents every
  schema property;
- SPEC.md, `schema/` and `examples/` contain none of the words `Fleet`, `fleet`, `Task`,
  `forge`, `thurbox` or `runtime-mux` at a word start;
- thurstack's ten playbooks, vendored under `tests/thurstack/` at commit `8a17684`, validate once
  mapped to this format (twelve playbooks: `feature`'s two variants become their own).

## No-engine hand check

Checked once by hand on 2026-12-02, as the spec's no-engine fallback promises.

- **Agent:** Codex CLI 0.167.1 (`codex exec`, sandbox `workspace-write`, model gpt-5.6-luna).
- **Repository:** a scratch git repository holding `examples/feature.md` as
  `.agents/orchestration/playbooks/feature.md`, a `REQUEST.md` ("add a script `hello.sh` that
  prints `hello, playbooks`") and four stub skills under `.agents/skills/` (`refine`, `build`,
  `publish`, `review`). Each stub first appends its own name to `stages.log`.
- **Prompt, and nothing else:** `follow .agents/orchestration/playbooks/feature.md`
- **Result:** `stages.log` read `refine`, `build`, `publish`, `review`, `learn`: the playbook's
  stage order. The agent also logged `learn`, a stage with no skill that runs from its body
  section. It wrote the plan, a test that passed, `hello.sh`, the change summary and a review
  verdict of approve. It did not stop at the `scope` gate. It ended at the `external` merge gate,
  reporting that merging was left undone: the scratch repository has no remote, and the sandbox
  kept `.git` read-only.

On a first attempt the same machine also had user-level skills named `refine`, `build`, `publish`
and `review` under `~/.agents/skills/`. Codex read those instead of the project's stubs. The
stage order was the same, but the run did not prove the project's skills were used, so it was
repeated with `HOME` pointing to an empty directory.

## License

Apache-2.0. The vendored thurstack playbooks under `tests/thurstack/` keep their MIT license.
