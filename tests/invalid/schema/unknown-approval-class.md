---
name: unknown-approval-class
description: A gate guards a class that is neither standard nor x-prefixed.
stages:
  - id: build
    skill: build
gates:
  - id: scope
    after: build
    approval: [budget]
    options: [approve, drop]
    on_reject: {drop: end}
done_when: [the change is built]
---
