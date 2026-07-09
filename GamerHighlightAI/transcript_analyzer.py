"""
transcript_analyzer.py — تحليل النصوص
قاموس مبني على ما يكتبه Whisper فعلاً من صوت هذا الستريمر (لهجة ليبية).
يستبعد جمل اللعبة المتكررة ويكشف كلمات الإثارة/الغضب/الضحك.
"""

import json
import logging
import os
import re

from config import SCORING_RULES_FILE

logger = logging.getLogger(__name__)

# ─── جمل اللعبة المتكررة — تُستبعد تماماً ───────────────────────────
GAME_NOISE = {
    "i'm gonna be reaching the end of the earth",
    "i'm gonna be reaching the battlefield",
    "request backup",
    "all troops deployed",
    "prepare for your judgment",
    "ready to beat each other",
    "smash them",
    "understood",
    "i'll hunt you to the end of the earth",
}

# ─── كلمات الإثارة (ما يكتبه Whisper من اللهجة الليبية) ──────────────
EXCITEMENT_WORDS = {
    "wow", "whoa", "woah", "yes", "yess", "yesss",
    "let's go", "lets go",
    "insane", "crazy", "unreal", "incredible", "amazing",
    "clutch", "beast", "clean", "nasty", "goat",
    "omg", "poggers", "pog", "no way",
    "come on", "finally", "yeah", "yep",
}

# ─── كلمات الغضب/الإحباط ─────────────────────────────────────────────
RAGE_WORDS = {
    "what", "no", "no,", "this", "not",
    "what's", "why", "seriously",
    "hacker", "lag", "trash", "stupid", "impossible",
    "rigged", "garbage", "bro", "bruh", "man",
    "come on", "really", "unbelievable",
}

# ─── كلمات الضحك ──────────────────────────────────────────────────────
FUNNY_WORDS = {
    "haha", "hahaha", "lol", "lmao", "funny", "hilarious",
}


def _load_scoring_rules() -> dict:
    with open(SCORING_RULES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s]", " ", text)
    return text


def _is_game_noise(text: str) -> bool:
    normalized = text.lower().strip()
    return any(noise in normalized for noise in GAME_NOISE)


def analyze_transcript(transcript_path: str) -> list[dict]:
    """
    يحلل ملف JSON للنص المكتوب ويُرجع نقاط لكل segment.
    يستبعد جمل اللعبة ويكشف كلمات الإثارة/الغضب/الضحك.
    """
    if not os.path.exists(transcript_path):
        raise FileNotFoundError(f"ملف النص غير موجود: {transcript_path}")

    rules            = _load_scoring_rules()
    excitement_score = rules.get("transcript", {}).get("excitement_words", 25)
    funny_score      = rules.get("transcript", {}).get("funny_words",      15)
    rage_score       = rules.get("transcript", {}).get("rage_words",       20)

    logger.info(f"تحليل النص: {transcript_path}")

    with open(transcript_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    segments    = data.get("segments", [])
    results     = []
    noise_count = 0

    for segment in segments:
        start = float(segment.get("start", 0))
        end   = float(segment.get("end",   0))
        text  = segment.get("text", "")

        if _is_game_noise(text):
            noise_count += 1
            results.append({
                "start": start, "end": end, "text": text.strip(),
                "transcript_score": 0, "emotion_tags": [], "filtered": True
            })
            continue

        normalized = _normalize_text(text)
        words      = set(normalized.split())

        transcript_score = 0
        emotion_tags     = []

        excitement_matches = words & EXCITEMENT_WORDS
        if excitement_matches:
            transcript_score += excitement_score * min(len(excitement_matches), 2)
            emotion_tags.append("excitement")

        funny_matches = words & FUNNY_WORDS
        if funny_matches:
            transcript_score += funny_score * min(len(funny_matches), 2)
            emotion_tags.append("funny")

        rage_matches = words & RAGE_WORDS
        if rage_matches:
            strong_rage = rage_matches - {"what", "no", "this", "not", "that", "bro", "man"}
            if strong_rage or len(rage_matches) >= 2:
                transcript_score += rage_score * min(len(rage_matches), 2)
                emotion_tags.append("rage")

        results.append({
            "start":            start,
            "end":              end,
            "text":             text.strip(),
            "transcript_score": min(transcript_score, 40),
            "emotion_tags":     emotion_tags,
            "filtered":         False
        })

    detected = sum(1 for r in results if r.get("emotion_tags"))
    logger.info(
        f"تم تحليل {len(results)} segment — "
        f"مكتشف: {detected} — "
        f"مُستبعد (بوت/لعبة): {noise_count}"
    )
    return results


def transcript_score_at_second(
    transcript_results: list[dict],
    second: float
) -> tuple[int, list[str]]:
    """يُرجع نقاط النص وعلامات المشاعر لثانية معينة."""
    for segment in transcript_results:
        if segment["start"] <= second < segment["end"]:
            return segment["transcript_score"], segment["emotion_tags"]
    return 0, []
