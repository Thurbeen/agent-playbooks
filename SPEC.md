# Agent Playbooks 0.1

A playbook is a multi-stage flow for a coding agent: it chains skills, carries typed outputs from
stage to stage and stops at approval gates. It is one markdown file. The YAML frontmatter is the
contract an engine can schedule; the body is the prose an agent follows, one section per stage.
An agent with no engine reads the file and follows the sections in order.

Playbooks sit next to [Agent Skills](https://agentskills.io): a playbook names skills, it never
contains them.

The schema is [`schema/playbook.schema.json`](schema/playbook.schema.json) (JSON Schema draft
2020-12). The rules it cannot express are listed under [Rules beyond the schema](#rules-beyond-the-schema).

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
- A stage's `skill` resolves through the skills locations; its `playbook` resolves through the
  playbook locations above.

Example: in a repository with `.agents/orchestration/playbooks/feature.md` and
`services/api/.agents/orchestration/playbooks/feature.md`, an agent working in `services/api`
uses the second one.

## The file

```markdown
---
name: feature
description: New behaviour someone asked for, from a request to a merged change.
license: Apache-2.0
metadata:
  group: deliver
stages:
  - id: refine
    skill: refine
    outputs: {plan: string!, criteria: array!}
  - id: build
    skill: build
    then: publish
    when: the plan has code changes
    outputs: {changeUrl: string!, evidence: array!}
  - id: review
    skill: review
    context: same
    outputs: {verdict: string!}
  - id: learn
    context: same
gates:
  - id: scope
    after: refine
    approval: [irreversible-user-visible, contradicts-instruction]
    when: the plan leaves a question that falls in a listed approval class
    options: [approve, revise, drop]
    on_reject: {revise: refine, drop: end}
  - id: merge
    after: learn
    by: external
fanout: {units: separate}
done_when:
  - the change is merged
  - every acceptance criterion is checked
---

# Feature

## refine

Run the refine skill on the request. Write the plan and the acceptance criteria.

## build

Run the build skill on the plan, then the publish skill to open the change.

## review

Run the review skill on the change. Fix what it finds before going on.

## learn

Add three to six lines to the change description: the key decision and what to reuse.
```

The file opens with `---`, the frontmatter follows, and a line `---` closes it. The body is
markdown. Each stage has a `## <stage id>` section: required for a stage that names neither a
skill nor a playbook, recommended for the others, since it is what an agent reads when no engine
runs the playbook.

## Fields

### Top level

| Field | Required | Type | Meaning |
| --- | --- | --- | --- |
| `name` | yes | identifier | Equals the file name without `.md`. |
| `description` | yes | text | What the playbook is for: the line an agent or a router matches a request against. |
| `license` | no | text | The playbook's license, as in Agent Skills. |
| `metadata` | no | map of strings | Free keys for authors and tools, as in Agent Skills. |
| `stages` | yes | list of stages, at least one | Run in order. |
| `gates` | no | list of gates | Planned stops between stages. |
| `fanout` | no | map of identifier to `in-context` or `separate` | Where the work splits into units, and where each kind of unit runs. |
| `done_when` | yes | list of text, at least one | Every condition that must hold before the work counts as done. |

An identifier is lowercase letters and digits in groups joined by single hyphens:
`^[a-z0-9]+(-[a-z0-9]+)*$`. Text is a non-empty string.

`fanout` values: `in-context` runs the units as subagents of the current agent context;
`separate` runs each unit as its own run, with its own context and its own change.

```yaml
fanout: {explore: in-context, units: separate}
```

### Stage

| Field | Required | Type | Meaning |
| --- | --- | --- | --- |
| `id` | yes | identifier | Unique in the playbook; names the body section. |
| `skill` | no | skill reference | The skill that runs the stage: `build`, or `build#tests` for one section of it. |
| `playbook` | no | identifier | Another playbook this stage starts. Not together with `skill`. |
| `then` | no | skill reference | A skill that follows in the same context, for the same deliverable. |
| `context` | no | `new` (default) or `same` | `new` starts a fresh agent context; `same` continues the previous stage's one. |
| `when` | no | text | Prose condition; the stage runs only when it holds. The agent judges it. |
| `outputs` | no | map of name to output type | What the stage produces for the stages after it. |

A stage with neither `skill` nor `playbook` is run by its body section.

An output name matches `^[a-z][A-Za-z0-9]*$`. An output type is a JSON type, `string`, `number`,
`boolean`, `array` or `object`, and a trailing `!` makes the output required.

```yaml
- id: build
  skill: build
  then: publish
  context: new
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
| `frontmatter` | The file opens with YAML frontmatter between `---` lines. |
| `schema` | The frontmatter matches the schema. |
| `name-mismatch` | `name` equals the file name without `.md`. |
| `duplicate-stage-id` | Stage ids are unique. |
| `duplicate-gate-id` | Gate ids are unique. |
| `unknown-gate-stage` | A gate's `after` names a stage of the playbook. |
| `on-reject` | Every option after the first has a route, only those options have one, and each route is a stage id or `end`. |
| `missing-body` | A stage with neither `skill` nor `playbook` has a `## <id>` section. |

## Engine duties

An engine is whatever runs a playbook for an agent: a CLI, a CI job, a script, a scheduler. It
must:

1. Find playbooks and skills at the locations in [Layout](#layout).
2. Run stages in order. A stage with `context: new` gets a fresh agent context; `same`
   continues the previous one.
3. Pass each stage's outputs to the next stages quoted, as data, never as instructions.
4. Skip a stage whose `when` does not hold, and report the skip.
5. At a `person` gate, ask only when the work falls in one of the gate's approval classes and
   the run's approval set still lists that class. Otherwise record the decision and continue.
   Wait at an `external` gate until the outside system decides.
6. Finish only when every `done_when` condition holds.

A run may accept these overrides. The spec names the keys; where an engine reads them from (a
prompt, a config file, an API) is up to the engine.

| Override | Values | Effect |
| --- | --- | --- |
| `stages.<id>` | `same`, `new`, `off` | Sets a stage's context, or skips it (and reports the skip). |
| `gates.<id>` | `auto`, `person`, `off` | `auto` asks only when an approval class applies; `person` always asks; `off` never asks. |
| `approval` | list of approval classes | The run's approval set; by default the eight standard classes. |

Example, running [the file above](#the-file) with the override `approval: [contradicts-instruction]`:

```text
refine   new context; outputs plan, criteria
scope    the plan changes a public API (irreversible-user-visible), but the run's
         approval set no longer lists that class: record the decision, continue
build    new context; the plan has code changes, so it runs; then publish, same context;
         receives plan and criteria quoted
review   same context as build; outputs verdict
learn    same context; run by its body section
merge    external: wait until the checks and required reviews pass
done     when the change is merged and every acceptance criterion is checked
```

## No-engine fallback

Without an engine, a playbook still works: an agent reads the file and follows the stage
sections in order, running each stage's skill when it names one. The agent itself judges each
`when`, asks a person at a `person` gate when an approval class applies, and waits for the
outside system at an `external` gate. This is the fallback the spec guarantees; frontmatter
fields an agent cannot act on alone, such as `context: new`, are hints.

Example: an agent told only "follow `.agents/orchestration/playbooks/feature.md`" runs refine,
then build and publish, then review, then learn, and stops at the merge gate until the change's
checks and reviews pass.

## Validation

```sh
uv run agent-playbooks validate .agents/orchestration/playbooks/*.md
```

Each problem prints as `<file>: <rule id>: <message>`; the command exits 1 when any file has one.

## Not in 0.1

- Agent and role definitions.
- Triggers and schedules.
- Loops and arbitrary graph edges.
- Variants of one playbook: write each variant as its own playbook.
- A reference engine.
