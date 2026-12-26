# AI coding instructions

- Keep this project a local draft-generation tool; do not add auto-posting, uploading, scheduling, login, or credential collection.
- Never hard-code, log, commit, or expose API keys. Read Gemini credentials from GEMINI_API_KEY only.
- Keep SDK errors sanitized at the CLI boundary.
- Validate model output before writing JSON; fail closed on malformed responses.
- Keep content appropriate for a broad Roblox audience; avoid profanity, harassment, dangerous challenges, and requests for personal information.
- Add or update mocked unit tests for every behavior change. Tests must not require a live API key or network.
- Preserve Python 3.10+ compatibility and minimal runtime dependencies.
