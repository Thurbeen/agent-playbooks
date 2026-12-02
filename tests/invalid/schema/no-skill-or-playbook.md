---
name: no-skill-or-playbook
description: A stage names neither a skill nor a playbook.
stages:
  - id: build
    when: the plan has code changes
done_when: [the change is built]
---
