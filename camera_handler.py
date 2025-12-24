import cv2

class CameraHandler:
    def __init__(self):
        # State variables
        self.current_frame = None
        self.camera_running = False
        self.cap = None

    # Start camera service    
    def start(self):
        if self.camera_running:
            return

        # Configure camera here
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap = None
            return 

        self.camera_running = True

    # Stop camera service
    def stop(self):
        if not self.camera_running:
            return
            
        self.camera_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None

    # Get current frame from camera
    def get_frame(self):
        if not self.camera_running or self.cap is None:
            return None

        ret, frame = self.cap.read()

        if ret:
            return frame
        else:
            return None