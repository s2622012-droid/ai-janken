import cv2
import numpy as np


def capture_gesture(camera_index: int = 0) -> str:
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError("カメラを開けませんでした。")
    try:
        frame = None
        for _ in range(5):
            ok, candidate = cap.read()
            if ok:
                frame = candidate
        if frame is None:
            raise RuntimeError("フレームを取得できませんでした。")
        return _detect_fallback_opencv(frame)
    finally:
        cap.release()


def _detect_fallback_opencv(frame) -> str:
    ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    mask = cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.dilate(mask, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return "rock"

    hand = max(contours, key=cv2.contourArea)
    if cv2.contourArea(hand) < 3000:
        return "rock"

    hull = cv2.convexHull(hand, returnPoints=False)
    if hull is None or len(hull) < 3:
        return "rock"

    try:
        defects = cv2.convexityDefects(hand, hull)
    except cv2.error:
        return "rock"

    if defects is None:
        return "rock"

    arr = np.asarray(defects)
    if arr.ndim != 3 or arr.shape[0] == 0 or arr.shape[2] < 4:
        return "rock"

    gaps = sum(1 for row in arr[:, 0, :] if row[3] > 8000)
    if gaps <= 1:
        return "rock"
    if gaps == 2:
        return "scissors"
    return "paper"
