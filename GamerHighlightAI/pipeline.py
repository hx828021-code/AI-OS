"""
pipeline.py — المنسق الرئيسي
يشغّل جميع مراحل المشروع بالترتيب:
  1. استخراج الصوت
  2. تحويل الصوت إلى نص (Whisper)
  3. تحليل الصوت (4 مؤشرات)
  4. تحليل النص
  5. تحليل الرؤية (OpenCV) ← إذا توفر events.json
  6. حساب النتائج ودمج الصوت + الرؤية
  7. استخراج مقاطع الـ highlight
  8. قطع المقاطع وحفظ التقرير
"""

import logging
import os

from config import BASE_DIR
from audio_analyzer       import analyze_audio
from clip_exporter        import export_clips, save_report
from scorer               import compute_scores, extract_highlight_segments
from transcript_analyzer  import analyze_transcript
from video_processor      import extract_audio
from vision_scorer        import load_vision_events, build_vision_score_map, apply_vision_scores
from models.whisper_loader import transcribe_audio

logger = logging.getLogger(__name__)

EVENTS_PATH = os.path.join(BASE_DIR, "outputs", "events.json")


def run(video_path: str, use_vision: bool = True) -> dict:
    """
    يشغّل خط المعالجة الكامل على ملف فيديو واحد.

    المعاملات:
        video_path:  المسار الكامل لملف الفيديو.
        use_vision:  إذا True، يدمج نتائج الرؤية في التسجيل.

    يُرجع:
        قاموس ملخص بالنتائج.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"ملف الفيديو غير موجود: {video_path}")

    video_name = os.path.splitext(os.path.basename(video_path))[0]

    logger.info("=" * 50)
    logger.info(f"بدء معالجة: {video_name}")
    logger.info("=" * 50)

    # ─── المرحلة 1: استخراج الصوت ────────────────────────────────────
    logger.info("[1/6] استخراج الصوت...")
    audio_path = extract_audio(video_path)

    # ─── المرحلة 2: تحويل الصوت إلى نص ──────────────────────────────
    logger.info("[2/6] تحويل الصوت إلى نص (Whisper)...")
    transcript_path = transcribe_audio(audio_path)

    # ─── المرحلة 3: تحليل الصوت ──────────────────────────────────────
    logger.info("[3/6] تحليل الصوت (4 مؤشرات)...")
    audio_results = analyze_audio(audio_path)

    # ─── المرحلة 4: تحليل النص ───────────────────────────────────────
    logger.info("[4/6] تحليل النص...")
    transcript_results = analyze_transcript(transcript_path)

    # ─── المرحلة 5: تحليل الرؤية ─────────────────────────────────────
    vision_score_map = {}
    if use_vision and os.path.exists(EVENTS_PATH):
        logger.info("[5/6] تحميل نتائج الرؤية البصرية...")
        detections       = load_vision_events(EVENTS_PATH)
        vision_score_map = build_vision_score_map(detections, len(audio_results))
        logger.info(f"      نتائج الرؤية: {len(detections)} حدث مكتشف")
    else:
        logger.info("[5/6] الرؤية البصرية غير متوفرة — تخطي")

    # ─── المرحلة 6: حساب النتائج ودمج المصادر ───────────────────────
    logger.info("[6/6] حساب النتائج ودمج الصوت + الرؤية...")
    scored = compute_scores(audio_results, transcript_results)

    if vision_score_map:
        scored = apply_vision_scores(scored, vision_score_map)

    segments = extract_highlight_segments(scored)

    if not segments:
        logger.warning(
            "لم يتم العثور على أي highlight. "
            "جرّب تخفيض HIGHLIGHT_SCORE_THRESHOLD في config.py"
        )
        return {
            "video":            video_name,
            "highlights_found": 0,
            "clips_exported":   0,
            "report_path":      None,
            "clip_paths":       []
        }

    # ─── المرحلة 7: قطع المقاطع وحفظ التقرير ────────────────────────
    logger.info(f"تصدير {len(segments)} مقطع highlight...")
    clip_paths  = export_clips(video_path, segments, video_name)
    report_path = save_report(scored, segments, clip_paths, video_name)

    summary = {
        "video":            video_name,
        "highlights_found": len(segments),
        "clips_exported":   len(clip_paths),
        "report_path":      report_path,
        "clip_paths":       clip_paths
    }

    logger.info("=" * 50)
    logger.info("اكتملت المعالجة بنجاح!")
    logger.info(f"  Highlights:   {summary['highlights_found']}")
    logger.info(f"  مقاطع محفوظة: {summary['clips_exported']}")
    logger.info(f"  التقرير:      {summary['report_path']}")
    logger.info("=" * 50)

    return summary
