"""
models/whisper_loader.py — تحميل وتشغيل Whisper
المسؤولية: تحميل نموذج Whisper محلياً وتحويل الصوت إلى نص،
ثم حفظ النتائج كـ JSON في مجلد transcripts/.
"""

import json
import logging
import os

import whisper

from config import TRANSCRIPTS_DIR, WHISPER_MODEL

logger = logging.getLogger(__name__)

# متغير عام للنموذج — يُحمَّل مرة واحدة ويُعاد استخدامه
_model = None


def _get_model():
    """
    يُحمّل نموذج Whisper عند أول استخدام (Lazy Loading).
    يُعيد نفس النموذج في الاستدعاءات اللاحقة لتوفير الوقت.
    """
    global _model
    if _model is None:
        logger.info(f"تحميل نموذج Whisper: {WHISPER_MODEL} ...")
        _model = whisper.load_model(WHISPER_MODEL)
        logger.info("تم تحميل النموذج بنجاح")
    return _model


def transcribe_audio(audio_path: str) -> str:
    """
    يحوّل ملف صوت WAV إلى نص ويحفظ النتائج كـ JSON.

    المعاملات:
        audio_path: المسار لملف WAV.

    يُرجع:
        المسار الكامل لملف JSON الناتج في transcripts/.

    يرفع:
        FileNotFoundError: إذا لم يكن ملف الصوت موجوداً.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"ملف الصوت غير موجود: {audio_path}")

    os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)

    # اسم ملف النص بنفس اسم الصوت
    base_name       = os.path.splitext(os.path.basename(audio_path))[0]
    transcript_path = os.path.join(TRANSCRIPTS_DIR, f"{base_name}.json")

    # إذا كان النص موجوداً مسبقاً، نتجاوز إعادة التحليل (توفير الوقت)
    if os.path.exists(transcript_path):
        logger.info(f"النص موجود مسبقاً، تخطي التحليل: {transcript_path}")
        return transcript_path

    logger.info(f"تحويل الصوت إلى نص: {audio_path}")

    model = _get_model()

    # تشغيل Whisper
    # language=None → كشف تلقائي للغة
    # task="transcribe" → نسخ (وليس ترجمة)
    result = model.transcribe(
        audio_path,
        task="transcribe",
        verbose=False  # إيقاف الطباعة التفصيلية
    )

    # حفظ النتيجة كـ JSON
    with open(transcript_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    logger.info(
        f"تم النسخ بنجاح: {len(result.get('segments', []))} segment → {transcript_path}"
    )
    return transcript_path
