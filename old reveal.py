
from pathlib import Path
import ctypes
import cv2
import mediapipe as mp
import numpy as np

from particles import Particle
from lightning import Lightning

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"

IMAGE1_PATH = IMAGE_DIR / "image1.jpg"
IMAGE2_PATH = IMAGE_DIR / "image2.jpg"

def get_screen_size():
    try:
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    except (AttributeError, OSError):
        return 1280, 720

def load_image(path):
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"Could not load: {path}")
    return image

def distance(a, b):
    return float(np.hypot(a.x - b.x, a.y - b.y))

def is_open_palm(hand):
    """
    Detect an open palm using finger extension.
    Works independently of whether the hand is tilted.
    """

    wrist = hand.landmark[0]

    # Four fingers: index, middle, ring and pinky
    fingers = [
        (8, 6),
        (12, 10),
        (16, 14),
        (20, 18)
    ]

    extended = 0

    for tip_id, pip_id in fingers:
        tip_distance = distance(wrist, hand.landmark[tip_id])
        pip_distance = distance(wrist, hand.landmark[pip_id])

        if tip_distance > pip_distance * 1.12:
            extended += 1

    # Thumb must be extended away from the index finger
    thumb_tip = hand.landmark[4]
    thumb_ip = hand.landmark[3]
    index_mcp = hand.landmark[5]

    thumb_extended = (
        distance(thumb_tip, index_mcp)
        > distance(thumb_ip, index_mcp) * 1.10
    )

    return extended >= 4 and thumb_extended

def create_hand_mask(hand, screen_w, screen_h):
    """
    Build a hand-shaped reveal mask using all 21 hand landmarks.
    """

    points = []

    for landmark in hand.landmark:
        x = int(landmark.x * screen_w)
        y = int(landmark.y * screen_h)

        x = np.clip(x, 0, screen_w - 1)
        y = np.clip(y, 0, screen_h - 1)

        points.append([x, y])

    points = np.array(points, dtype=np.int32)

    # Convex hull creates a filled hand silhouette
    hull = cv2.convexHull(points)

    mask = np.zeros((screen_h, screen_w), dtype=np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)

    # Smooth the reveal edges
    soft_mask = cv2.GaussianBlur(mask, (17, 17), 0)

    center = np.mean(points, axis=0).astype(int)

    return mask, soft_mask, hull, tuple(center)

def main():

    screen_w, screen_h = get_screen_size()

    try:
        image1 = load_image(IMAGE1_PATH)
        image2 = load_image(IMAGE2_PATH)

    except FileNotFoundError as exc:
        print(exc)
        print("Please add image1.jpg and image2.jpg inside the images folder.")
        return

    image1 = cv2.resize(
        image1, (screen_w, screen_h),
        interpolation=cv2.INTER_AREA
    )

    image2 = cv2.resize(
        image2, (screen_w, screen_h),
        interpolation=cv2.INTER_AREA
    )

    mp_hands = mp.solutions.hands

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    )

    cap = None

    for camera_index in (0, 1):
        candidate = cv2.VideoCapture(
            camera_index, cv2.CAP_DSHOW
        )

        if candidate.isOpened():
            cap = candidate
            break

        candidate.release()

    if cap is None:
        hands.close()
        print("Cannot open camera.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    window_name = "Demon Slayer - Open Palm Reveal"

    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    cv2.setWindowProperty(
        window_name,
        cv2.WND_PROP_FULLSCREEN,
        cv2.WINDOW_FULLSCREEN
    )

    particles = [
        Particle(screen_w, screen_h)
        for _ in range(90)
    ]

    lightning = Lightning(screen_w, screen_h)

    smoothing = 0.30
    smooth_center = None

    try:

        while True:

            success, camera_frame = cap.read()

            if not success:
                print("Camera frame could not be read.")
                break

            camera_frame = cv2.flip(camera_frame, 1)

            rgb = cv2.cvtColor(
                camera_frame,
                cv2.COLOR_BGR2RGB
            )

            results = hands.process(rgb)

            output = image1.copy()

            palm_open = False

            if results.multi_hand_landmarks:

                hand = results.multi_hand_landmarks[0]

                palm_open = is_open_palm(hand)

                if palm_open:

                    mask, soft_mask, hull, center = create_hand_mask(
                        hand, screen_w, screen_h
                    )

                    # Smooth the hand position
                    if smooth_center is None:
                        smooth_center = np.array(center, dtype=float)
                    else:
                        smooth_center += (
                            np.array(center, dtype=float)
                            - smooth_center
                        ) * smoothing

                    center = tuple(smooth_center.astype(int))

                    # Reveal second image only inside hand silhouette
                    alpha = soft_mask.astype(np.float32) / 255.0
                    alpha = alpha[:, :, np.newaxis]

                    output = (
                        image2.astype(np.float32) * alpha
                        + image1.astype(np.float32) * (1.0 - alpha)
                    ).astype(np.uint8)

                    # Purple glowing hand outline
                    cv2.polylines(
                        output,
                        [hull],
                        True,
                        (255, 50, 220),
                        12,
                        cv2.LINE_AA
                    )

                    cv2.polylines(
                        output,
                        [hull],
                        True,
                        (255, 220, 255),
                        3,
                        cv2.LINE_AA
                    )

                    # Follow the open palm with particles
                    for particle in particles:
                        particle.follow(center[0], center[1])

                    lightning.update(center[0], center[1])
                    lightning.draw(output)

                else:
                    smooth_center = None

            else:
                smooth_center = None

            # Update and draw particles
            for particle in particles:
                particle.update()
                particle.draw(output)

            # Instructions
            if palm_open:
                status = "OPEN PALM: IMAGE REVEALED"
                status_color = (180, 255, 180)
            else:
                status = "OPEN YOUR PALM TO REVEAL"
                status_color = (255, 255, 255)

            cv2.putText(
                output,
                status,
                (24, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                status_color,
                2,
                cv2.LINE_AA
            )

            cv2.putText(
                output,
                "Press ESC to exit",
                (24, screen_h - 24),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                1,
                cv2.LINE_AA
            )

            cv2.imshow(window_name, output)

            if cv2.waitKey(1) & 0xFF == 27:
                break

    except KeyboardInterrupt:
        pass

    finally:
        cap.release()
        hands.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()