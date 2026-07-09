"""
video_processor.py — معالجة الفيديو
المسؤولية: استخراج صوت الميكروفون فقط من ملف الفيديو، بمعزل
عن صوت اللعبة/البوت، إذا كان الفيديو مسجلاً بمسارات صوتية متعددة
(مثل تسجيلات OBS بإعداد Multi-track).

إذا كان الفيديو يحتوي مساراً صوتياً واحداً فقط (مثل تسجيلات
XRecorder القديمة)، يُستخرج هذا المسار كما هو (سلوك قديم متوافق).
"""

import json
import os
import subprocess
import logging

from config import AUDIO_DIR, AUDIO_SAMPLE_RATE

logger = logging.getLogger(__name__)


def _count_audio_streams(video_path: str) -> int:
    """
    يستخدم ffprobe لمعرفة عدد المسارات الصوتية (audio streams) في الفيديو.

    المعاملات:
        video_path: المسار الكامل لملف الفيديو.

    يُرجع:
        عدد المسارات الصوتية (0 إذا لم يوجد صوت، 1 لمسار واحد، إلخ).
    """
    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "a",
        "-show_entries", "stream=index",
        "-of", "json",
        video_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if result.returncode != 0:
        logger.warning("فشل ffprobe في فحص المسارات الصوتية — سيُفترض مسار واحد")
        return 1

    try:
        data    = json.loads(result.stdout.decode("utf-8"))
        streams = data.get("streams", [])
        return len(streams)
    except (json.JSONDecodeError, KeyError):
        return 1


def extract_audio(video_path: str, track_index: int = 0) -> str:
    """
    يستخرج مساراً صوتياً محدداً من ملف فيديو ويحفظه كـ WAV.

    إذا كان الفيديو يحتوي على أكثر من مسار صوتي (مثل تسجيل OBS
    بـ Multi-track حيث Track 1 = ميكروفون و Track 2 = صوت الجهاز)،
    يُستخرج المسار المحدد بـ track_index فقط (افتراضياً المسار الأول
    = الميكروفون عادة في إعدادات OBS الموصى بها).

    إذا كان الفيديو بمسار واحد فقط (مثل XRecorder)، يُستخرج هذا
    المسار كما هو بدون أي تغيير في السلوك.

    المعاملات:
        video_path:  المسار الكامل لملف الفيديو المدخل.
        track_index: رقم المسار الصوتي المطلوب استخراجه (0 = الأول).
                     يُستخدم فقط إذا كان الفيديو متعدد المسارات.

    يُرجع:
        المسار الكامل لملف الصوت الناتج (.wav).

    يرفع:
        FileNotFoundError: إذا لم يكن ملف الفيديو موجوداً.
        RuntimeError: إذا فشل FFmpeg في معالجة الملف.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"ملف الفيديو غير موجود: {video_path}")

    os.makedirs(AUDIO_DIR, exist_ok=True)

    base_name  = os.path.splitext(os.path.basename(video_path))[0]
    audio_path = os.path.join(AUDIO_DIR, f"{base_name}.wav")

    if os.path.exists(audio_path):
        logger.info(f"الصوت موجود مسبقاً، تخطي الاستخراج: {audio_path}")
        return audio_path

    # فحص عدد المسارات الصوتية في الفيديو
    audio_stream_count = _count_audio_streams(video_path)

    if audio_stream_count > 1:
        logger.info(
            f"تم اكتشاف {audio_stream_count} مسارات صوتية — "
            f"استخراج المسار {track_index} فقط (الميكروفون)"
        )
        map_arg = f"0:a:{track_index}"
    else:
        logger.info("مسار صوتي واحد — استخراج كما هو (وضع XRecorder/متوافق)")
        map_arg = "0:a:0"

    logger.info(f"استخراج الصوت من: {video_path}")

    # بناء أمر FFmpeg:
    # -map 0:a:N  : يحدد المسار الصوتي رقم N فقط (يتجاهل باقي المسارات)
    # -vn         : تجاهل الفيديو (audio only)
    # -acodec pcm_s16le : ترميز PCM 16-bit (صيغة WAV القياسية)
    # -ar         : معدل أخذ العينات
    # -ac 1       : قناة واحدة (mono) — أسرع وأكفأ للتحليل
    # -y          : استبدال الملف إذا كان موجوداً
    command = [
        "ffmpeg",
        "-i", video_path,
        "-map", map_arg,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", str(AUDIO_SAMPLE_RATE),
        "-ac", "1",
        "-y",
        audio_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if result.returncode != 0:
        error_message = result.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"فشل FFmpeg في استخراج الصوت:\n{error_message}")

    logger.info(f"تم استخراج الصوت بنجاح: {audio_path}")
    return audio_path


def get_video_duration(video_path: str) -> float:
    """
    يُرجع مدة الفيديو بالثواني باستخدام ffprobe.

    المعاملات:
        video_path: المسار الكامل لملف الفيديو.

    يُرجع:
        المدة بالثواني كـ float.

    يرفع:
        RuntimeError: إذا فشل ffprobe في قراءة المعلومات.
    """
    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if result.returncode != 0:
        raise RuntimeError(f"فشل ffprobe في قراءة مدة الفيديو: {video_path}")

    duration = float(result.stdout.decode("utf-8").strip())
    logger.info(f"مدة الفيديو: {duration:.2f} ثانية")
    return duration
