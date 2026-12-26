# Android Quick Start (Termux)

This project is a Python command-line app, not an APK. The offline demo runs on Android without installing the Gemini SDK.

## 1. Install prerequisites

In Termux:

```bash
pkg update
pkg install python git
```

## 2. Download the project

```bash
git clone https://github.com/trycledriverphrico-star/roblox-ai-content-factory.git
cd roblox-ai-content-factory
```

## 3. Install the lightweight app

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

This installs only the small base dependency. Gemini AI uses Python's built-in HTTPS client, so Termux does not need to compile the Gemini SDK or pydantic-core.

## 4. Run the offline demo

```bash
roblox-content-factory --topic "My Roblox obby challenge" --demo
```

The sample JSON is saved at `output/content-pack.json`. No API key, payment, or network access is needed for demo mode.

## 5. Optional: enable AI generation

Real Gemini generation needs your own Gemini API key. No additional package installation is needed. Never paste your API key into chats, screenshots, or public repositories. Store it only in a local `.env` file:

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.8-flash
```

Then run:

```bash
roblox-content-factory --topic "My Roblox obby challenge" --duration 45
```

## 6. Render an actual MP4

Install FFmpeg in Termux:

```bash
pkg install ffmpeg
```

Then run:

```bash
python -m roblox_content_factory --topic "My Roblox obby challenge" --demo --video
```

The silent vertical MP4 is saved to `output/roblox-short.mp4`. It contains designed text cards, not captured Roblox gameplay or narration audio, and it does not publish to social media.
