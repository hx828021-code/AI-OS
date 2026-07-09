\# SOFTWARE\_STACK.md



\# AI-OS Software Stack



\## Purpose



This document defines the official software stack used across all AI-OS projects.



All development should prioritize these tools unless there is a strong technical reason to use an alternative.



\---



\# Operating System



Primary Platform



\* Windows 11



Compatibility



\* Windows-first

\* Cross-platform when practical



\---



\# Programming Languages



Primary



\* Python



Secondary



\* PowerShell

\* Bash (only when required)

\* JavaScript (automation and integrations)



\---



\# Development Environment



Preferred IDE



\* Visual Studio Code



Version Control



\* Git

\* GitHub



Package Management



\* pip

\* Docker Images



\---



\# Artificial Intelligence



Primary Local AI



\* Ollama



AI Strategy



\* Local-first

\* Open-source whenever possible

\* Minimize cloud dependency

\* Prefer reusable models



\---



\# Automation



Primary Platform



\* n8n



Automation Goals



\* Reduce manual work

\* Connect services

\* Build reusable workflows

\* Modular automation



\---



\# Containers



Container Engine



\* Docker



Container Management



\* Docker Compose



Guidelines



\* Every major service should run inside Docker whenever practical.

\* Separate services into dedicated containers.

\* Keep configurations version-controlled.



\---



\# Video Processing



Primary Tool



\* FFmpeg



Usage



\* Video conversion

\* Audio extraction

\* Video trimming

\* Subtitle processing

\* Video optimization

\* AI workflow integration



\---



\# Video Editing



Primary Editor



\* CapCut Desktop



Usage



\* Short-form editing

\* Motion graphics

\* Effects

\* Captions

\* Final export



\---



\# Graphic Design



Primary Tool



\* Canva



Usage



\* TikTok covers

\* YouTube thumbnails

\* Social media graphics

\* Presentation assets



\---



\# Streaming



Primary Platform



\* TikTok LIVE Studio



Purpose



\* Live streaming

\* Gameplay capture

\* Community engagement



\---



\# Speech Synthesis



Primary Tool



\* Kokoro TTS



Usage



\* Arabic narration

\* English narration

\* AI voice generation



Preferred Output



Default



\* Arabic voice

\* English subtitles



Alternative



\* English voice

\* Arabic subtitles



\---



\# Databases



Preferred



\* SQLite (development)

\* PostgreSQL (production)



Guidelines



\* Keep databases modular.

\* Separate data from application logic.

\* Backup regularly.



\---



\# APIs



Preferred



\* REST APIs

\* Local APIs

\* Binance API

\* GitHub API



Guidelines



\* Secure API keys.

\* Store secrets outside source code.

\* Document all integrations.



\---



\# Documentation



Preferred Format



\* Markdown (.md)



Storage



\* AI-OS repository

\* GitHub

\* Claude Project Knowledge



Guidelines



\* Version-controlled

\* Easy to update

\* Human-readable



\---



\# Project Philosophy



Every tool should satisfy as many of the following as possible:



\* Free

\* Open-source

\* Local-first

\* Well documented

\* Stable

\* Actively maintained

\* Suitable for long-term projects



\---



\# Review Policy



The software stack should be reviewed periodically.



New tools should only be adopted if they provide clear benefits in performance, maintainability, automation, or productivity without unnecessarily increasing project complexity.



