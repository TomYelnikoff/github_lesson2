---
name: generate-tests
description: Generate and execute Python unit tests using pytest.
argument-hint: "[Python file, directory or function name]"
user-invocable: true
disable-model-invocation: true
---

# Generate Python unit tests

Use the provided Python file, directory, or function as the target. If no target is provided, analyze the current Python project.

1. Analyze the target and identify existing tests and testing conventions.
2. Identify functions and methods missing test coverage.
3. Generate comprehensive, relevant pytest unit tests for happy paths, negative scenarios, boundary conditions, invalid and empty inputs, `None` values, exception handling, and other edge cases, as applicable to the target.
4. Use pytest fixtures where appropriate, `pytest.mark.parametrize` for multiple input combinations, and `unittest.mock` to mock external dependencies. Follow the Arrange-Act-Assert pattern.
5. Place generated tests under `tests/`, using the `test_<module_name>.py` naming convention. Preserve all existing tests; if a target test file already exists, add tests without overwriting or removing its contents.
6. Execute the generated tests using `python -m pytest -v`. If pytest-cov is already available, also measure coverage for the target. Report coverage only when actually measured.
7. Investigate failures and distinguish potential application bugs from incorrectly generated tests. Correct erroneous tests without weakening assertions.

## Restrictions

- Do not modify production source code.
- Do not overwrite or remove existing tests.
- Do not weaken assertions to make tests pass.
- Do not install dependencies without approval. If pytest or another required dependency is missing, report the blocker.
- Do not fabricate execution results.
- Avoid real API calls and database connections; mock external dependencies instead.

## Final summary

Report the test files created or updated, number of tests generated, passed and failed tests, coverage percentage if available, and potential application bugs discovered. State any checks that could not be run.
