---
name: same-gate
description: Two gates share one id.
stages:
  - id: build
    skill: build
gates:
  - id: merge
    after: build
    by: external
  - id: merge
    after: build
    by: external
done_when: [the change is built]
---
