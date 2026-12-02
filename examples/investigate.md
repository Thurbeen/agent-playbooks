---
name: investigate
description: Answers a question with evidence, with no code change.
stages:
  - id: answer
    skill: investigate
    outputs: {answer: string!, evidence: array!}
  - id: report
    skill: write-report
    when: the person asked for a written report
    outputs: {reportUrl: string!}
done_when:
  - the question is answered with evidence, or the answer names what could not be found
---
