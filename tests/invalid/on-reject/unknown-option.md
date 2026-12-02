---
name: unknown-option
description: on_reject routes an option the gate does not offer.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: build
    approval: [spend]
    options: [approve, drop]
    on_reject: {drop: end, revise: build}
done_when: [the change is built]
---
