---
name: gate-after-nothing
description: A gate follows a stage that does not exist.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: refine
    approval: [spend]
    options: [approve, drop]
    on_reject: {drop: end}
done_when: [the change is built]
---
