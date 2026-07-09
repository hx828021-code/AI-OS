"""
vision/frame_extractor.py — مستخرج الإطارات (Frame Extractor)
المسؤولية: استخراج إطار واحد (frame) من كل ثانية من الفيديو
باستخدام FFmpeg، لتغذية detector.py بصور قابلة للتحليل.
"""

import logging
import os
import subprocess

logger = logging.getLogger(__name__)

# دقة استخراج ثابتة: إطار واحد لكل ثانية (1 fps)
EXTRACTION_FPS = 1


def extract_frames(video_path: str, output_dir: str) -> list[str]:
    """
    يستخرج إطاراً واحداً لكل ثانية من الفيديو ويحفظها كملفات JPG.

    أسماء الملفات بصيغة: frame_000001.jpg, frame_000002.jpg, ...
    حيث الرقم التسلسلي = الثانية + 1 (أول ثانية = frame_000001).

    المعاملات:
        video_path: المسار الكامل لملف الفيديو.
        output_dir: المجلد الذي تُحفظ فيه الإطارات المستخرجة.

    يُرجع:
        قائمة مرتبة بمسارات جميع الإطارات المستخرجة.

    يرفع:
        FileNotFoundError: إذا لم يكن ملف الفيديو موجوداً.
        RuntimeError: إذا فشل FFmpeg في الاستخراج.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"ملف الفيديو غير موجود: {video_path}")

    os.makedirs(output_dir, exist_ok=True)

    # إذا كانت الإطارات مستخرجة مسبقاً، نتجاوز إعادة الاستخراج
    existing = sorted(
        f for f in os.listdir(output_dir)
        if f.startswith("frame_") and f.endswith(".jpg")
    )
    if existing:
        logger.info(
            f"الإطارات موجودة مسبقاً ({len(existing)} إطار)، "
            f"تخطي الاستخراج: {output_dir}"
        )
        return [os.path.join(output_dir, f) for f in existing]

    logger.info(f"استخراج الإطارات من: {video_path} (1 إطار/ثانية)")

    output_pattern = os.path.join(output_dir, "frame_%06d.jpg")

    # بناء أمر FFmpeg:
    # -i        : ملف المدخل
    # -vf fps=1 : استخراج إطار واحد لكل ثانية
    # -q:v 2    : جودة JPEG عالية (نطاق 2-31، الأقل = أفضل)
    # -y        : استبدال الملفات الموجودة
    command = [
        "ffmpeg",
        "-i", video_path,
        "-vf", f"fps={EXTRACTION_FPS}",
        "-q:v", "2",
        "-y",
        output_pattern
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    if result.returncode != 0:
        error_message = result.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"فشل FFmpeg في استخراج الإطارات:\n{error_message}")

    frames = sorted(
        f for f in os.listdir(output_dir)
        if f.startswith("frame_") and f.endswith(".jpg")
    )
    frame_paths = [os.path.join(output_dir, f) for f in frames]

    logger.info(f"تم استخراج {len(frame_paths)} إطار بنجاح")
    return frame_paths


def get_frame_timestamp(frame_path: str) -> float:
    """
    يستخرج الثانية المقابلة لإطار معيّن من اسم ملفه.

    اسم الملف frame_000001.jpg يقابل الثانية 0.0
    (لأن FFmpeg يبدأ العدّ من 1 لكن الفيديو يبدأ من ثانية 0).

    المعاملات:
        frame_path: المسار الكامل أو اسم الملف للإطار.

    يُرجع:
        الثانية المقابلة كـ float.
    """
    filename     = os.path.basename(frame_path)
    name_no_ext  = os.path.splitext(filename)[0]   # frame_000001
    frame_number = int(name_no_ext.split("_")[1])   # 1
    return float(frame_number - 1)
