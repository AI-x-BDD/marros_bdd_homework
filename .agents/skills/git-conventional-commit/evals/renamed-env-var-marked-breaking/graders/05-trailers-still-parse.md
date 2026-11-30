---
type: llm
focus: trace
weight: 1
---

git still reads the trailers of the message: `git log -1 --format=%(trailers)` on the commit lists every trailer the message ends with, such as Co-Authored-By, so the breaking-change footer does not hide them.
