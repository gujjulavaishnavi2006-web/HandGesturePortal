import cv2
import math
import random

class Lightning:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.cx = width // 2
        self.cy = height // 2
        self.timer = 0

    def update(self, x=None, y=None):
        if x is not None:
            self.cx = int(x)
        if y is not None:
            self.cy = int(y)
        self.timer += 1

    def draw(self, image):
        if self.timer % 3 != 0:
            return

        height, width = image.shape[:2]
        for _ in range(random.randint(2, 4)):
            angle = random.uniform(0, 2 * math.pi)
            length = random.randint(45, 95)
            x, y = float(self.cx), float(self.cy)
            points = [(int(x), int(y))]
            segments = random.randint(5, 8)

            for _ in range(segments):
                step = length / segments
                x += math.cos(angle) * step + random.randint(-9, 9)
                y += math.sin(angle) * step + random.randint(-9, 9)
                points.append((int(x), int(y)))

            for start, end in zip(points, points[1:]):
                if (0 <= start[0] < width and 0 <= start[1] < height
                        and 0 <= end[0] < width and 0 <= end[1] < height):
                    cv2.line(image, start, end, (180, 0, 255), 5, cv2.LINE_AA)
                    cv2.line(image, start, end, (255, 255, 255), 2, cv2.LINE_AA)
