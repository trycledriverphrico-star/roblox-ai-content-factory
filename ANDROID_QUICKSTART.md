# Android Quick Start (Termux)

This project is a Python command-line tool, not an APK. You can try its offline demo on Android with Termux.

## 1. Install the prerequisites

Install Termux from its official F-Droid or GitHub distribution. Open Termux and run:

```bash
pkg update
pkg install python git
```

## 2. Download the project

```bash
git clone https://github.com/trycledriverphrico-star/roblox-ai-content-factory.git
cd roblox-ai-content-factory
```

## 3. Install the project

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

## 4. Run the free offline demo

```bash
roblox-content-factory --topic "My Roblox obby challenge" --demo
```

The sample JSON file is saved at `output/content-pack.json`. No Gemini API key or payment is needed for demo mode.

## 5. Generate real drafts (optional)

Real generation requires your own Gemini API key. Keep it private; do not paste it into chats, screenshots, or public repositories. Create a local `.env` file based on `.env.example`, then add the key there:

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Then run:

```bash
roblox-content-factory --topic "My Roblox obby challenge" --duration 45
```

If installation fails on your Android device, copy the error text (remove any secrets first) and use it to troubleshoot. This app only creates text drafts; it does not make videos or publish to social media.
