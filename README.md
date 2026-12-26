# Roblox AI Content Factory

A local Python app that drafts short-form Roblox video scripts and platform-specific captions for YouTube Shorts, TikTok, and Facebook Reels.

**Draft generation only:** this project does not upload, schedule, or publish videos.

## Requirements
- Python 3.10+
- For AI generation: a Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Install the basic app
The basic install supports the offline demo and avoids compiling the large Gemini SDK dependency tree:

```bash
git clone https://github.com/trycledriverphrico-star/roblox-ai-content-factory.git
cd roblox-ai-content-factory
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Run the offline demo
```bash
roblox-content-factory --topic "My Roblox obby challenge" --demo
```

The sample JSON is saved at `output/content-pack.json`. Demo mode needs no API key and makes no network request.

## Enable real AI generation (optional)
Install the optional Gemini SDK:

```bash
python -m pip install -e ".[gemini]"
```

Copy `.env.example` to `.env` and add your key locally. Never commit `.env` or share the key.

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Generate a draft:

```bash
roblox-content-factory --topic "My Roblox obby challenge" --audience "Roblox players" --tone energetic --duration 45 --output output/content-pack.json
```

Duration must be 15–180 seconds. Output includes a title, hook, timed narration and visual beats, plus separate captions, hashtags, and calls to action for each platform.

Alternative: `python -m roblox_content_factory --topic "My Roblox obby challenge"`.

## Tests
```bash
python -m unittest discover -s tests -v
```

Tests mock Gemini and require no network or API key.

## Security and scope
- Credentials are loaded only from local environment configuration and never printed.
- `.env`, virtual environments, bytecode, and generated output are excluded from Git.
- SDK error details are sanitized.
- No publishing, upload, scheduling, or account-authentication integrations are included.
- Review content for accuracy, age appropriateness, Roblox Community Standards, and platform policies before use.
