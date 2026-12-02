---
name: context
description: A stage asks to share the previous run's context.
stages:
  - id: build
    skill: build
    context: same
done_when: [the change is built]
---
