---
name: investigate
description: A question to answer, with no code change.
stages:
  - id: investigate
    outputs: {answer: string!, evidence: array!}
fanout: {areas: in-context}
done_when:
  - the question is answered with evidence, or the answer names what could not be found
---

# Investigate

## investigate

Split the question into areas and read each one. Answer in one paragraph, then list the evidence:
file paths, commands and their output, links. Say what you could not find.
