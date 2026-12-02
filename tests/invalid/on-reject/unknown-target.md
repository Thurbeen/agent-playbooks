---
name: unknown-target
description: A rejected option goes to a stage that does not exist.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: build
    approval: [spend]
    options: [approve, revise]
    on_reject: {revise: refine}
done_when: [the change is built]
---
