# Roblox AI Content Factory

A local Python app that drafts short-form Roblox video scripts and platform-specific captions for YouTube Shorts, TikTok, and Facebook Reels.

**Draft generation only:** this project does not upload, schedule, or publish videos.

## Requirements
- Python 3.10+
- For AI generation: a Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## Install the basic app
The app uses Python's standard-library HTTPS client for Gemini, so there is no large SDK or native extension to compile:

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

## Render an actual MP4 video
Install FFmpeg first (Termux: `pkg install ffmpeg`; Debian/Ubuntu: `sudo apt install ffmpeg`). Then run:

```bash
python -m roblox_content_factory --topic "My Roblox obby challenge" --demo --video
```

This creates a silent 720x1280 MP4 at `output/roblox-short.mp4` with title, hook, narration and visual-direction cards. It is a real playable text-card video, not captured Roblox gameplay; add gameplay footage and licensed audio separately before publishing.

## Enable real AI generation (optional)
Copy `.env.example` to `.env` and add your key locally. No extra package installation is needed. Never commit `.env` or share the key.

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
