import cv2, time

RTSP_URL = "rtsp://localhost:8554/stream"
cap = cv2.VideoCapture(RTSP_URL)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

if not cap.isOpened():
    print("Cannot open RTSP stream")
    exit()

print("RTSP stream opened!")
frame_count = 0
while True:
    ret, frame = cap.read()
    if not ret:
        print("Stream ended or failed")
        break
    frame_count += 1
    print(f"Frame {frame_count}: {frame.shape}")
    time.sleep(0.2)

cap.release()
