"""
vision/run_vision.py — مُشغّل Phase 3A الكامل
يربط frame_extractor.py و detector.py معاً، ويولّد تقرير اختبار
(test run report) يوضّح حالة كل حدث ونتائج التشغيل.

الاستخدام:
    python vision/run_vision.py videos/test.mp4
"""

import argparse
import logging
import os
import sys
import time

# يسمح بتشغيل الملف مباشرة من جذر المشروع أو من داخل vision/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision.frame_extractor import extract_frames, get_frame_timestamp
from vision.detector import EventDetector, EVENT_DEFINITIONS, save_events

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")
FRAMES_DIR    = os.path.join(os.path.dirname(__file__), "test_frames")
OUTPUT_PATH   = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "outputs", "events.json"
)


def build_test_report(
    video_path: str,
    frame_count: int,
    detections: list,
    detector: EventDetector,
    elapsed_seconds: float
) -> str:
    """
    يبني تقرير اختبار نصي يلخّص حالة كل حدث ونتائج التشغيل.
    """
    lines = []
    lines.append("=" * 60)
    lines.append("  Phase 3A — Mobile Legends Vision Engine")
    lines.append("  Test Run Report")
    lines.append("=" * 60)
    lines.append(f"  الفيديو المُحلَّل      : {video_path}")
    lines.append(f"  عدد الإطارات         : {frame_count}")
    lines.append(f"  زمن التحليل          : {elapsed_seconds:.1f} ثانية")
    lines.append(f"  معدل المعالجة        : {frame_count/max(elapsed_seconds,0.01):.1f} إطار/ثانية")
    lines.append(f"  إجمالي الأحداث       : {len(detections)}")
    lines.append("-" * 60)
    lines.append("  حالة كل حدث معرّف:")
    lines.append("-" * 60)

    for event_name in EVENT_DEFINITIONS:
        templates_loaded = len(detector.loaded_templates.get(event_name, []))
        count_detected    = sum(1 for d in detections if d.event_type == event_name)

        if templates_loaded == 0:
            status = "بدون template (غير مفعّل)"
        elif count_detected > 0:
            status = f"نشط — {count_detected} كشف"
        else:
            status = "نشط — 0 كشف في هذا الفيديو"

        lines.append(f"  {event_name:<15} templates={templates_loaded}   {status}")

    lines.append("-" * 60)

    if detections:
        lines.append("  أعلى 10 أحداث بدرجة الثقة:")
        top = sorted(detections, key=lambda d: d.confidence, reverse=True)[:10]
        for d in top:
            mm, ss = int(d.timestamp) // 60, int(d.timestamp) % 60
            lines.append(
                f"    [{mm:02d}:{ss:02d}] {d.event_type:<12} "
                f"ثقة={d.confidence:.3f}  template={d.template}"
            )
    else:
        lines.append("  لا توجد أحداث مكتشفة في هذا الفيديو.")

    lines.append("=" * 60)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Phase 3A — Mobile Legends Vision Engine"
    )
    parser.add_argument("video", help="مسار ملف الفيديو (مثال: videos/test.mp4)")
    args = parser.parse_args()

    start_time = time.time()

    # ─── 1. استخراج الإطارات ──────────────────────────────────────────
    logger.info("[1/3] استخراج الإطارات (1 فريم/ثانية)...")
    frame_paths = extract_frames(args.video, FRAMES_DIR)

    frames_with_timestamps = [
        (path, get_frame_timestamp(path)) for path in frame_paths
    ]

    # ─── 2. تحميل الكاشف وتشغيله ──────────────────────────────────────
    logger.info("[2/3] تحميل الكاشف وتحليل الإطارات...")
    detector   = EventDetector(templates_dir=TEMPLATES_DIR)
    detections = detector.detect_in_frames(frames_with_timestamps)

    # ─── 3. حفظ النتائج وبناء التقرير ─────────────────────────────────
    logger.info("[3/3] حفظ النتائج وبناء تقرير الاختبار...")
    save_events(detections, OUTPUT_PATH)

    elapsed = time.time() - start_time
    report  = build_test_report(
        args.video, len(frame_paths), detections, detector, elapsed
    )

    print("\n" + report)

    report_path = os.path.join(
        os.path.dirname(OUTPUT_PATH), "vision_test_report.txt"
    )
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    logger.info(f"تقرير الاختبار محفوظ في: {report_path}")


if __name__ == "__main__":
    main()
