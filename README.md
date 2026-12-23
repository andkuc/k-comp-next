# K-Comp Next — Development & Staging Repository

> **⚠️ Unstable Development Workspace — Do Not Use in Courses or Production**  
> This repository is a temporary staging and testing ground for the next generation (`v2.x`) of the **K-Comp** libraries, slim AVR board definition, and documentation pipeline. Everything here may change or break without notice.  
> **Looking for the stable K-Comp release?** Go to **[andkuc/k-comp](https://github.com/andkuc/k-comp)**.

---

## Purpose

This repository keeps active `v2.x` refactoring strictly isolated from the stable repository currently used by learners ([andkuc/k-comp](https://github.com/andkuc/k-comp)).

Core goals developed and validated here:
- **Slim Board Definition (`kcomp:avr`):** Reproducible Board Manager package (`kcomp-avr-<version>.zip` + `package_kcomp_index.json`) referencing the official AVR core without bundling duplicate copies.
- **Unified v2 C/C++ Libraries (`STYLEGUIDE.md`):** Strictly lowercase `kcomp_<module>.h` filenames (Linux/Docker case-safety), consistent Flat-C APIs, zero-heap discipline (no `String`, `malloc`, or heap `new`), MIT SPDX headers, and preparation for multi-MCU targets (ATmega328P & ESP32-S3).
- **Machine-Readable Manifest (`kcomp-manifest.json`):** Auto-generated metadata contract (modules, public function prototypes, targets, buses, timers, SRAM estimates, and examples) consumed by **[andkuc/k-comp-configurator](https://github.com/andkuc/k-comp-configurator)** and documentation pipelines.
- **Documentation Pipeline:** Work-in-progress structured Markdown module manuals and assembly guides.

---

## Repository Layout

```text
k-comp-next/
├── .github/workflows/ci.yml          # Automated CI: styleguide checks, manifest export & reproducible ZIP build
├── avr/                              # Slim K-Comp AVR board definition & bundled v2 kcomp_* libraries
│   ├── boards.txt / platform.txt     # Board profile & MCP2221 auto-reset upload recipes
│   ├── programmers.txt               # Minimal programmer set (USBasp, Arduino as ISP)
│   ├── tools/reset/                  # Cross-platform MCP2221 GP3 auto-reset helper utilities
│   └── libraries/kcomp_*/            # Uniform v2 libraries (src/, examples/, library.properties)
├── docs/                             # Work-in-progress Markdown manuals & guides
├── tools/                            # Zero-dependency Python 3.10+ verification, manifest & packaging tools
│   ├── check_repo.py                 # Validates all kcomp_* libraries against STYLEGUIDE.md
│   ├── generate_manifest.py          # Extracts header tags & C/C++ signatures into kcomp-manifest.json
│   └── build_board_package.py        # Builds reproducible kcomp-avr-*.zip & updates package_kcomp_index.json
├── dist/                             # Local build output (git-ignored; uploaded as GitHub Release assets)
├── STYLEGUIDE.md                     # Binding API, naming, memory & documentation rules for v2 libraries
├── package_kcomp_index.json          # Temporary Board Manager index pointing to pre-release ZIP assets
├── kcomp-manifest.json               # Generated module & API manifest for K-Comp Configurator
└── LICENSE                           # MIT License (libraries & tooling)
```

---

## How to Use (Testing & Evaluation)

### 1. Arduino IDE (Board Manager)
1. Open **Arduino IDE → Settings / Preferences**.
2. Add the raw URL of this repository's temporary index to **Additional Boards Manager URLs**:
   ```text
   https://raw.githubusercontent.com/andkuc/k-comp-next/main/package_kcomp_index.json
   ```
3. Open **Tools → Board → Boards Manager**, search for **K-Comp AVR Boards**, and install the test version.
4. Select **Tools → Board → K-Comp AVR Boards → K-Comp V2**.
5. Browse ready-to-compile examples under **File → Examples** (grouped by K-Comp domains `00`–`08`).

> **Note:** Remove this staging URL from the Arduino IDE once you switch back to the stable `andkuc/k-comp` release to avoid mixing v1 and v2 packages.

### 2. K-Comp Configurator & Local Docker Compile Server
During development, the local Docker compile server in **[andkuc/k-comp-configurator](https://github.com/andkuc/k-comp-configurator)** can temporarily point to this repository's `package_kcomp_index.json` (installing `kcomp:avr`) and `kcomp-manifest.json` for end-to-end **Verify** and **Build & Flash** testing without touching `andkuc/k-comp`.

---

## What the Tools Do (`tools/`)

All scripts under `tools/` use **Python 3.10+ standard library only** (`pip install` is not required). On Windows, replace `python3` with `python` or `py -3` if needed.

| Tool | Purpose | Key Checks / Outputs |
| :--- | :--- | :--- |
| **`tools/check_repo.py`** | Compliance linter enforcing `STYLEGUIDE.md` across every `kcomp_*` library (supports both flat `avr/libraries/` and domain-grouped `libraries/01_onboard/` layouts). | • Strict lowercase `snake_case` folder and `.h`/`.cpp`/`.c` filenames<br>• Valid `library.properties` (required fields, no placeholders, `depends=` cross-checked against library display names)<br>• MIT SPDX header & include guards without leading `_`<br>• Structured docblock tags (`@module`, `@title`, `@targets`, `@bus`, `@timers`, `@sram_bytes`)<br>• Unix `LF` line endings (blocks `CRLF`)<br>• Zero-heap discipline in `src/` (blocks `String`, `malloc`/`calloc`/`realloc`, and heap `new`)<br>• Example folder name matches `.ino` filename |
| **`tools/generate_manifest.py`** | Extracts structured metadata and public API signatures from all `kcomp_*` headers, `library.properties`, and `examples/`. | • Writes deterministic `kcomp-manifest.json` (`schema_version: "2.0.0"`)<br>• Captures domain codes, display names, targets, buses, timers, SRAM estimates, dependencies, public C/C++ function prototypes, and example paths |
| **`tools/build_board_package.py`** | Packages `avr/` (and an optional `--libraries-dir`, automatically flattened into `avr/libraries/kcomp_*`) into a deterministic Board Manager ZIP archive and updates the index JSON. | • Uses a fixed ZIP timestamp (`2026-01-01 00:00:00`) and sorted file walking so repeated builds yield an **identical SHA-256 hash**<br>• Automatically updates `version`, `archiveFileName`, `url`, `size`, and `checksum` (`SHA-256:...`) in `package_kcomp_index.json` |
| **`.github/workflows/ci.yml`** | Automated GitHub Actions check on every push and pull request to `main`. | • Runs `check_repo.py` → `generate_manifest.py` → `build_board_package.py`<br>• Uploads `dist/kcomp-avr-2.0.0.zip`, `kcomp-manifest.json`, and `package_kcomp_index.json` as downloadable workflow artifacts |

---

## Bus Guideline

**Prefer I²C for new modules.** It needs only two shared pins and fits the K-Comp headers. SPI is allowed where a part has no I²C version (e.g. fast color displays), but it takes several GPIO pins, and its data line D11 is also used by the onboard ultrasonic sensor. **If in doubt, ask the maintainer before adding a non-I²C module.** This is a guideline for people and AI assistants; no tool blocks the term.

---

## Local Verification & Building

### Prerequisites
- **Python 3.10+** (standard library only — zero external packages)
- **Git**
- Optional: **Arduino IDE 2.x** or **`arduino-cli`** for hardware compile & upload tests

### Recommended `.gitignore`
Keep generated release archives out of Git history (upload them as GitHub Release assets instead):

```gitignore
dist/
__pycache__/
*.pyc
.DS_Store
Thumbs.db
```

### Standard Workflow After Editing Any Library or Board File

Run all three steps from the repository root:

```bash
# 1. Validate all kcomp_* libraries against STYLEGUIDE.md
python3 tools/check_repo.py avr/libraries

# 2. Regenerate kcomp-manifest.json from the current headers
python3 tools/generate_manifest.py avr/libraries -o kcomp-manifest.json

# 3. Build a reproducible AVR board ZIP and update size + SHA-256 in package_kcomp_index.json
python3 tools/build_board_package.py \
  --avr-dir avr \
  --version 2.0.0 \
  --base-url https://github.com/andkuc/k-comp-next/releases/download \
  --output dist/kcomp-avr-2.0.0.zip \
  --index package_kcomp_index.json
```

**Optional CLI Flags for `build_board_package.py`:**
- `--libraries-dir libraries` — if you organize libraries in domain subfolders outside `avr/`, this flattens them automatically into `avr/libraries/kcomp_*` inside the ZIP.
- `--version 2.0.0-rc1` — sets the package version and archive download path (`.../releases/download/v2.0.0-rc1/kcomp-avr-2.0.0-rc1.zip`).
- `--base-url <url>` — points `package_kcomp_index.json` to either `k-comp-next` (staging) or `k-comp` (final promotion).

### Verifying Build Reproducibility
Because `build_board_package.py` normalizes timestamps and file order, running it twice on the same source tree must produce the exact same SHA-256 checksum printed in the console output.

### Publishing a Staging Pre-Release on GitHub
1. Run the 3 local commands above and verify `check_repo.py` exits with `0 issues found`.
2. Commit and push your source changes, updated `kcomp-manifest.json`, and updated `package_kcomp_index.json` to `main` (GitHub Actions CI will verify the build automatically).
3. On GitHub, open **Releases → Draft a new release**:
   - Create a matching tag (e.g., `v2.0.0` or `v2.0.0-rc1`, matching the `--version` used in step 3).
   - Attach **`dist/kcomp-avr-<version>.zip`** as a release asset.
   - Mark the release as **Set as a pre-release**.
4. Test the updated `package_kcomp_index.json` in the Arduino IDE or the K-Comp Configurator local Docker compile server.

---

## Promotion to Production & Archiving

Once `v2.0.0` is verified end-to-end (Arduino IDE and K-Comp Configurator):
1. Rebuild with `--base-url https://github.com/andkuc/k-comp/releases/download`.
2. Promote the finalized libraries, board definition, documentation, and manifest to **[andkuc/k-comp](https://github.com/andkuc/k-comp)** as release `v2.0.0`.
3. Archive this staging repository as read-only on GitHub.

---

## Author & License

- **Author:** Copyright (c) 2025–2026 **Andreas Kucher**
- **License (Libraries & Tooling):** MIT License — see [LICENSE](LICENSE).
- **Stable Hardware & Libraries Repo:** [andkuc/k-comp](https://github.com/andkuc/k-comp)
- **Web Configurator Repo:** [andkuc/k-comp-configurator](https://github.com/andkuc/k-comp-configurator)
- *Trademark Notice:* Arduino is a registered trademark of Arduino S.r.l. This project is independent and is not affiliated with or endorsed by Arduino S.r.l.

Built by Andreas Kucher with AI-assisted coding and documentation support (Google Gemini).