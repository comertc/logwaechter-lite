# Contributing

LogWächter Lite is intentionally small. Changes should keep the rules, data flow, and
security boundaries understandable without introducing infrastructure that the
project does not need.

## Before opening a pull request

1. Create a focused branch.
2. Keep unrelated changes in separate commits.
3. Add or update tests for changed behaviour.
4. Run the backend and frontend checks documented in the README.
5. Confirm that no `.env`, log, database, coverage, build, or dependency directory is
   staged.

Commit messages should be short and close to Conventional Commits, for example:

```text
fix(import): reject non-UTF-8 files
feat(alerts): add analyst notes
docs: clarify local setup
```

Use only synthetic data and reserved documentation IP ranges in tests and examples.
Please discuss broad architectural changes before implementing them.
