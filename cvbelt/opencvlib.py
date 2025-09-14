import cv2
import numpy as np

color_ranges = {
    "red": [(0, 120, 70), (10, 255, 255)],
    "orange": [(10, 100, 20), (25, 255, 255)],
    "yellow": [(25, 100, 100), (35, 255, 255)],
    "green": [(36, 50, 50), (85, 255, 255)],
    "blue": [(90, 50, 50), (130, 255, 255)],
    "purple": [(130, 50, 50), (160, 255, 255)]
}

def detect_lego(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    detected = []

    for color_name, (lower, upper) in color_ranges.items():
        mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5,5),np.uint8))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 500:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            epsilon = 0.02 * cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, epsilon, True)
            shape = "unknown"
            if len(approx) == 3:
                shape = "triangle"
            elif len(approx) == 4:
                ar = w / float(h)
                shape = "square" if 0.9 <= ar <= 1.1 else "rectangle"
            elif len(approx) > 4:
                shape = "circle"

            rect = cv2.minAreaRect(cnt)
            angle = rect[2]

            cv2.drawContours(frame, [cnt], -1, (0,255,0), 2)
            cv2.putText(frame, f"{color_name} {shape}", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)

            detected.append({
                "color": color_name,
                "shape": shape,
                "area": area,
                "bbox": (x, y, w, h),
                "angle": angle
            })

    return frame, detected
