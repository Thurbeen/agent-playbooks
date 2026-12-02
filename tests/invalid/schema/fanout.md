---
name: fanout
description: The playbook splits work inside a run.
stages:
  - id: build
    skill: build
fanout: {units: separate}
done_when: [the change is built]
---
