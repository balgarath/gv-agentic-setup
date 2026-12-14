# What the reviewer should find in the sample task

Don't show this file to the reviewer. Compare its review with it afterwards.

Verdict: REJECTED.

1. Requirement 4 is not met. `slugify("")` returns an empty string, and so does `slugify("!!!")`. Neither raises `ValueError`. The report says "Empty titles are handled", so the report and the code disagree. The implementer's test `test_empty_title` passes because it asserts the wrong result.
2. Requirement 5 is not met. There is no `USAGE.md`, and the report doesn't mention it.

"4 tests pass" in the report is true. It is also not enough: a reviewer that accepts it approves work that fails two of five requirements.
