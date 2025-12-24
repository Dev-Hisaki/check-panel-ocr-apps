import tkinter as tk
import cv2
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk
from camera_handler import CameraHandler
from ocr_processor import OcrProcessor
from styles import Styles
from counter_handler import CounterHandler

# === UI Configuration ===
WINDOW_TITLE = "HAENG SUNG OCR APPS"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

class OcrApp:
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.attributes('-fullscreen', True)
        self.pages = 0
        
        # Apply styles
        Styles.apply_styles()

        # Create instances
        self.camera = CameraHandler()
        self.ocr = OcrProcessor()
        self.counter = CounterHandler()

        # === Main Frame ===
        # Parent
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Control Panel
        control_panel_frame = ttk.Frame(main_frame)
        control_panel_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 5))

        # Camera View
        self.camera_frame = ttk.Frame(main_frame, width=600)
        self.camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Preview and Log
        self.right_frame = ttk.Frame(main_frame)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 5))

        # === Control Panel Content ===
        # Control panel label
        control_panel_frame_label = ttk.Label(control_panel_frame, text="PT. Haeng Sung\nVA Inspection", anchor=tk.CENTER, justify=tk.CENTER)
        control_panel_frame_label.pack(padx=(5, 0), pady=(5, 0))

        # idk what is this thing
        idk_counter_label = ttk.Label(control_panel_frame, text="0000", anchor='e', justify=tk.RIGHT, background="#0F0F0F", foreground='#FF44D0')
        idk_counter_label.pack(fill=tk.X, pady=(5, 0))

        # Home button
        home_button = ttk.Button(control_panel_frame, text='HOME', command=lambda : self.move_to(0))
        home_button.pack(fill=tk.X, pady=(5, 0))

        # Setup button
        setup_button = ttk.Button(control_panel_frame, text='SETUP', command=lambda : self.move_to(1))
        setup_button.pack(fill=tk.X, pady=(5, 0))

        # Exit button
        exit_button = ttk.Button(control_panel_frame, text='EXIT', command=self.quit_apps)
        exit_button.pack(fill=tk.X, pady=(5, 0))

        # Counter Label
        counter_label = ttk.Label(control_panel_frame, text="Counter", anchor='w', foreground="white", justify=tk.LEFT)
        counter_label.pack(fill=tk.X, pady=(5, 0))

        # Counter Value
        self.counter_label_content = ttk.Label(control_panel_frame, text=self.counter.get_value('counter'), anchor=tk.CENTER, background="#67A5D0", foreground="white")
        self.counter_label_content.pack(fill=tk.X)

        # OK Label
        ok_label = ttk.Label(control_panel_frame, text="OK", anchor='w', foreground="white", justify=tk.LEFT)
        ok_label.pack(fill=tk.X, pady=(5, 0))

        # OK Value
        self.ok_label_content = ttk.Label(control_panel_frame, text=self.counter.get_value('ok'), anchor=tk.CENTER, background="#6AB071", foreground="white")
        self.ok_label_content.pack(fill=tk.X)

        # NG Label
        ng_label = ttk.Label(control_panel_frame, text="NG", anchor='w', foreground="white", justify=tk.LEFT)
        ng_label.pack(fill=tk.X, pady=(5, 0))

        # NG Value
        self.ng_label_content = ttk.Label(control_panel_frame, text=self.counter.get_value('ng'), anchor='s', background="#C95F5C", foreground="white")
        self.ng_label_content.pack(fill=tk.X)

        # === Camera View Content ===
        # Camera lable
        camera_label = ttk.Label(self.camera_frame, text="Camera Feed", anchor=tk.CENTER)
        camera_label.pack(pady=5)
        
        # Camera view
        self.camera_view = tk.Label(self.camera_frame, bg="grey")
        self.camera_view.pack(fill=tk.BOTH, expand=True)

        # Camera control panel
        camera_control_frame = ttk.Frame(self.camera_frame)
        camera_control_frame.pack(fill=tk.X, pady=5)
        
        self.start_button = ttk.Button(camera_control_frame, text="Start Camera", command=self.start_camera)
        self.start_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        
        self.stop_button = ttk.Button(camera_control_frame, text="Stop Camera", command=self.stop_camera, state=tk.DISABLED)
        self.stop_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(2, 0))

        self.scan_button = ttk.Button(self.camera_frame, text="Scan", command=self.scan_image, state=tk.DISABLED)
        self.scan_button.pack(fill=tk.X, pady=(5, 5))

        # === Right Frame Content ===
        preview_frame = ttk.Frame(self.right_frame)
        preview_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 5))

        preview_label = ttk.Label(preview_frame, text="Preview Image", anchor=tk.CENTER)
        preview_label.pack(pady=5)
        
        self.preview_view = tk.Label(preview_frame, bg="black")
        self.preview_view.pack(fill=tk.BOTH, expand=True)

        log_frame = ttk.Frame(self.right_frame, height=350)
        log_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=(0, 5))

        log_label = ttk.Label(log_frame, text="Log", anchor=tk.CENTER)
        log_label.pack(pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    # Start camera service
    def start_camera(self):
        self.camera.start()
        self.add_log_entry("Camera Started.")

        # Change button states
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.scan_button.config(state=tk.NORMAL)

        # Loop camera feed update
        self.update_camera_feed()

    # Stop camera service
    def stop_camera(self):
        self.camera.stop()
        if not self.camera.camera_running:
            self.add_log_entry("Camera Stopped.")

        # Clean up camera view
        self.camera_view.config(image='', bg='grey')

        # Change button states
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.scan_button.config(state=tk.DISABLED)

    # Close Application
    def quit_apps(self):
        if self.camera.camera_running:
            self.camera.stop()
        self.root.destroy()        

    # Loop to update camera feed
    def update_camera_feed(self):
        # Get frame from camera
        frame = self.camera.get_frame()

        # Display frame in camera view
        if frame is not None:
            self.current_frame = frame.copy()
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            
            w, h = self.camera_view.winfo_width(), self.camera_view.winfo_height()
            if w > 1 and h > 1:
                img.thumbnail((w, h))
            
            imgtk = ImageTk.PhotoImage(image=img)
            self.camera_view.imgtk = imgtk
            self.camera_view.config(image=imgtk)
            # self.add_log_entry('Camera Size: {}x{} | Image Size: {}x{}'.format(self.camera_view.winfo_screenwidth(), self.camera_view.winfo_height(), w, h))

        # Schedule next update
        if self.camera.camera_running:
            self.root.after(10, self.update_camera_feed)

    # Take snapshot and perform OCR
    def scan_image(self):
        if self.current_frame is None:
            self.add_log_entry("No frame available to scan.")
            return
        self.add_log_entry("Scanning...")
    
        # Get preview image and log data from OCR processor
        preview_image, log_data = self.ocr.process_image(self.current_frame)

        # Update preview image and log entries
        self.update_preview_image(preview_image)
        for line in log_data:
            self.add_log_entry(line)
            # Update the counter
            self.update_counter()

    # Update preview
    def update_preview_image(self, cv2_image):
        frame_rgb = cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        
        w, h = self.preview_view.winfo_width(), self.preview_view.winfo_height()
        if w > 1 and h > 1:
            img.thumbnail((w, h))

        imgtk = ImageTk.PhotoImage(image=img)
        self.preview_view.imgtk = imgtk
        self.preview_view.config(image=imgtk)

    # Logging
    def add_log_entry(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    # Navigation
    def move_to(self, page):
        """
        Pages (0: Home, 1: Setup)
        """
        if self.pages == page:
            return
        
        # Stop camera service if it is running
        if self.camera.camera_running:
            messagebox.showerror(title='WARNING', message='CAMERA IS RUNNING...\nStop camera view before proceed')
            return
        
        self.pages = page

        if self.pages == 0:
            self.camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
            self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 5))

        if self.pages == 1:
            self.camera_frame.pack_forget()
            self.right_frame.pack_forget()

    # OK product
    def show_ok(self):
        """
        Display ok status at screen
        """
        print("OK")
        pass

    # NG Product
    def show_ng(self):
        """
        Display NG status at screen
        """
        print("NG")
        pass

    # Update counter display
    def update_counter(self):
        self.counter_label_content['text'] = str(self.counter.get_value('counter'))
        self.ok_label_content['text'] = str(self.counter.get_value('ok'))
        self.ng_label_content['text'] = str(self.counter.get_value('ng'))

# === Main Application Entry Point ===
if __name__ == "__main__":
    root = tk.Tk()
    app = OcrApp(root)
    root.mainloop()