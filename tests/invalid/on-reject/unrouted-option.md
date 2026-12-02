---
name: unrouted-option
description: An option after the first has no route.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: build
    approval: [spend]
    options: [approve, revise, drop]
    on_reject: {drop: end}
done_when: [the change is built]
---
