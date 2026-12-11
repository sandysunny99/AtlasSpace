# Publish report

| Item | Value |
|---|---|
| Repository | https://github.com/sandysunny99/AtlasSpace (public) |
| Remote state before push | Empty (`git ls-remote` returned no refs) |
| Branch | `main` |
| Baseline commit | `621a3b2fff98c31fc0f44cdfbf570772b75f1a6c` — "chore: establish AtlasSpace application baseline" |
| Push | Normal push, no force; remote HEAD verified equal to the local commit |
| Tag | `v0.1.0-baseline` (prototype, not a release) |
| CI | None configured yet (roadmap M1) |

## Pre-push review
- Every staged file was listed and reviewed; 28 files, about 1 MB.
- Pattern scan for usernames, personal names, employer, email addresses, Windows user paths, private keys, GitHub/OpenAI/AWS tokens, `password=` and `api_key`: only the placeholder path `C:\Users\me\...` in docs.
- Excluded: real scan output and logs, the app's real `data.json`, a one-off script with personal file names.
- Screenshots use synthetic demo data.
- No licence file: the owner has not chosen one.

## Fresh-clone check
A clean clone of `main` was tested: 6/6 unit tests pass from the clone (Python 3.12.10, Windows 11).
