---
name: then
description: A stage chains a second skill in the same run.
stages:
  - id: build
    skill: build
    then: publish
done_when: [the change is built]
---
