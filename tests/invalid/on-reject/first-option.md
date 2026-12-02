---
name: first-option
description: on_reject routes the first option, which always continues.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: build
    approval: [spend]
    options: [approve, drop]
    on_reject: {approve: end, drop: end}
done_when: [the change is built]
---
