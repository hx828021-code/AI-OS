"""
scorer.py — محرك التسجيل (بدون Whisper)
النتيجة الكلية = audio_score فقط (0-100)
فلتر البوت: يجب أن يكون التذبذب (variance) عالياً
لأن صوت البوت ثابت بينما صوت الإنسان متذبذب.
"""

import json
import logging

from config import EVENTS_FILE, HIGHLIGHT_SCORE_THRESHOLD

logger = logging.getLogger(__name__)

# البوت له طاقة عالية لكن variance منخفض جداً
BOT_VARIANCE_THRESHOLD = 0.00005


def _load_events() -> dict:
    with open(EVENTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_scores(
    audio_results:      list[dict],
    transcript_results: list[dict]   # محتفظ به للتوافق لكن غير مستخدم
) -> list[dict]:
    """
    يحسب النتيجة النهائية لكل ثانية.
    يعتمد على الصوت فقط — Whisper معطّل للهجة الليبية.
    فلتر البوت: variance < BOT_VARIANCE_THRESHOLD → تجاهل حتى لو الصوت عالٍ.
    """
    scored = []

    for audio in audio_results:
        total       = audio["audio_score"]
        rms_var     = audio.get("rms_variance", 0)
        pitch_hz    = audio.get("pitch_hz", 0)
        energy      = audio.get("energy", 0)

        # فلتر البوت:
        # صوت عالٍ (energy فوق P70) لكن variance منخفض جداً = بوت/لعبة
        is_bot = (energy > 0.6 and rms_var < BOT_VARIANCE_THRESHOLD)

        if is_bot:
            is_highlight = False
        else:
            is_highlight = total >= HIGHLIGHT_SCORE_THRESHOLD

        scored.append({
            "timestamp":        audio["timestamp"],
            "audio_score":      audio["audio_score"],
            "transcript_score": 0,
            "total_score":      total,
            "is_highlight":     is_highlight,
            "emotion_tags":     [],
            "pitch_hz":         pitch_hz,
            "rms_variance":     rms_var,
            "energy_score":     audio.get("energy_score", 0),
            "pitch_score":      audio.get("pitch_score", 0),
            "variance_score":   audio.get("variance_score", 0),
            "zcr_score":        audio.get("zcr_score", 0),
            "rms_db":           audio["rms_db"],
            "energy":           audio["energy"]
        })

    highlights_count = sum(1 for s in scored if s["is_highlight"])
    bot_filtered     = sum(1 for s in scored
                          if not s["is_highlight"]
                          and s["total_score"] >= HIGHLIGHT_SCORE_THRESHOLD)

    logger.info(
        f"تم التسجيل: {len(scored)} ثانية — "
        f"highlights: {highlights_count} — "
        f"مُفلتر (بوت/لعبة): {bot_filtered}"
    )
    return scored


def extract_highlight_segments(scored: list[dict]) -> list[dict]:
    """يحوّل قائمة الثواني إلى مقاطع highlight متصلة."""
    highlights_only = [s for s in scored if s["is_highlight"]]

    if not highlights_only:
        logger.warning("لم يتم العثور على أي highlight في الفيديو")
        return []

    segments = []
    current  = None

    for entry in highlights_only:
        ts = entry["timestamp"]

        if current is None:
            current = {"start": ts, "end": ts + 1, "peak_score": entry["total_score"]}

        elif ts <= current["end"] + 2:
            current["end"]        = ts + 1
            current["peak_score"] = max(current["peak_score"], entry["total_score"])

        else:
            current["duration"]     = round(current["end"] - current["start"], 2)
            current["emotion_tags"] = []
            segments.append(current)
            current = {"start": ts, "end": ts + 1, "peak_score": entry["total_score"]}

    if current:
        current["duration"]     = round(current["end"] - current["start"], 2)
        current["emotion_tags"] = []
        segments.append(current)

    logger.info(f"تم استخراج {len(segments)} مقطع highlight")
    return segments
