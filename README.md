# Roblox AI Content Factory

A local Python MVP that uses Google's Gemini API to create short-form Roblox video scripts and tailored captions for YouTube Shorts, TikTok, and Facebook Reels.

**This tool generates drafts only. It does not upload, schedule, or publish videos.**

## Requirements

- Python 3.10+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Setup

```bash
git clone <your-repository-url>
cd roblox-ai-content-factory
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set `GEMINI_API_KEY` locally. Never commit `.env`, paste the key into source code, or share it in logs or chat.

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

The app loads `.env` with `python-dotenv`. Existing process environment variables take precedence.

## Generate a content pack

```bash
python -m roblox_content_factory \
  --topic "I survived 100 days in a Roblox horror game" \
  --audience "Roblox players ages 13+" \
  --tone energetic \
  --duration 45 \
  --output output/content-pack.json
```

The output JSON contains:
- A hook, title, and timed/structured voiceover script with visual directions.
- Platform-specific captions for YouTube Shorts, TikTok, and Facebook Reels.
- Suggested hashtags and a call to action.

Use `--model` to override the configured model. The API key is read only from `GEMINI_API_KEY`.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests mock the Gemini client; they do not require a network connection or API key.

## Security and scope

- `.env` is ignored by Git; `.env.example` contains placeholders only.
- API keys are passed to the Gemini SDK through its client configuration and are never printed.
- Errors are sanitized so request details and credentials are not included in CLI output.
- Generated content is saved locally as JSON.
- There are deliberately no platform publishing, upload, scheduling, or account-authentication integrations.
- Review generated content for accuracy, age appropriateness, Roblox Community Standards, and each platform's current policies before using it.
