\# TECH\_STACK.md



\# GamerHighlightAI – Technology Stack



\---



\# 1. Overview



This document defines the technology stack used by GamerHighlightAI and explains the role of each technology within the project.



The project follows a \*\*Local-First AI\*\* philosophy, prioritizing open-source tools, local execution, modularity, and long-term maintainability while minimizing dependence on paid cloud services.



\---



\# 2. Design Principles



The technology stack has been selected based on the following principles:



\* Local AI execution

\* Open-source preference

\* Cross-platform compatibility

\* Modular architecture

\* Scalability

\* Automation-first development

\* Easy maintenance

\* Reusable components across AI-OS



\---



\# 3. Core Technologies



| Technology | Purpose                                 |

| ---------- | --------------------------------------- |

| Python     | Primary programming language            |

| Docker     | Containerization and service management |

| Ollama     | Local Large Language Models             |

| FFmpeg     | Video and audio processing              |

| n8n        | Workflow automation                     |

| Git        | Version control                         |



\---



\# 4. Artificial Intelligence



\## Ollama



Purpose:



\* Local LLM execution

\* Prompt processing

\* Metadata generation

\* AI-assisted analysis

\* Local reasoning



Possible models include:



\* Qwen

\* Llama

\* Mistral

\* Gemma

\* DeepSeek

\* Future compatible models



\---



\## Whisper



Purpose:



\* Speech-to-text transcription

\* Subtitle generation

\* Audio understanding

\* Timeline extraction



Execution:



\* Local



\---



\## Kokoro TTS



Purpose:



\* Local text-to-speech

\* AI narration

\* Voice generation



\---



\# 5. Programming Language



\## Python



Python is the primary language used throughout the project.



Responsibilities include:



\* AI integration

\* Media processing

\* Automation

\* File management

\* Database interaction

\* Workflow orchestration

\* Reporting



\---



\# 6. Video Processing



\## FFmpeg



Responsible for:



\* Video decoding

\* Audio extraction

\* Video clipping

\* Format conversion

\* Video compression

\* Subtitle embedding

\* Thumbnail extraction



\---



\# 7. Workflow Automation



\## n8n



Responsibilities:



\* Pipeline automation

\* Scheduled jobs

\* Multi-step workflows

\* Notifications

\* AI orchestration

\* External integrations



\---



\# 8. Containerization



\## Docker



Used for:



\* Service isolation

\* Reproducible environments

\* Easy deployment

\* Dependency management

\* Local infrastructure



Potential containers include:



\* Ollama

\* n8n

\* Databases

\* Future AI services



\---



\# 9. Video Editing



\## CapCut Desktop



Purpose:



\* Final editing

\* Templates

\* Visual effects

\* Manual adjustments

\* Export verification



CapCut complements the automated pipeline when manual refinement is required.



\---



\# 10. Streaming Integration



\## TikTok LIVE Studio



Purpose:



\* Gameplay streaming

\* Recording

\* Stream management

\* Integration with content workflow



\---



\# 11. Database



Current options:



\* SQLite

\* PostgreSQL (future)



Responsibilities:



\* Metadata storage

\* Workflow history

\* AI results

\* Processing logs

\* Project statistics



\---



\# 12. File Formats



| Format | Usage                  |

| ------ | ---------------------- |

| MP4    | Gameplay videos        |

| WAV    | Extracted audio        |

| SRT    | Subtitles              |

| JSON   | Metadata and AI output |

| PNG    | Thumbnails             |

| JPG    | Images                 |

| TXT    | Logs                   |

| MD     | Documentation          |



\---



\# 13. Version Control



\## Git



Used for:



\* Source control

\* Documentation tracking

\* Version history

\* Collaboration

\* Backup



\---



\# 14. Development Environment



Primary Operating System:



\* Windows



Development Tools:



\* Visual Studio Code

\* PowerShell

\* Git

\* Docker Desktop

\* Python

\* Ollama



\---



\# 15. AI Workflow Summary



```text

Gameplay Recording

&#x20;       ↓

FFmpeg

&#x20;       ↓

Whisper

&#x20;       ↓

Ollama

&#x20;       ↓

Python Processing

&#x20;       ↓

n8n Automation

&#x20;       ↓

CapCut (Optional)

&#x20;       ↓

Final Video

```



\---



\# 16. Future Technologies



The architecture is designed to support future integration with:



\* Vision Language Models (VLMs)

\* Object Detection

\* OCR

\* Face Detection

\* Emotion Recognition

\* Local Image Generation

\* AI Thumbnail Generation

\* Multi-Agent Systems

\* Automatic Publishing APIs



\---



\# 17. Technology Selection Strategy



New technologies should satisfy most of the following criteria before adoption:



\* Open-source or free

\* Supports local execution

\* Actively maintained

\* Well documented

\* Easy integration with Python

\* Docker compatible

\* Scalable

\* Production-ready

\* Compatible with AI-OS architecture



\---



\# 18. Relationship with AI-OS



The technologies selected for GamerHighlightAI are aligned with the AI-OS ecosystem to maximize code reuse and reduce duplicated infrastructure.



Whenever possible, shared services, Docker containers, AI models, workflows, and development standards should be reused across:



\* Shared

\* GamerHighlightAI

\* BinanceTradingAI

\* MobileLegendsContentStudio



This unified technology stack simplifies maintenance, accelerates development, and provides a consistent foundation for future AI-powered projects.



