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

```text
refine ─[scope?]─► build ─► publish ─► review ─[merge: external]─► done
```

Each stage is a fresh run of its skill. The plan and criteria from refine reach every later
stage; a person is asked at scope only when the plan falls in one of its approval classes.
