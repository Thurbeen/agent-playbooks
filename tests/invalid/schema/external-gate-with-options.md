---
name: external-gate-with-options
description: An external gate offers options, but the outside system decides.
stages:
  - id: build
    skill: build
gates:
  - id: merge
    after: build
    by: external
    options: [approve, drop]
done_when: [the change is built]
---
