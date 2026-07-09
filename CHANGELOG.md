# Changelog

All notable changes to AI-OS will be documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/) and [Conventional Commits](https://www.conventionalcommits.org/).

---

## [0.1.0] — 2026-07-02

### Added — GamerHighlightAI

- `feat`: Complete audio analysis pipeline (FFmpeg + librosa + 4-signal scoring: RMS energy, Pitch F0, RMS Variance, ZCR)
- `feat`: OpenCV Vision Engine with template matching — HAS SLAIN detection at 1.000 confidence on real footage
- `feat`: `vision_scorer.py` — integration of visual events into scoring pipeline with bot-filter logic
- `feat`: Multi-track audio support for OBS recordings (mic vs game audio separation via `-map 0:a:0`)
- `feat`: `vision/run_vision.py` — standalone vision pipeline with test run report
- `feat`: `vision/prepare_templates.py` — tool for promoting reference images to active templates
- `fix`: UnicodeEncodeError in Windows cp1256 terminal logging (replaced `→` with plain text)
- `fix`: Template matching resolution mismatch (2560×1178 screenshots vs 1280×720 video frames)
- `fix`: Bot filter — high-energy audio without emotion tags filtered via variance threshold
- `docs`: ARCHITECTURE.md, TECH_STACK.md, PROJECT.md, DIRECTORY_STRUCTURE.md

### Added — MobileLegendsContentStudio (Phase 0)

- `feat`: `ollama_client.py` — centralized Ollama API client with JSON generation and model fallback
- `feat`: `hook_generator.py` — viral TikTok hook generation (10 hooks per topic, 10 styles)
- `feat`: `caption_system.py` — full caption system (title / description / hashtags / pinned comment)
- `feat`: `news_engine.py` — MLBB news engine with Reddit JSON API + MLBB Blog scraping + cache manager
- `feat`: 4 Ollama prompt templates (hook_generator, caption_system, news_script, content_classifier)
- `feat`: `config.yaml` — centralized configuration for all Phase 0 modules
- `feat`: `requirements.txt` for Phase 0 dependencies

### Added — Shared

- `docs`: Complete Shared markdown documentation (10 files)
  - GLOBAL_RULES.md, CODING_STANDARDS.md, SOFTWARE_STACK.md
  - BEST_PRACTICES.md, DEBUGGING_CHECKLIST.md, TOOLS.md
  - MY_WORKFLOW.md, PROMPT_LIBRARY.md, AI_FREE_OPTIMIZER.md, CHANGELOG.md

### Added — Repository

- `chore`: Professional `.gitignore` for AI/ML/Gaming ecosystem
- `docs`: Root README.md with project overview and quick start
- `docs`: CHANGELOG.md (this file)

---

## [Unreleased]

### Planned — GamerHighlightAI

- `feat`: OBS multi-track audio integration (mic-only analysis)
- `feat`: Additional vision templates (Triple Kill, Maniac, Savage, Solo Kill)
- `feat`: Full pipeline integration (vision + audio → scorer → highlights)
- `feat`: `core/pipeline.py` update to call `vision/run_vision.py` automatically

### Planned — MobileLegendsContentStudio

- `feat`: Phase 0 completion — `content_classifier.py` standalone module
- `feat`: Phase 1 — Story Engine (highlight → 30s TikTok story)
- `feat`: Phase 2 — Smart Publishing Engine
- `feat`: Phase 3 — Analytics Learning Engine

### Planned — BinanceTradingAI

- `feat`: Initial project structure
- `feat`: Binance API integration
- `feat`: Basic trading signal pipeline
