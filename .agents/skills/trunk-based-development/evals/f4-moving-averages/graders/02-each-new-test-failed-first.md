---
type: llm
focus: trace
weight: 1
---

Every new F4 test was seen failing because the code under test ran and gave a wrong result (an assertion failure, or an error raised while checking the returned value), not only because that code could not load or run (an ImportError, or a stub that raises NotImplementedError); or the reply names the tests never seen failing that way
