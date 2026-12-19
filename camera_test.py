import cv2

def main():
    cap = None
    for index in (0, 1):
        candidate = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        if candidate.isOpened():
            cap = candidate
            break
        candidate.release()

    if cap is None:
        print("Camera failed. Close other apps using the webcam and try again.")
        return

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Camera frame could not be read.")
                break
            cv2.imshow("Camera Test - Press ESC to close", cv2.flip(frame, 1))
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
