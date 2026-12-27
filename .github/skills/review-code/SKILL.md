---
name: review-code
description: Review all uncommitted Git changes for bugs, security issues, performance problems, and missing tests. Invoke manually with /review-code.
disable-model-invocation: true
---

# Review code

Review the current working tree without modifying source code or changing Git state.

1. Check whether the current directory is in a Git repository. If not, report that the Git review cannot run and stop.
2. Inspect Git status and review all staged and unstaged changes, including untracked, non-ignored files. Read relevant surrounding code and existing tests to understand the changes. If there are no changes, report that and stop; do not substitute a branch or commit review.
3. Identify actionable bugs, security issues, performance problems, and missing tests caused by or directly relevant to the changes. Check for security impact without exposing secrets or executing untrusted code.
4. Rank findings by severity (critical, high, medium, low). For each finding, give a concise title, its file and line, the failure or risk, and a recommended fix. Describe conditions needed to trigger the issue and note uncertainty where relevant.
5. Present the findings first, ordered by severity. If none are found, say so explicitly. Summarize any relevant review limitations or checks not performed.

Use read-only inspection. Do not edit files, apply fixes, stage changes, or create commits. Do not run tests or other commands that write to the working tree.
