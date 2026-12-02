---
name: custom-approval-class
description: A gate guards a custom class next to a standard one, and an external gate follows.
stages:
  - id: build
    skill: build
    outputs: {plan: string!}
  - id: publish
    skill: publish
    when: the build produced a change
    outputs: {changeUrl: string!}
  - id: release
    playbook: release
gates:
  - id: budget
    after: build
    by: person
    approval: [spend, x-cloud-budget]
    when: the change adds a paid resource
    options: [approve, trim, drop]
    on_reject: {trim: build, drop: end}
  - id: merge
    after: publish
    by: external
done_when: [the change is merged]
---

Builds a change, publishes it, and stops for a person when it adds a paid resource.
