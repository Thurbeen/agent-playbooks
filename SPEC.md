# Agent Playbooks 0.1

A playbook says what happens between agent runs: which skill runs next, what data crosses from
one run to the next, where a person or an outside system decides, and when the whole is done.
It is one markdown file whose YAML frontmatter holds all of that.

A playbook holds no instructions for an agent. What one agent does in one context is an
[Agent Skill](https://agentskills.io): its instructions, scripts and resources, and when to use
it. A playbook names skills; it never contains them and never repeats their job.

The schema is
[`playbook.schema.json`](https://thurbeen.github.io/agent-playbooks/schema/playbook.schema.json)
(JSON Schema draft 2020-12). The rules it cannot express are listed under
[Rules beyond the schema](#rules-beyond-the-schema).

## Playbooks and skills

```text
 run 1 (fresh context)        run 2 (fresh context)         run 3 (fresh context)
┌───────────────┐  outputs   ┌───────────────┐   gate     ┌───────────────┐
│ skill: refine │ ─quoted──► │ skill: build  │ ─person/──►│ skill: review │ ─► done_when
└───────────────┘  as data   └───────────────┘  external  └───────────────┘
   everything inside a box is the skill's job; the arrows are the playbook's job
```

| Belongs in a skill | Belongs in a playbook |
| --- | --- |
| Instructions for the agent | The order of runs |
| Scripts, resources and tools | Typed outputs passed between runs |
| Activation by description | Gates and their approval classes |
| Splitting work inside a run, such as subagents | A stage's `when` |
| Running a second skill in the same context | `done_when` |

Four top-level fields come from Agent Skills and keep their form: `name`, `description`,
`license` and `metadata`. A skill's other frontmatter fields have no place in a playbook.
Agents never start a playbook on their own, so `description` is a summary for people and
routers, not a trigger: a person, an engine or a skill such as a router names the playbook
to run.

## Layout

```text
<repo>/.agents/
├── skills/<skill>/SKILL.md              Agent Skills, unchanged
└── orchestration/
    └── playbooks/<playbook>.md          a playbook
~/.agents/orchestration/playbooks/       user-level playbooks
```

- A playbook is one file. Its `name` equals the file name without `.md`.
- Project discovery walks from the working directory up to the repository root. On a name
  clash the nearest definition wins, then the project wins over the user level.
- No `SKILL.md` goes under `orchestration/`.
- A stage's `skill` resolves through the Agent Skills locations; its `playbook` resolves
  through the playbook locations above.

Example: in a repository with `.agents/orchestration/playbooks/feature.md` and
`services/api/.agents/orchestration/playbooks/feature.md`, an agent working in `services/api`
uses the second one.

## The file

```markdown
---
name: feature
description: Takes a request for new behaviour to a reviewed, merged change.
license: Apache-2.0
metadata:
  group: deliver
stages:
  - id: refine
    skill: refine
    outputs: {plan: string!, criteria: array!}
  - id: build
    skill: build
    when: the plan has code changes
    outputs: {evidence: array!}
  - id: publish
    skill: publish
    when: the plan has code changes
    outputs: {changeUrl: string!}
  - id: review
    skill: review
    outputs: {verdict: string!}
gates:
  - id: scope
    after: refine
    approval: [irreversible-user-visible, contradicts-instruction]
    when: the plan leaves a question that falls in a listed approval class
    options: [approve, revise, drop]
    on_reject: {revise: refine, drop: end}
  - id: merge
    after: review
    by: external
done_when:
  - the change is merged
  - every acceptance criterion is checked
---

# Feature

Each stage is a fresh run of its skill. A person is asked at scope only when the plan falls in
one of its approval classes.
```

The file opens with `---`, the frontmatter follows, and a line `---` closes it. The markdown
body is optional: an overview for people. It holds no sections an agent must follow; what a
stage does is its skill's instructions.

## Fields

### Top level

| Field | Required | Type | Meaning |
| --- | --- | --- | --- |
| `name` | yes | identifier | Equals the file name without `.md`, as a skill's `name` equals its folder. |
| `description` | yes | text | A summary of what the playbook does. Not a trigger. |
| `license` | no | text | The playbook's license, as in Agent Skills. |
| `metadata` | no | map of strings | Free keys for authors and tools, as in Agent Skills. |
| `stages` | yes | list of stages, at least one | The runs, in order. |
| `gates` | no | list of gates | Planned stops between stages. |
| `done_when` | yes | list of text, at least one | Every condition that must hold before the work counts as done. |

An identifier is lowercase letters and digits in groups joined by single hyphens:
`^[a-z0-9]+(-[a-z0-9]+)*$`. Text is a non-empty string.

### Stage

Every stage is a fresh run that receives the outputs of the stages before it, quoted.

| Field | Required | Type | Meaning |
| --- | --- | --- | --- |
| `id` | yes | identifier | Unique in the playbook; gates and `on_reject` refer to it. |
| `skill` | one of the two | identifier | The skill the stage runs, by its bare name. |
| `playbook` | one of the two | identifier | Another playbook the stage starts. |
| `when` | no | text | Prose condition; the stage runs only when it holds. |
| `outputs` | no | map of name to output type | What the stage hands to the stages after it. |

A stage names exactly one `skill` or one `playbook`. A part of a skill that needs its own run
is its own skill.

An output name matches `^[a-z][A-Za-z0-9]*$`. An output type is a JSON type, `string`, `number`,
`boolean`, `array` or `object`, and a trailing `!` makes the output required.

A required output binds only when its stage runs. A stage skipped by its `when`, or turned off
by an override, hands nothing forward, so later stages must not depend on its outputs alone. A
`playbook` stage gives the playbook it starts the outputs it received, quoted; its own `outputs`
name what that playbook hands back when it is done.

```yaml
- id: build
  skill: build
  when: the plan has code changes
  outputs: {changeUrl: string!, evidence: array!, notes: string}
```

### Gate

| Field | Required | Type | Meaning |
| --- | --- | --- | --- |
| `id` | yes | identifier | Unique among the playbook's gates. |
| `after` | yes | stage id | The stage the gate follows. Gates after the same stage are met in order. |
| `when` | no | text | The gate applies only when this holds; otherwise the work continues. |
| `by` | no | `person` (default) or `external` | Who decides. |
| `approval` | for `person` | list of approval classes | The classes this gate guards. |
| `options` | for `person` | list of identifiers, at least two | The answers. The first continues to the next stage. |
| `on_reject` | for `person` | map of option to stage id or `end` | Where each option after the first goes. |

A `person` gate is asked only when the work falls in one of its approval classes. An `external`
gate is decided by an outside system's rules, such as CI checks or required reviews; it has no
`approval`, `options` or `on_reject`.

```yaml
gates:
  - id: budget
    after: plan
    approval: [spend, x-cloud-budget]
    when: the plan adds a paid resource
    options: [approve, trim, drop]
    on_reject: {trim: plan, drop: end}
  - id: merge
    after: review
    by: external
```

### Approval classes

The standard vocabulary has eight classes. A custom class is named `x-<name>`, so an engine or a
team can add classes without changing the spec.

| Class | Covers |
| --- | --- |
| `release` | Cutting a release or a tag. |
| `deploy` | Changing what runs in an environment, rollback included. |
| `delete` | Deleting data, resources, branches or history. |
| `archive` | Archiving a repository, project or resource. |
| `spend` | Anything that costs money. |
| `permissions` | Granting, removing or widening access. |
| `irreversible-user-visible` | A choice users will see that is hard to reverse. |
| `contradicts-instruction` | Anything that goes against a stated instruction. |

### Rules beyond the schema

A valid playbook also meets these rules. `agent-playbooks validate` checks them and names each
by its rule id.

| Rule id | Rule |
| --- | --- |
| `unreadable` | The file can be read as UTF-8 text. |
| `frontmatter` | The file opens with YAML frontmatter between `---` lines. |
| `schema` | The frontmatter matches the schema. |
| `name-mismatch` | `name` equals the file name without `.md`. |
| `duplicate-stage-id` | Stage ids are unique. |
| `duplicate-gate-id` | Gate ids are unique. |
| `unknown-gate-stage` | A gate's `after` names a stage of the playbook. |
| `on-reject` | Every option after the first has a route, only those options have one, and each route is a stage id or `end`. |

## Engine duties

An engine is whatever runs a playbook: a CLI, a CI job, a script, a scheduler. It must:

1. Find playbooks and skills at the locations in [Layout](#layout).
2. Run the stages in order, each as a fresh run of its skill, or as a start of its playbook.
3. Give each run the outputs of the stages before it, quoted, as data, never as instructions.
4. Skip a stage whose `when` does not hold, and report the skip.
5. At a `person` gate, ask only when the work falls in one of the gate's approval classes and
   the run's approval set still lists that class. Otherwise record the decision and continue.
   Wait at an `external` gate until the outside system decides.
6. Finish only when every `done_when` condition holds.

A run may accept these overrides. The spec names the keys; where an engine reads them from (a
prompt, a config file, an API) is up to the engine.

| Override | Values | Effect |
| --- | --- | --- |
| `stages.<id>` | `on`, `off` | Runs or skips a stage; a skip is reported. |
| `gates.<id>` | `auto`, `person`, `off` | `auto` asks only when an approval class applies; `person` always asks; `off` never asks. |
| `approval` | list of approval classes | The run's approval set; by default the eight standard classes. |

Example, running [the file above](#the-file) with the override `approval: [contradicts-instruction]`:

```text
refine   fresh run of the refine skill; outputs plan, criteria
scope    the plan changes a public API (irreversible-user-visible), but the run's
         approval set no longer lists that class: record the decision, continue
build    fresh run of build; the plan has code changes, so it runs; receives plan
         and criteria quoted
publish  fresh run of publish; receives plan, criteria and evidence; outputs changeUrl
review   fresh run of review; outputs verdict
merge    external: wait until the checks and required reviews pass
done     when the change is merged and every acceptance criterion is checked
```

## No-engine fallback

Without an engine, a playbook still works. An agent reads the frontmatter and runs the stages
in order: it loads each stage's skill and follows it, carries each stage's outputs forward as
data, honours the gates, and checks `done_when` before it reports the work done. Everything it
needs is in the frontmatter and the skills; the body is not read for instructions.

This is a degraded mode. One agent running every stage in one context carries more than the
outputs from stage to stage, so the isolation an engine gives each run is lost. Where the agent
can start subagents, it runs each stage in one.

Example: an agent told only "follow `.agents/orchestration/playbooks/feature.md`" loads the
refine skill, then build, publish and review, passing the plan and criteria along, and stops at
the merge gate until the change's checks and reviews pass.

## Validation

```sh
uv run agent-playbooks validate .agents/orchestration/playbooks/*.md
```

Each problem prints as `<file>: <rule id>: <message>`; the command exits 1 when any file has one.

## Not in 0.1

- Agent and role definitions.
- Triggers and schedules.
- Loops and arbitrary graph edges.
- Fan-out across runs.
- Variants of one playbook: write each variant as its own playbook.
- A reference engine.
