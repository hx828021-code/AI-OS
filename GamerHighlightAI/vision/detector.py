"""
vision/detector.py — كاشف الأحداث البصرية
Templates مبنية مباشرة من إطارات الفيديو (1280x720 OBS)
"""

import json
import logging
import os
from dataclasses import dataclass

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# ROI محسوبة من إطارات الفيديو الحقيقية (1280x720 OBS)
# شريط القتل: y=0.28-0.42, x=0.35-0.70
KILL_BANNER_ROI = (0.35, 0.28, 0.70, 0.42)
MULTI_KILL_ROI  = (0.20, 0.15, 0.80, 0.50)
FULL_SCREEN_ROI = (0.00, 0.00, 1.00, 1.00)
TOP_HALF_ROI    = (0.00, 0.00, 1.00, 0.50)

EVENT_DEFINITIONS: dict[str, dict] = {
    "has_slain":  {
        "templates": ["has_slain_v1.jpg", "has_slain_v2.jpg"],
        "roi": KILL_BANNER_ROI, "confidence_threshold": 0.75, "score": 20,
    },
    "solo_kill":  {
        "templates": ["solo_kill_v1.jpg"],
        "roi": KILL_BANNER_ROI, "confidence_threshold": 0.75, "score": 25,
    },
    "double_kill":{"templates": ["double_kill_v1.jpg"], "roi": MULTI_KILL_ROI, "confidence_threshold": 0.70, "score": 40},
    "triple_kill":{"templates": ["triple_kill_v1.jpg"], "roi": MULTI_KILL_ROI, "confidence_threshold": 0.70, "score": 60},
    "maniac":     {"templates": ["maniac_v1.jpg"],      "roi": MULTI_KILL_ROI, "confidence_threshold": 0.70, "score": 85},
    "savage":     {"templates": ["savage_v1.jpg"],      "roi": MULTI_KILL_ROI, "confidence_threshold": 0.70, "score": 100},
    "legendary":  {"templates": ["legendary_v1.jpg"],   "roi": MULTI_KILL_ROI, "confidence_threshold": 0.70, "score": 75},
    "victory":    {"templates": ["victory_v1.jpg"],     "roi": FULL_SCREEN_ROI,"confidence_threshold": 0.75, "score": 50},
    "defeat":     {"templates": ["defeat_v1.jpg"],      "roi": FULL_SCREEN_ROI,"confidence_threshold": 0.75, "score": 20},
    "lord":       {"templates": ["lord_v1.jpg"],        "roi": TOP_HALF_ROI,   "confidence_threshold": 0.65, "score": 35},
    "turtle":     {"templates": ["turtle_v1.jpg"],      "roi": TOP_HALF_ROI,   "confidence_threshold": 0.65, "score": 30},
}


@dataclass
class DetectionResult:
    timestamp:  float
    event_type: str
    confidence: float
    template:   str
    location:   tuple
    score:      int

    def to_dict(self) -> dict:
        return {
            "timestamp":  self.timestamp,
            "event_type": self.event_type,
            "confidence": round(self.confidence, 4),
            "template":   self.template,
            "location":   list(self.location),
            "score":      self.score,
        }


class EventDetector:
    def __init__(self, templates_dir: str):
        self.templates_dir    = templates_dir
        self.loaded_templates = {}
        self._load_templates()

    def _load_templates(self):
        missing = 0
        for name, defn in EVENT_DEFINITIONS.items():
            loaded = []
            for fn in defn["templates"]:
                path = os.path.join(self.templates_dir, fn)
                if not os.path.exists(path):
                    logger.warning(f"[{name}] template مفقود: {path}")
                    missing += 1
                    continue
                img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    loaded.append(img)
                    logger.info(f"[{name}] تم تحميل: {fn} ({img.shape[1]}x{img.shape[0]}) نقاط={defn['score']}")
            self.loaded_templates[name] = loaded
        ready = [n for n, t in self.loaded_templates.items() if t]
        logger.info(f"الكاشف جاهز — نشط: {len(ready)}/{len(EVENT_DEFINITIONS)} — مفقود: {missing}")

    def _crop_roi(self, frame, roi):
        h, w = frame.shape[:2]
        x1, y1, x2, y2 = roi
        px1, py1 = int(x1*w), int(y1*h)
        px2, py2 = int(x2*w), int(y2*h)
        return frame[py1:py2, px1:px2], px1, py1

    def detect_in_frame(self, frame_path: str, timestamp: float):
        frame = cv2.imread(frame_path, cv2.IMREAD_GRAYSCALE)
        if frame is None:
            return []
        results = []
        for name, templates in self.loaded_templates.items():
            if not templates:
                continue
            defn = EVENT_DEFINITIONS[name]
            roi, ox, oy = self._crop_roi(frame, defn["roi"])
            best_val, best_idx = 0.0, 0
            for idx, tmpl in enumerate(templates):
                if tmpl.shape[0] > roi.shape[0] or tmpl.shape[1] > roi.shape[1]:
                    continue
                res = cv2.matchTemplate(roi, tmpl, cv2.TM_CCOEFF_NORMED)
                val = float(np.max(res))
                if val > best_val:
                    best_val, best_idx = val, idx
            if best_val >= defn["confidence_threshold"]:
                tmpl = templates[best_idx]
                res  = cv2.matchTemplate(roi, tmpl, cv2.TM_CCOEFF_NORMED)
                loc  = np.unravel_index(np.argmax(res), res.shape)
                results.append(DetectionResult(
                    timestamp=timestamp, event_type=name,
                    confidence=best_val, template=defn["templates"][best_idx],
                    location=(ox+int(loc[1]), oy+int(loc[0])), score=defn["score"]
                ))
                logger.info(f"[{timestamp:.0f}s] {name} ثقة={best_val:.3f} نقاط={defn['score']}")
        return results

    def detect_in_frames(self, frame_paths_with_timestamps):
        all_det = []
        total   = len(frame_paths_with_timestamps)
        logger.info(f"بدء تحليل {total} إطار...")
        for i, (path, ts) in enumerate(frame_paths_with_timestamps, 1):
            all_det.extend(self.detect_in_frame(path, ts))
            if i % 200 == 0:
                logger.info(f"تمت معالجة {i}/{total}...")
        logger.info(f"اكتمل — {total} إطار، {len(all_det)} حدث")
        return all_det


def save_events(detections, output_path: str) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    by_type = {}
    for d in detections:
        by_type[d.event_type] = by_type.get(d.event_type, 0) + 1
    output = {"total_events": len(detections), "events_by_type": by_type,
              "detections": [d.to_dict() for d in detections]}
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    logger.info(f"تم حفظ {len(detections)} حدث في: {output_path}")
    return output_path
