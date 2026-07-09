\# TOOLS.md



\# AI-OS Tools Registry



\## Purpose



This document defines the official tools used across all AI-OS projects.



It serves as the central reference for software selection, installation priorities, usage guidelines, and integration standards.



All AI assistants should reference this document before recommending new software or replacing existing tools.



\---



\# Tool Selection Principles



Preferred tools should be:



\* Free whenever possible

\* Open-source when practical

\* Actively maintained

\* Well documented

\* Stable

\* Compatible with Windows 11

\* Suitable for long-term development

\* Easy to integrate with AI workflows



Avoid introducing new tools unless they provide clear advantages over the current stack.



\---



\# Operating System



Primary Platform



\* Windows 11



Guidelines



\* Windows-first development.

\* Cross-platform compatibility is encouraged when practical.



\---



\# Development Tools



\## Visual Studio Code



Purpose



\* Primary code editor



Usage



\* Python development

\* Docker management

\* Markdown editing

\* Git integration



Extensions



\* Python

\* Docker

\* GitHub Copilot (optional)

\* Markdown Preview

\* YAML

\* GitLens



\---



\# Version Control



\## Git



Purpose



\* Source control

\* Branch management

\* Version history



\## GitHub



Purpose



\* Remote repositories

\* Collaboration

\* Documentation

\* Issue tracking



\---



\# Artificial Intelligence



\## Ollama



Purpose



\* Local AI inference



Usage



\* Local language models

\* AI automation

\* Content generation

\* Code assistance



Guidelines



\* Prefer local models over cloud services whenever practical.

\* Keep models documented and versioned.



\---



\# Automation



\## n8n



Purpose



\* Workflow automation



Typical Uses



\* AI pipelines

\* API integrations

\* Notifications

\* Scheduled tasks

\* Data processing



Guidelines



\* Build modular workflows.

\* Reuse existing nodes.

\* Document every workflow.



\---



\# Containerization



\## Docker



Purpose



\* Isolated development environments



Guidelines



\* One service per container when practical.

\* Use Docker Compose for multi-service applications.

\* Store configuration separately from source code.



\---



\# Video Processing



\## FFmpeg



Purpose



\* Video editing

\* Audio processing

\* Subtitle handling

\* Format conversion



Guidelines



\* Prefer FFmpeg for automated media processing.

\* Document reusable commands.

\* Store frequently used scripts inside AI-OS.



\---



\# Video Editing



\## CapCut Desktop



Purpose



\* Final video editing

\* Motion graphics

\* Caption refinement

\* Export optimization



Preferred Content



\* TikTok

\* YouTube Shorts

\* Facebook Reels



\---



\# Graphic Design



\## Canva



Purpose



\* Thumbnails

\* TikTok covers

\* Social media graphics

\* Presentations



Guidelines



\* Maintain consistent branding.

\* Save reusable templates.

\* Organize assets by project.



\---



\# Streaming



\## TikTok LIVE Studio



Purpose



\* Live streaming

\* Gameplay capture



Guidelines



\* Optimize stream settings.

\* Record sessions for highlight extraction.

\* Maintain consistent quality settings.



\---



\# Speech Generation



\## Kokoro TTS



Purpose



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



Development



\* SQLite



Production



\* PostgreSQL



Guidelines



\* Separate application logic from database logic.

\* Backup regularly.

\* Use migrations when appropriate.



\---



\# Documentation



Preferred Format



\* Markdown (.md)



Repository



\* AI-OS



Guidelines



\* Version-controlled

\* Human-readable

\* Easy to maintain

\* Reusable across projects



\---



\# AI Assistants



Primary Assistants



\* Claude

\* ChatGPT



Guidelines



\* Reuse AI-OS documentation.

\* Maintain consistent standards.

\* Minimize repeated explanations.

\* Prefer documented workflows over ad hoc solutions.



\---



\# Tool Evaluation Criteria



Before adopting a new tool, evaluate:



\* Cost

\* Stability

\* Community support

\* Documentation quality

\* Ease of integration

\* Performance

\* Security

\* Long-term maintainability



A new tool should only replace an existing one if it provides measurable improvements without introducing unnecessary complexity.



\---



\# Maintenance



Review the tool stack periodically.



Remove obsolete software.



Update documentation whenever tools are added, removed, or significantly changed.



AI-OS should always reflect the current development environment and recommended software ecosystem.

