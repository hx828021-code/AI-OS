"""
vision_scorer.py — وصلة الرؤية بالتسجيل
المسؤولية: تحميل نتائج الكشف البصري (events.json) ودمجها
مع نتائج التسجيل الصوتي في scorer.py.

منطق الدمج:
  - كل حدث مرئي مكتشف يُضيف نقاطه لنتيجة الثانية المقابلة
  - الأحداث عالية النقاط (triple_kill/maniac/savage) تُنتج highlight
    بمفردها حتى بدون صوت قوي
  - الأحداث منخفضة النقاط (has_slain/solo_kill) تُعزز فقط
    مع صوت قوي (لا تُنتج highlight بمفردها)
"""

import json
import logging
import os

logger = logging.getLogger(__name__)

# الأحداث التي تُنتج highlight بمفردها (بغض النظر عن الصوت)
# لأنها نادرة وذات قيمة محتوى عالية
STANDALONE_HIGHLIGHT_EVENTS = {"triple_kill", "maniac", "savage", "legendary"}

# العتبة المنخفضة لـ has_slain/solo_kill — لا تُنتج highlight بمفردها
BOOST_ONLY_EVENTS = {"has_slain", "solo_kill", "double_kill", "lord", "turtle"}


def load_vision_events(events_path: str) -> list[dict]:
    """
    يقرأ نتائج الكشف البصري من outputs/events.json.

    المعاملات:
        events_path: المسار لملف events.json.

    يُرجع:
        قائمة الأحداث المكتشفة، أو قائمة فارغة إذا لم يكن الملف موجوداً.
    """
    if not os.path.exists(events_path):
        logger.warning(f"لا يوجد ملف أحداث رؤية: {events_path}")
        return []

    with open(events_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    detections = data.get("detections", [])
    logger.info(
        f"تم تحميل {len(detections)} حدث بصري من: {events_path} "
        f"({data.get('events_by_type', {})})"
    )
    return detections


def build_vision_score_map(
    detections: list[dict],
    total_seconds: int,
    window: int = 2
) -> dict[int, dict]:
    """
    يبني خريطة نقاط بصرية لكل ثانية.

    كل حدث مكتشف يؤثر على الثانية المقابلة والثانيتين المجاورتين
    (window=2) لأن الإطار المستخرج قد يكون قبل أو بعد لحظة ظهور الإشعار
    بثانية واحدة.

    المعاملات:
        detections:    قائمة الأحداث من load_vision_events().
        total_seconds: إجمالي ثواني الفيديو (لضمان حدود صحيحة).
        window:        نطاق التأثير بالثواني حول كل حدث.

    يُرجع:
        قاموس {ثانية: {"vision_score": N, "vision_events": [...]}}
    """
    score_map: dict[int, dict] = {}

    for detection in detections:
        ts         = int(detection.get("timestamp", 0))
        event_type = detection.get("event_type", "unknown")
        score      = detection.get("score", 0)
        confidence = detection.get("confidence", 0)

        # تطبيق النقاط على نطاق زمني حول الحدث
        for offset in range(-window, window + 1):
            second = ts + offset
            if second < 0 or second >= total_seconds:
                continue

            # تخفيف النقاط للثواني البعيدة عن مركز الحدث
            decay   = 1.0 if offset == 0 else (0.6 if abs(offset) == 1 else 0.3)
            pts     = int(score * decay)

            if second not in score_map:
                score_map[second] = {"vision_score": 0, "vision_events": []}

            # نأخذ أعلى نقطة لهذه الثانية (لا نجمع أحداثاً متعددة في نفس الثانية)
            if pts > score_map[second]["vision_score"]:
                score_map[second]["vision_score"] = pts

            if offset == 0 and event_type not in score_map[second]["vision_events"]:
                score_map[second]["vision_events"].append(event_type)

    total_with_vision = len(score_map)
    total_pts         = sum(v["vision_score"] for v in score_map.values())
    logger.info(
        f"خريطة الرؤية: {total_with_vision} ثانية مُعززة، "
        f"إجمالي نقاط مُضافة: {total_pts}"
    )
    return score_map


def apply_vision_scores(
    scored: list[dict],
    vision_score_map: dict[int, dict],
    vision_standalone_threshold: int = 40
) -> list[dict]:
    """
    يدمج نقاط الرؤية في قائمة التسجيل النهائية.

    المعاملات:
        scored:                   الناتج من scorer.compute_scores().
        vision_score_map:         الناتج من build_vision_score_map().
        vision_standalone_threshold: نقاط بصرية تكفي وحدها لإنتاج highlight
                                  (حتى لو كان الصوت ضعيفاً) — تُستخدم فقط
                                  للأحداث النادرة كـ Maniac/Savage.

    يُرجع:
        قائمة scored مُحدَّثة بنقاط الرؤية وحالة is_highlight المعدّلة.
    """
    vision_boosts     = 0
    vision_standalone = 0

    for entry in scored:
        second = int(entry["timestamp"])

        if second not in vision_score_map:
            entry["vision_score"]  = 0
            entry["vision_events"] = []
            continue

        vision_data  = vision_score_map[second]
        vision_score = vision_data["vision_score"]
        vision_events= vision_data["vision_events"]

        entry["vision_score"]  = vision_score
        entry["vision_events"] = vision_events

        # إضافة نقاط الرؤية للنتيجة الكلية
        new_total = min(entry["total_score"] + vision_score, 100)
        entry["total_score"] = new_total

        # الأحداث النادرة تُنتج highlight بمفردها
        has_standalone_event = any(
            e in STANDALONE_HIGHLIGHT_EVENTS for e in vision_events
        )
        if has_standalone_event and vision_score >= vision_standalone_threshold:
            if not entry["is_highlight"]:
                entry["is_highlight"] = True
                vision_standalone += 1
        elif new_total != entry["total_score"] - vision_score:
            # النقاط البصرية رفعت النتيجة — تحقق من العتبة
            from config import HIGHLIGHT_SCORE_THRESHOLD
            if not entry["is_highlight"] and new_total >= HIGHLIGHT_SCORE_THRESHOLD:
                entry["is_highlight"] = True
                vision_boosts += 1

    logger.info(
        f"الرؤية أضافت: {vision_boosts} highlight بصري مُعزَّز، "
        f"{vision_standalone} highlight مستقل (Maniac/Savage/...)"
    )
    return scored
