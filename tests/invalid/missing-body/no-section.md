---
name: no-section
description: A stage with neither skill nor playbook has no body section.
stages:
  - id: build
    skill: build
  - id: check
done_when: [the change is built]
---
## build

Build it.
