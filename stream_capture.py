import cv2, threading, queue, time


class StreamCapture:
    def __init__(self, source, fps=5):
        self.source = source
        self.fps = fps
        self.interval = 1.0 / fps
        self.queue = queue.Queue(maxsize=10)
        self.cap = None
        self.running = False
        self.thread = None

    def start(self):
        self.cap = cv2.VideoCapture(self.source)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open: {self.source}")
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop)
        self.thread.daemon = True
        self.thread.start()
        print(f"Capture started at {self.fps} fps")

    def _capture_loop(self):
        while self.running:
            t_start = time.time()
            ret, frame = self.cap.read()
            if ret:
                if self.queue.full():
                    self.queue.get_nowait()
                self.queue.put(frame)
            elapsed = time.time() - t_start
            sleep_time = self.interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    def read(self):
        try:
            return self.queue.get(timeout=2.0)
        except queue.Empty:
            return None

    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
        print("Capture stopped")


if __name__ == "__main__":
    SOURCE = "rtsp://localhost:8554/stream"
    stream = StreamCapture(source=SOURCE, fps=5)
    stream.start()
    try:
        while True:
            frame = stream.read()
            if frame is None:
                print("No frame received")
                continue
            h, w = frame.shape[:2]
            print(f"Got frame: {w}x{h} | queue size: {stream.queue.qsize()}")
    except KeyboardInterrupt:
        stream.stop()