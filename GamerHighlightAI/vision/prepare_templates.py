"""
vision/prepare_templates.py — أداة تحضير الـ templates
المسؤولية: مساعدة على بناء قائمة templates معتمدة من screenshots
حقيقية، ضمن بنية المجلدين المطلوبة لمعمارية الكشف من مرحلتين:

  vision/templates/trigger/banner_frame.jpg   ← قالب الشريط الفارغ
  vision/templates/text_labels/<event>.jpg    ← قالب نص كل حدث

هذه أداة تشغيلها يدوي مرة واحدة عند إعداد/تحديث الـ templates،
وليست جزءاً من خط معالجة الفيديو نفسه.

الاستخدام:
    python vision/prepare_templates.py --list
    python vision/prepare_templates.py --crop-text screenshot.jpg maniac.jpg 1130 220 1470 280
    python vision/prepare_templates.py --crop-trigger screenshot.jpg 980 195 1620 300
"""

import argparse
import os

import cv2

TEMPLATES_DIR    = os.path.join(os.path.dirname(__file__), "templates")
TRIGGER_DIR      = os.path.join(TEMPLATES_DIR, "trigger")
TEXT_LABELS_DIR  = os.path.join(TEMPLATES_DIR, "text_labels")

MIN_RECOMMENDED_WIDTH  = 250
MIN_RECOMMENDED_HEIGHT = 40


def list_templates() -> None:
    """يعرض حالة قالب الـ trigger وكل قوالب النص المعتمدة."""
    print("=" * 70)
    print("  حالة trigger template (الشريط الفارغ):")
    print("=" * 70)

    trigger_path = os.path.join(TRIGGER_DIR, "banner_frame.jpg")
    if os.path.exists(trigger_path):
        img = cv2.imread(trigger_path)
        h, w = img.shape[:2] if img is not None else (0, 0)
        print(f"  banner_frame.jpg  {w}x{h}  [معتمد]")
    else:
        print("  banner_frame.jpg  غير موجود — الكشف كله متوقف بدونه!")

    print("\n" + "=" * 70)
    print("  حالة text_labels (قوالب نص كل حدث):")
    print("=" * 70)

    if not os.path.exists(TEXT_LABELS_DIR) or not os.listdir(TEXT_LABELS_DIR):
        print("  لا توجد أي قوالب نص بعد.")
    else:
        for filename in sorted(os.listdir(TEXT_LABELS_DIR)):
            path = os.path.join(TEXT_LABELS_DIR, filename)
            img  = cv2.imread(path)
            if img is None:
                print(f"  {filename:<30} تعذّرت القراءة")
                continue
            h, w = img.shape[:2]
            warning = ""
            if w < MIN_RECOMMENDED_WIDTH or h < MIN_RECOMMENDED_HEIGHT:
                warning = "  ⚠ دقة منخفضة"
            print(f"  {filename:<30} {w}x{h:<6}{warning}")

    print("=" * 70)
    print(
        "  لإضافة قالب نص جديد من screenshot حقيقي:\n"
        "  python vision/prepare_templates.py --crop-text "
        "<screenshot.jpg> <event_name.jpg> <x1> <y1> <x2> <y2>\n\n"
        "  لتحديث قالب الـ trigger:\n"
        "  python vision/prepare_templates.py --crop-trigger "
        "<screenshot.jpg> <x1> <y1> <x2> <y2>"
    )


