# Browser Coding Environment (GitHub Codespaces)

This repository includes a reproducible development container for the complete project folder. It provides a VS Code-style editor, terminal, Python 3.12, FFmpeg, Edge neural TTS, and the project's Python dependencies.

## Start it from Android or desktop

1. Sign in to GitHub in your browser.
2. Open the repository: https://github.com/trycledriverphrico-star/roblox-ai-content-factory
3. Select **Code** → **Codespaces** → **Create codespace on feature/codespaces-dev-environment**.
4. Wait for the container build to finish. The repository opens in a browser-based VS Code editor.
5. Open **Terminal → New Terminal** and run the verification commands below.

Codespaces availability, included usage, and billing depend on the GitHub account and current plan. GitHub may ask you to choose a machine size or enable Codespaces. Do not select a paid machine unless you understand and approve its cost. Stop the Codespace when finished to avoid consuming running hours.

## First verification

Run these commands in the Codespaces terminal:

```bash
python --version
ffmpeg -version
edge-tts --version
python -m pip show roblox-content-factory
python -m unittest discover -s tests -v
python -m py_compile factory/*.py roblox_content_factory/*.py scripts/*.py
```

The test and compile commands are read-only with respect to source files. Tests may create temporary files according to their test fixtures.

## Run the workstation

```bash
python -m factory status
python -m factory validate
python -m factory plan
```

Use the command documented in the repository README for the next task. Do not run release, publishing, upload, or scheduling actions without the owner's explicit approval.

## Edit / test / review loop

1. Create a feature branch; do not work directly on `main`.
2. Edit files in the browser editor.
3. Run the relevant unit tests and compile checks in the terminal.
4. Inspect the Git diff in the Source Control panel.
5. Commit and push the feature branch.
6. Open a Pull Request to `main`.
7. The project owner reviews the diff and test results before approving or merging.

## Important boundaries

- Codespaces is a real remote Linux development container attached to this repository; it is not direct access to the Android Termux filesystem.
- Changes made in Codespaces are not automatically copied to Termux. Pull approved commits in Termux when you want the phone copy updated.
- Never paste API keys, passwords, recovery codes, or private credentials into source files, terminal logs, chat, or commits.
- No production episode is approved merely because unit tests pass. Rendered output still needs playback and human review.
