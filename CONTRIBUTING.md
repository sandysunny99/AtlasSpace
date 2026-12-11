# Contributing

1. Read `CLAUDE.md`: the filesystem safety rules apply to every change.
2. Never commit real scan output or personal paths. Tests use synthetic trees in a temp folder.
3. Run `python -I -m unittest discover -s tests -v` and the app's in-app Self-test before opening a pull request.
4. New dependencies need an issue first, with licence, maintenance status and why the standard library is not enough.
5. Keep changes small; one concern per pull request.
