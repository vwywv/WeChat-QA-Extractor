"""ocr.py - Vision 框架 OCR 引擎。

从截图文件中提取文本和 bounding box。
输入：截图文件路径
输出：list[{text, bbox}]，bbox 为 (x, y, w, h) 像素坐标
"""

import Vision
import Quartz
from Foundation import NSURL

MIN_CONFIDENCE = 0.5


def _run_vision_ocr(image_path: str) -> list:
    """调用 Vision 框架执行 OCR，返回原始结果列表。"""
    url = NSURL.fileURLWithPath_(image_path)
    source = Quartz.CGImageSourceCreateWithURL(url, None)
    if source is None:
        return []

    cg_image = Quartz.CGImageSourceCreateImageAtIndex(source, 0, None)
    if cg_image is None:
        return []

    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    request.setUsesLanguageCorrection_(True)

    handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(
        cg_image, None
    )
    success = handler.performRequests_error_([request], None)
    if not success:
        return []

    return request.results_() or []


def recognize_text(
    image_path: str,
    image_width: int,
    image_height: int,
) -> list[dict]:
    """从截图文件中识别文本，返回带像素坐标的文本列表。

    Args:
        image_path: 截图文件路径
        image_width: 图片宽度（像素）
        image_height: 图片高度（像素）

    Returns:
        [{text: str, bbox: (x, y, w, h)}] 按 y 坐标排序
    """
    raw_results = _run_vision_ocr(image_path)
    items = []

    for obs in raw_results:
        candidates = obs.topCandidates_(1)
        if not candidates:
            continue
        candidate = candidates[0]
        if candidate.confidence < MIN_CONFIDENCE:
            continue

        text = candidate.string
        bb = obs.boundingBox()
        x = int(bb.origin.x * image_width)
        y = int(bb.origin.y * image_height)
        w = int(bb.size.width * image_width)
        h = int(bb.size.height * image_height)

        items.append({"text": text, "bbox": (x, y, w, h)})

    items.sort(key=lambda it: it["bbox"][1])
    return items
