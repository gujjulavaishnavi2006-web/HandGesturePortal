import cv2

class Glow:
    """Draw a soft purple portal glow and a bright center ring."""

    def draw(self, frame, center, radius=100):
        overlay = frame.copy()
        cv2.circle(overlay, center, radius + 55, (255, 0, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.10, frame, 0.90, 0, frame)

        cv2.circle(frame, center, radius, (255, 180, 255), 3, cv2.LINE_AA)
        cv2.circle(frame, center, 7, (255, 255, 255), -1, cv2.LINE_AA)
