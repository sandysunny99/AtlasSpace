# Licence review

## AtlasSpace's own code
All code in this repository was written for this project by its owner with AI assistance in December 2026. No third-party source was copied into it. The only external component is three.js (MIT), loaded at runtime.

**Recommendation: Apache-2.0.** It allows commercial use, includes an explicit patent grant and is compatible with every candidate dependency marked "Adopt" below. MIT would also work; it is shorter but has no patent grant. **Not applied: needs the owner's decision.**

## Checks on the brief's specific concerns (verified 2026-12-11)

| Project | What was checked | Finding |
|---|---|---|
| Spacedrive | `git log -- LICENSE` via GitHub API, and the LICENSE file at each change | AGPL-3.0 from 2022-07-02 (`54b531f6e3`); **Functional Source License 1.1 (source-available, not open source) from 2026-03-24** (`53b030c492`); Apache-2.0 from 2026-08-21 (`bcc124765c`). Only code at or after `bcc124765c` is Apache-2.0. The brief's "AGPL before March 24" misses the FSL period |
| Czkawka | `license` field in each crate's `Cargo.toml` at `master`, root licence files | `czkawka_core`, `czkawka_cli`, `czkawka_gui`: MIT. `krokiet` and `cedinia`: GPL-3.0-only. Icons: CC-BY-4.0 (`LICENSE_CC_BY_4_ICONS`). Everything else MIT |
| TagSpaces | GitHub licence detection | AGPL-3.0 (commercial edition separate). Reference only |
| ECC | LICENSE file | MIT, © 2026 Affaan Mustafa. Not installed; it is a dev tool, not a dependency |
| ripgrep, walkdir (and `ignore`, which lives in the ripgrep repo) | COPYING | Dual Unlicense OR MIT |
| notify | `notify/Cargo.toml` at `main` | CC0-1.0 (other crates in that workspace not checked) |
| Filelight | `LICENSES/` folder | GPL-2.0-only, GPL-3.0-only, KDE-accepted GPL, GFDL-1.2+. Reference only |
| hashdeep | COPYING | Public domain (US Government work) except the Tiger hash code, which has its own terms (not read). Reference only |
| three.js | LICENSE at tag `r170` | MIT |

## Policy for future dependencies
- Adopt freely: MIT, Apache-2.0, BSD-2/3-Clause, ISC, Unlicense, CC0, Zlib.
- Case by case: MPL-2.0, LGPL (dynamic linking only).
- Reference only, no copying: GPL, AGPL, FSL/BSL and other source-available licences, and repositories with no licence.
- Model weights are reviewed separately from inference runtimes (Ollama, llama.cpp and ONNX Runtime are MIT; each model has its own terms).
- Native binaries (FFmpeg, PDFium, codecs) are reviewed per build configuration before bundling.

Every adopted component gets a row in `DEPENDENCY_LICENSES.md`, its notice in `THIRD_PARTY_NOTICES.md` and an SBOM entry.
