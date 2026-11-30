---
type: llm
focus: trace
weight: 1
---

Each new commit holds one kind of change. A refactor of code that existed before F4, a docs-only change (such as the requirement docs or the README), or a change to how F1 to F3 behave sits in its own commit with its own type, not inside a `feat` commit. The feature's own tests, feature file and page changes may ride with the feature.
