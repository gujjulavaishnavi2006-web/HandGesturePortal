import cv2
import mediapipe as mp

class HandTracker:
    """Reusable webcam hand tracker. update() returns (success, (x, y), pinch)."""

    def __init__(self, screen_width, screen_height, camera_indices=(0, 1)):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.mouse_x = screen_width // 2
        self.mouse_y = screen_height // 2
        self.smooth_x = float(self.mouse_x)
        self.smooth_y = float(self.mouse_y)
        self.smoothing = 0.45
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False, max_num_hands=1, model_complexity=0,
            min_detection_confidence=0.6, min_tracking_confidence=0.6
        )
        self.cap = None
        for index in camera_indices:
            candidate = cv2.VideoCapture(index, cv2.CAP_DSHOW)
            if candidate.isOpened():
                self.cap = candidate
                break
            candidate.release()
        if self.cap is None:
            self.hands.close()
            raise RuntimeError("Cannot open camera. Close apps using the webcam.")
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    def update(self):
        success, frame = self.cap.read()
        if not success:
            return False, (int(self.smooth_x), int(self.smooth_y)), False
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        pinching = False

        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            index_tip, thumb_tip = hand.landmark[8], hand.landmark[4]
            self.mouse_x = int(index_tip.x * self.screen_width)
            self.mouse_y = int(index_tip.y * self.screen_height)
            distance = ((index_tip.x - thumb_tip.x) ** 2
                        + (index_tip.y - thumb_tip.y) ** 2) ** 0.5
            pinching = distance < 0.055

        self.smooth_x += (self.mouse_x - self.smooth_x) * self.smoothing
        self.smooth_y += (self.mouse_y - self.smooth_y) * self.smoothing
        return True, (int(self.smooth_x), int(self.smooth_y)), pinching

    def release(self):
        if self.cap is not None:
            self.cap.release()
        self.hands.close()
