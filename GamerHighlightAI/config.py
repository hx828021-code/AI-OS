"""
config.py — الإعدادات المركزية لـ GamerHighlightAI
"""

import os

BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR    = os.path.join(BASE_DIR, "database")
VIDEOS_DIR      = os.path.join(BASE_DIR, "videos")
AUDIO_DIR       = os.path.join(BASE_DIR, "audio")
TRANSCRIPTS_DIR = os.path.join(BASE_DIR, "transcripts")
HIGHLIGHTS_DIR  = os.path.join(BASE_DIR, "highlights")
OUTPUT_DIR      = os.path.join(BASE_DIR, "output")
LOGS_DIR        = os.path.join(BASE_DIR, "logs")

SCORING_RULES_FILE = os.path.join(DATABASE_DIR, "scoring_rules.json")
AUDIO_RULES_FILE   = os.path.join(DATABASE_DIR, "audio_rules.json")
CATEGORIES_FILE    = os.path.join(DATABASE_DIR, "categories.json")
EVENTS_FILE        = os.path.join(DATABASE_DIR, "events.json")

AUDIO_SAMPLE_RATE  = 22050
AUDIO_FRAME_LENGTH = 2048
AUDIO_HOP_LENGTH   = 512

# طاقة(40) + تذبذب(35) + نبرة(15) + ZCR(10) = 100 نقطة
# عتبة 65 = طاقة عالية + تذبذب متوسط على الأقل
HIGHLIGHT_SCORE_THRESHOLD = 65

CLIP_PADDING_SECONDS = 3
WHISPER_MODEL        = "base"
OUTPUT_VIDEO_FORMAT  = "mp4"
OUTPUT_REPORT_FORMAT = "json"
