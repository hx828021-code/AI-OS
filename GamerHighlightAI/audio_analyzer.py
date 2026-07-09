"""
audio_analyzer.py — تحليل الصوت (4 مؤشرات)
النتيجة = طاقة (0-40) + تذبذب (0-35) + نبرة (0-15) + ZCR (0-10) = max 100

منطق التسجيل:
  - طاقة عالية + variance عالٍ (>50)    → صراخ/إثارة حقيقية  → نقاط عالية
  - طاقة عالية + variance متوسط (10-50) → صوت إنسان عادي     → نقاط متوسطة
  - طاقة عالية + variance منخفض (<1)    → بوت/لعبة ثابتة     → نقاط منخفضة
"""

import json
import logging
import os

import librosa
import numpy as np

from config import (
    AUDIO_FRAME_LENGTH, AUDIO_HOP_LENGTH,
    AUDIO_RULES_FILE, AUDIO_SAMPLE_RATE
)

logger = logging.getLogger(__name__)


def _load_rules():
    with open(AUDIO_RULES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def analyze_audio(audio_path: str) -> list[dict]:
    """
    يحلل ملف WAV ويُرجع قائمة نتائج لكل ثانية.
    يستخدم 4 مؤشرات: RMS Energy، RMS Variance، Pitch F0، ZCR.
    """
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"ملف الصوت غير موجود: {audio_path}")

    rules                = _load_rules()
    pitch_threshold      = rules.get("pitch_threshold",      1200)
    pitch_soft_threshold = rules.get("pitch_soft_threshold", 1100)
    var_high             = rules.get("variance_high",        50.0)
    var_mid              = rules.get("variance_mid",         10.0)

    logger.info(f"تحليل الصوت: {audio_path}")

    y, sr         = librosa.load(audio_path, sr=AUDIO_SAMPLE_RATE)
    total_seconds = int(len(y) / sr)

    # ─── RMS ──────────────────────────────────────────────────────────
    rms_frames = librosa.feature.rms(
        y=y, frame_length=AUDIO_FRAME_LENGTH, hop_length=AUDIO_HOP_LENGTH
    )[0]
    rms_db   = librosa.amplitude_to_db(rms_frames, ref=np.max)
    rms_norm = (rms_db - rms_db.min()) / max(rms_db.max() - rms_db.min(), 1) * 100

    p90 = float(np.percentile(rms_norm, 90))
    p70 = float(np.percentile(rms_norm, 70))
    p50 = float(np.percentile(rms_norm, 50))

    # ─── Pitch (YIN) ──────────────────────────────────────────────────
    logger.info("حساب النبرة (Pitch)...")
    f0 = librosa.yin(
        y, fmin=80, fmax=2000, sr=sr,
        frame_length=AUDIO_FRAME_LENGTH, hop_length=AUDIO_HOP_LENGTH
    )

    # ─── ZCR ──────────────────────────────────────────────────────────
    zcr = librosa.feature.zero_crossing_rate(
        y, frame_length=AUDIO_FRAME_LENGTH, hop_length=AUDIO_HOP_LENGTH
    )[0]

    # محاذاة الأطوال
    min_len  = min(len(rms_norm), len(f0), len(zcr))
    rms_norm = rms_norm[:min_len]
    rms_db   = rms_db[:min_len]
    f0       = f0[:min_len]
    zcr      = zcr[:min_len]

    # ─── ZCR Percentiles — خارج الـ loop لتجنب إعادة الحساب 3000 مرة ──
    zcr_p90 = float(np.percentile(zcr, 90))
    zcr_p50 = float(np.percentile(zcr, 50))

    fps     = sr / AUDIO_HOP_LENGTH
    results = []

    for sec in range(total_seconds):
        fs = int(sec * fps)
        fe = min(int((sec + 1) * fps), min_len)
        if fs >= min_len or fe <= fs:
            continue

        seg_rms  = rms_norm[fs:fe]
        seg_rmsb = rms_db[fs:fe]
        seg_f0   = f0[fs:fe]
        seg_zcr  = zcr[fs:fe]

        avg_rms  = float(np.mean(seg_rms))
        avg_db   = float(np.mean(seg_rmsb))
        rms_var  = float(np.var(seg_rmsb))

        voiced     = seg_rms > p50
        mean_pitch = float(np.mean(seg_f0[voiced])) if np.any(voiced) else 0.0
        avg_zcr    = float(np.mean(seg_zcr))

        # ── طاقة (0-40) ────────────────────────────────────────────
        if avg_rms >= p90:
            e_score = 40
        elif avg_rms >= p70:
            ratio   = (avg_rms - p70) / max(p90 - p70, 1)
            e_score = int(24 + ratio * 16)
        elif avg_rms >= p50:
            ratio   = (avg_rms - p50) / max(p70 - p50, 1)
            e_score = int(8 + ratio * 16)
        else:
            e_score = 0

        # ── تذبذب RMS Variance (0-35) ───────────────────────────────
        if rms_var >= var_high:
            v_score = 35
        elif rms_var >= var_mid:
            ratio   = (rms_var - var_mid) / max(var_high - var_mid, 1)
            v_score = int(15 + ratio * 20)
        elif rms_var >= 1.0:
            ratio   = (rms_var - 1.0) / max(var_mid - 1.0, 1)
            v_score = int(5 + ratio * 10)
        else:
            v_score = 0  # صوت ثابت = بوت/لعبة

        # ── نبرة Pitch (0-15) ────────────────────────────────────────
        if mean_pitch >= pitch_threshold:
            p_score = 15
        elif mean_pitch >= pitch_soft_threshold:
            p_score = 8
        else:
            p_score = 0

        # ── ZCR (0-10) ───────────────────────────────────────────────
        if avg_zcr >= zcr_p90:
            z_score = 10
        elif avg_zcr >= zcr_p50:
            ratio   = (avg_zcr - zcr_p50) / max(zcr_p90 - zcr_p50, 1e-10)
            z_score = int(ratio * 10)
        else:
            z_score = 0

        audio_score = min(e_score + v_score + p_score + z_score, 100)

        results.append({
            "timestamp":      float(sec),
            "rms_db":         round(avg_db, 2),
            "energy":         round(avg_rms / 100, 4),
            "pitch_hz":       round(mean_pitch, 1),
            "rms_variance":   round(rms_var, 4),
            "zcr":            round(avg_zcr, 4),
            "energy_score":   e_score,
            "pitch_score":    p_score,
            "variance_score": v_score,
            "zcr_score":      z_score,
            "audio_score":    audio_score,
            "is_peak":        avg_rms >= p90,
        })

    logger.info(
        f"تم تحليل {total_seconds} ثانية — "
        f"P90:{p90:.1f} — "
        f"فوق 60 نقطة: {sum(1 for r in results if r['audio_score'] >= 60)}"
    )
    return results