def crop_text_template(
    screenshot_path: str, output_name: str,
    x1: int, y1: int, x2: int, y2: int
) -> None:
    """
    يقصّ منطقة نص محددة بالبكسل من screenshot حقيقي ويحفظها
    كقالب نص معتمد في text_labels/.

    المعاملات:
        screenshot_path: مسار لقطة الشاشة الحقيقية كاملة الدقة.
        output_name:     اسم الملف الناتج (يجب أن يطابق أحد
                         الأسماء المذكورة في EVENT_DEFINITIONS
                         داخل detector.py لكي يُحمَّل تلقائياً).
        x1, y1, x2, y2:  حدود القص بالبكسل من الصورة الأصلية.
    """
    if not os.path.exists(screenshot_path):
        print(f"خطأ: الملف غير موجود: {screenshot_path}")
        return

    img = cv2.imread(screenshot_path)
    if img is None:
        print(f"خطأ: تعذّرت قراءة الصورة: {screenshot_path}")
        return

    crop = img[y1:y2, x1:x2]
    if crop.size == 0:
        print("خطأ: منطقة القص فارغة — تحقق من إحداثيات x1,y1,x2,y2")
        return

    os.makedirs(TEXT_LABELS_DIR, exist_ok=True)
    output_path = os.path.join(TEXT_LABELS_DIR, output_name)
    cv2.imwrite(output_path, crop)

    h, w = crop.shape[:2]
    print(f"تم حفظ قالب النص: {output_name} ({w}x{h}) في {output_path}")

    if w < MIN_RECOMMENDED_WIDTH or h < MIN_RECOMMENDED_HEIGHT:
        print(f"⚠ تحذير: الدقة ({w}x{h}) صغيرة جداً، تحقق من إحداثيات القص.")


def crop_trigger_template(
    screenshot_path: str, x1: int, y1: int, x2: int, y2: int
) -> None:
    """
    يقصّ منطقة الشريط الأزرق الفارغ ويحفظها كـ trigger template.
    يُفضَّل اختيار منطقة من إشعار لا يحتوي صورة شخصية متغيّرة
    قدر الإمكان (مثل الحدود والزخارف الثابتة في الشريط).
    """
    if not os.path.exists(screenshot_path):
        print(f"خطأ: الملف غير موجود: {screenshot_path}")
        return

    img = cv2.imread(screenshot_path)
    if img is None:
        print(f"خطأ: تعذّرت قراءة الصورة: {screenshot_path}")
        return

    crop = img[y1:y2, x1:x2]
    if crop.size == 0:
        print("خطأ: منطقة القص فارغة — تحقق من إحداثيات x1,y1,x2,y2")
        return

    os.makedirs(TRIGGER_DIR, exist_ok=True)
    output_path = os.path.join(TRIGGER_DIR, "banner_frame.jpg")
    cv2.imwrite(output_path, crop)

    h, w = crop.shape[:2]
    print(f"تم حفظ trigger template: banner_frame.jpg ({w}x{h})")
    print(
        "تذكير: إذا غيّرت هذا القالب، تحقق من تحديث TEXT_BOX_OFFSET_IN_TRIGGER "
        "في detector.py لمطابقة موقع النص الجديد نسبةً لهذا القص."
    )


def main():
    parser = argparse.ArgumentParser(description="أداة تحضير templates للكاشف")
    parser.add_argument("--list", action="store_true", help="عرض حالة كل القوالب")
    parser.add_argument(
        "--crop-text", nargs=6,
        metavar=("SCREENSHOT", "OUTPUT_NAME", "X1", "Y1", "X2", "Y2"),
        help="قص قالب نص جديد من screenshot حقيقي"
    )
    parser.add_argument(
        "--crop-trigger", nargs=5,
        metavar=("SCREENSHOT", "X1", "Y1", "X2", "Y2"),
        help="قص/تحديث قالب الـ trigger من screenshot حقيقي"
    )
    args = parser.parse_args()

    if args.list:
        list_templates()
    elif args.crop_text:
        screenshot, name, x1, y1, x2, y2 = args.crop_text
        crop_text_template(screenshot, name, int(x1), int(y1), int(x2), int(y2))
    elif args.crop_trigger:
        screenshot, x1, y1, x2, y2 = args.crop_trigger
        crop_trigger_template(screenshot, int(x1), int(y1), int(x2), int(y2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
