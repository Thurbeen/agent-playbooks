---
name: twice
description: Two stages share one id.
stages:
  - id: build
    skill: build
  - id: build
    skill: test
done_when: [the change is built]
---
