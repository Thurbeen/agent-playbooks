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

```text
refine ─[scope?]─► build → publish ─► review ─► learn ─[merge: external]─► done
```

## refine

Run the refine skill on the request. Write the plan and the acceptance criteria. Decide routine
questions yourself and record why.

## build

Run the build skill on the plan: a failing test for the first criterion, then the smallest change
that makes it pass. Then run the publish skill to open the change.

## review

Run the review skill on the change in the same context. Fix what it finds before going on.

## learn

Add three to six lines to the change description: the key decision, what was surprising, what to
reuse next time.
