"""
main.py — نقطة الدخول
الاستخدام:
    python main.py videos/test.mp4              ← تشغيل كامل (صوت + رؤية)
    python main.py videos/test.mp4 --no-vision  ← صوت فقط (أسرع)
    python main.py videos/test.mp4 --vision-only ← تحليل بصري فقط
"""

import argparse
import logging
import os
import sys

# إضافة مسار models للـ import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline import run

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/gamer_highlight.log", encoding="utf-8")
    ]
)

logger = logging.getLogger(__name__)


def run_vision_pipeline(video_path: str) -> None:
    """يشغّل تحليل الرؤية البصرية فقط (vision/run_vision.py)."""
    import subprocess
    logger.info("تشغيل تحليل الرؤية البصرية...")
    result = subprocess.run(
        [sys.executable, "vision/run_vision.py", video_path],
        check=False
    )
    if result.returncode != 0:
        logger.warning("تحليل الرؤية انتهى بخطأ — سيُكمل بدون رؤية")


def main():
    parser = argparse.ArgumentParser(
        description="GamerHighlightAI -- استخراج تلقائي للقطات الألعاب المثيرة"
    )
    parser.add_argument("video", help="المسار لملف الفيديو")
    parser.add_argument("--no-vision",    action="store_true", help="تخطي تحليل الرؤية")
    parser.add_argument("--vision-only",  action="store_true", help="تحليل بصري فقط بدون معالجة صوت")
    parser.add_argument("--run-vision",   action="store_true", help="شغّل تحليل الرؤية قبل المعالجة")

    args = parser.parse_args()

    try:
        if args.vision_only:
            run_vision_pipeline(args.video)
            return

        if args.run_vision:
            run_vision_pipeline(args.video)

        use_vision = not args.no_vision
        summary    = run(args.video, use_vision=use_vision)

        print("\n[OK] اكتملت المعالجة!")
        print(f"   الفيديو:      {summary['video']}")
        print(f"   Highlights:   {summary['highlights_found']}")
        print(f"   مقاطع محفوظة: {summary['clips_exported']}")
        print(f"   التقرير:      {summary['report_path']}")

        if summary["clip_paths"]:
            print("\n   مقاطع الـ Highlight:")
            for path in summary["clip_paths"]:
                print(f"   - {path}")

    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)
    except Exception as e:
        logger.exception(f"خطأ غير متوقع: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
