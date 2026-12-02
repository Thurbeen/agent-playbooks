---
name: engine-mode
description: A stage uses an engine-specific key instead of context.
stages:
  - id: build
    skill: build
    mode: inline
done_when: [the change is built]
---
