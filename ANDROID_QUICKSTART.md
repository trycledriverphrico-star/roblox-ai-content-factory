# Android Quick Start (Termux)

This project is a Python command-line app, not an APK. The offline demo runs on Android without an AI account or API key.

## 1. Install prerequisites

```bash
pkg update
pkg install python git ffmpeg
```

## 2. Download the project

```bash
git clone https://github.com/trycledriverphrico-star/roblox-ai-content-factory.git
cd roblox-ai-content-factory
```

## 3. Install the app

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## 4. Create the sample video

```bash
python -m roblox_content_factory --topic "Roblox obby challenge" --demo --video
```

Files created:
- `output/content-pack.json`
- `output/roblox-short.mp4`

This offline command needs no API key and makes no network request. Without media files, the MP4 is a silent text-card video.

## 5. Add offline computer-generated narration

Install eSpeak NG once, then run:

```bash
pkg install espeak-ng
python -m roblox_content_factory --topic "Roblox obby challenge" --demo --video --voice
```

This adds synthetic English narration without an API key or internet connection. The voice sounds computer-generated.

## 6. One-command final render

After pulling the latest project, run:

```bash
python -m roblox_content_factory --topic "Roblox obby challenge" --final
```

This writes `output/final-roblox-short.mp4`, the content pack, and `output/platform-captions.txt`. It automatically uses `media/gameplay.mp4` and `media/audio.mp3` if you put your own permitted media there. Without gameplay, it makes a text-card MP4 and clearly reports that gameplay is missing. It does not publish to social platforms.

## 7. Use your own gameplay and narration/audio

Copy media you created or have permission to use into the project folder. Example:

```bash
python -m roblox_content_factory --topic "Roblox obby challenge" --demo --video --footage "media/gameplay.mp4" --audio "media/narration.mp3"
```

- `--footage` adds your gameplay clip as the vertical video background.
- `--audio` adds your narration or music track.
- Both options are optional; you can supply either one or both.
- To choose another output filename, add `--video-output "output/final.mp4"`.

The program creates the MP4 locally. It does not record gameplay or upload/publish to YouTube, TikTok, or Facebook.
