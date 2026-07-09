"""
core/clip_exporter.py — تصدير مقاطع الـ Highlight
المسؤولية: قطع مقاطع الـ highlight من الفيديو الأصلي
وحفظها كملفات MP4 مستقلة في مجلد highlights/.
"""

import json
import logging
import os
import subprocess

from config import CLIP_PADDING_SECONDS, HIGHLIGHTS_DIR, OUTPUT_DIR

logger = logging.getLogger(__name__)


def export_clips(
    video_path: str,
    segments:   list[dict],
    video_name: str
) -> list[str]:
    """
    يقطع مقاطع الـ highlight من الفيديو الأصلي.

    المعاملات:
        video_path: المسار الكامل للفيديو الأصلي.
        segments:   الناتج من scorer.extract_highlight_segments().
        video_name: اسم الفيديو (بدون امتداد) لتسمية الملفات.

    يُرجع:
        قائمة بمسارات ملفات الـ highlight الناتجة.

    يرفع:
        FileNotFoundError: إذا لم يكن ملف الفيديو موجوداً.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"ملف الفيديو غير موجود: {video_path}")

    os.makedirs(HIGHLIGHTS_DIR, exist_ok=True)

    output_paths = []

    for index, segment in enumerate(segments, start=1):
        # إضافة padding قبل/بعد المقطع لمزيد من السياق
        start = max(0.0, segment["start"] - CLIP_PADDING_SECONDS)
        end   = segment["end"] + CLIP_PADDING_SECONDS

        # اسم الملف الناتج: video_name_highlight_01.mp4
        output_filename = f"{video_name}_highlight_{index:02d}.mp4"
        output_path     = os.path.join(HIGHLIGHTS_DIR, output_filename)

        logger.info(
            f"قطع مقطع {index}: "
            f"{start:.1f}s → {end:.1f}s "
            f"(نتيجة: {segment['peak_score']})"
        )

        # أمر FFmpeg لقطع المقطع:
        # -ss   : نقطة البداية (قبل -i لسرعة أكبر)
        # -to   : نقطة النهاية
        # -c    : نسخ الـ streams بدون إعادة ترميز (سريع جداً)
        # -avoid_negative_ts make_zero: تصحيح timestamps
        command = [
            "ffmpeg",
            "-ss", str(start),
            "-to", str(end),
            "-i", video_path,
            "-c", "copy",
            "-avoid_negative_ts", "make_zero",
            "-y",
            output_path
        ]

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        if result.returncode != 0:
            error = result.stderr.decode("utf-8", errors="replace")
            logger.error(f"فشل FFmpeg في قطع المقطع {index}:\n{error}")
            continue  # تخطي هذا المقطع والمتابعة

        logger.info(f"تم حفظ المقطع: {output_path}")
        output_paths.append(output_path)

    logger.info(
        f"تم تصدير {len(output_paths)} من أصل {len(segments)} مقطع"
    )
    return output_paths


def save_report(
    scored:      list[dict],
    segments:    list[dict],
    clip_paths:  list[str],
    video_name:  str
) -> str:
    """
    يحفظ تقرير JSON شامل بجميع نتائج التحليل.

    المعاملات:
        scored:     الناتج الكامل من scorer.compute_scores().
        segments:   مقاطع الـ highlight.
        clip_paths: مسارات ملفات الـ highlight الناتجة.
        video_name: اسم الفيديو.

    يُرجع:
        المسار الكامل لملف التقرير.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    report = {
        "video":      video_name,
        "total_seconds_analyzed": len(scored),
        "highlights_found":       len(segments),
        "clips_exported":         len(clip_paths),
        "segments": [
            {
                "index":        idx + 1,
                "start":        seg["start"],
                "end":          seg["end"],
                "duration":     seg["duration"],
                "peak_score":   seg["peak_score"],
                "emotion_tags": seg["emotion_tags"],
                "clip_path":    clip_paths[idx] if idx < len(clip_paths) else None
            }
            for idx, seg in enumerate(segments)
        ],
        "full_timeline": scored  # كل ثانية مع نقاطها
    }

    report_path = os.path.join(OUTPUT_DIR, f"{video_name}_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    logger.info(f"تم حفظ التقرير: {report_path}")
    return report_path
