# AI-OS

> AI-powered ecosystem for gaming content automation, crypto trading, and Mobile Legends content creation.

## Projects

| Project | Description | Status |
|---------|-------------|--------|
| [GamerHighlightAI](./GamerHighlightAI/) | Auto-extract gaming highlights from stream recordings | 🟡 Active |
| [MobileLegendsContentStudio](./MobileLegendsContentStudio/) | AI content factory for MLBB TikTok | 🟡 Active |
| [BinanceTradingAI](./BinanceTradingAI/) | Automated crypto trading with AI signals | 🔴 Planned |
| [Shared](./Shared/) | Shared utilities, configs, and documentation | ✅ Complete |

## Tech Stack

- **Language:** Python 3.12
- **AI Models:** Ollama (Qwen2.5, Llama3.1)
- **Media:** FFmpeg, OpenCV, Whisper
- **Automation:** n8n
- **TTS:** Kokoro TTS
- **Infrastructure:** Docker, Windows

## Quick Start

```bash
# Clone
git clone https://github.com/hx828021-code/AI-OS.git
cd AI-OS

# GamerHighlightAI
cd GamerHighlightAI
python -m venv venv312
venv312\Scripts\activate
pip install -r requirements.txt
python main.py videos/your_video.mp4

# MobileLegendsContentStudio — Phase 0
cd MobileLegendsContentStudio/content_research
pip install -r requirements.txt
python news_engine.py
```

## Requirements

- Python 3.10+
- FFmpeg (system-level): https://ffmpeg.org/download.html
- Ollama: https://ollama.com — then run `ollama pull qwen2.5:7b`
- 8GB+ RAM recommended

## Structure

```
AI-OS/
├── Shared/                          # Shared docs and standards
│   ├── GLOBAL_RULES.md
│   ├── CODING_STANDARDS.md
│   ├── SOFTWARE_STACK.md
│   └── ...
├── GamerHighlightAI/                # Highlight extraction pipeline
│   ├── core/                        # Audio analysis + scoring
│   ├── vision/                      # OpenCV template matching
│   ├── database/                    # Scoring rules (JSON)
│   ├── models/                      # Whisper loader
│   ├── main.py                      # Entry point
│   └── requirements.txt
├── MobileLegendsContentStudio/      # MLBB content factory
│   └── content_research/            # Phase 0: News + Hooks + Captions
│       ├── prompts/                 # Ollama prompt templates
│       ├── ollama_client.py
│       ├── hook_generator.py
│       ├── caption_system.py
│       ├── news_engine.py
│       ├── config.yaml
│       └── requirements.txt
├── BinanceTradingAI/                # Planned
├── .gitignore
├── README.md
└── CHANGELOG.md
```

## License

Private project — All rights reserved.
