from pathlib import Path
import cv2

image_path = Path(__file__).resolve().parent / "images" / "image1.jpg"
image = cv2.imread(str(image_path))

if image is None:
    print(f"Image not found: {image_path}")
else:
    cv2.imshow("Demon Slayer - Image 1 (press any key to close)", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
