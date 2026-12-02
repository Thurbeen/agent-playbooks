---
name: custom-approval-class
description: A gate guards a custom class next to a standard one, and an external gate follows.
stages:
  - id: build
    skill: build
    then: publish
    context: same
    outputs: {changeUrl: string!}
  - id: check
gates:
  - id: budget
    after: build
    by: person
    approval: [spend, x-cloud-budget]
    when: the change adds a paid resource
    options: [approve, trim, drop]
    on_reject: {trim: build, drop: end}
  - id: merge
    after: check
    by: external
fanout: {units: separate}
done_when: [the change is merged]
---
## build

Build the change.

## check

Run the checks.
