import math
import random
import cv2

class Particle:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.reset(random_position=True)

    def reset(self, random_position=False):
        if random_position:
            self.x = random.uniform(0, self.width - 1)
            self.y = random.uniform(0, self.height - 1)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-1.5, 1.5)
        self.radius = random.randint(2, 4)
        self.life = random.randint(90, 180)

    def follow(self, tx, ty):
        dx, dy = tx - self.x, ty - self.y
        distance = math.hypot(dx, dy)
        if distance > 1:
            self.vx += (dx / distance) * 0.25
            self.vy += (dy / distance) * 0.25

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.94
        self.vy *= 0.94
        self.life -= 1
        if (self.life <= 0 or self.x < 0 or self.x >= self.width
                or self.y < 0 or self.y >= self.height):
            self.reset(random_position=True)

    def draw(self, image):
        point = (int(self.x), int(self.y))
        cv2.circle(image, point, self.radius + 3, (120, 0, 180), -1, cv2.LINE_AA)
        cv2.circle(image, point, self.radius, (255, 255, 255), -1, cv2.LINE_AA)
