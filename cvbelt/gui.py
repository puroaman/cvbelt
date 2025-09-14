import cv2
import tkinter as tk
from tkinter import scrolledtext, ttk
from PIL import Image, ImageTk
import platform
from opencvlib import detect_lego  # <-- import from your module


class LegoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("LEGO Detector")
        self.root.geometry("1100x650")

        # Top frame for camera & settings
        self.top_frame = tk.Frame(root)
        self.top_frame.pack(side=tk.TOP, pady=5)

        # Camera selection
        tk.Label(self.top_frame, text="Select Camera:").grid(row=0, column=0)
        self.cam_list = self.get_video_devices()
        self.cam_combo = ttk.Combobox(self.top_frame, values=[name for name, _ in self.cam_list], state="readonly", width=25)
        self.cam_combo.grid(row=0, column=1)
        if self.cam_list:
            self.cam_combo.current(0)

        # Resolution
        tk.Label(self.top_frame, text="Width:").grid(row=0, column=2)
        self.width_entry = tk.Entry(self.top_frame, width=5)
        self.width_entry.grid(row=0, column=3)
        self.width_entry.insert(0, "640")

        tk.Label(self.top_frame, text="Height:").grid(row=0, column=4)
        self.height_entry = tk.Entry(self.top_frame, width=5)
        self.height_entry.grid(row=0, column=5)
        self.height_entry.insert(0, "480")

        # FPS
        tk.Label(self.top_frame, text="FPS:").grid(row=0, column=6)
        self.fps_entry = tk.Entry(self.top_frame, width=5)
        self.fps_entry.grid(row=0, column=7)
        self.fps_entry.insert(0, "30")

        # Apply settings button
        self.set_button = tk.Button(self.top_frame, text="Apply Camera", command=self.set_camera)
        self.set_button.grid(row=0, column=8, padx=5)

        # Video display
        self.video_label = tk.Label(root)
        self.video_label.pack(side=tk.LEFT, padx=10, pady=10)

        # Output log
        self.log_text = scrolledtext.ScrolledText(root, width=50, height=35)
        self.log_text.pack(side=tk.RIGHT, padx=10, pady=10)

        # Start camera
        self.cap = None
        if self.cam_list:
            self.start_camera(self.cam_list[0][1])

        self.update_frame()

    def get_video_devices(self, max_test=5):
        system = platform.system()
        devices = []
        if system == "Linux":
            for dev in os.listdir('/dev'):
                if dev.startswith('video'):
                    index = int(dev.replace('video',''))
                    devices.append((f"Video {index}", index))
        else:  # Windows or others
            for i in range(max_test+1):
                cap = cv2.VideoCapture(i)
                if cap is not None and cap.isOpened():
                    devices.append((f"Camera {i}", i))
                    cap.release()
        return devices

    def start_camera(self, index):
        if self.cap and self.cap.isOpened():
            self.cap.release()
        self.cap = cv2.VideoCapture(index)
        self.apply_camera_settings()

    def apply_camera_settings(self):
        width = int(self.width_entry.get())
        height = int(self.height_entry.get())
        fps = int(self.fps_entry.get())
        if self.cap:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self.cap.set(cv2.CAP_PROP_FPS, fps)

    def set_camera(self):
        selected_index = self.cam_combo.current()
        if selected_index >= 0:
            _, dev_index = self.cam_list[selected_index]
            self.start_camera(dev_index)

    def update_frame(self):
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                processed, detections = detect_lego(frame)

                cv2image = cv2.cvtColor(processed, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)

                self.log_text.delete(1.0, tk.END)
                for det in detections:
                    log_line = f"Color: {det['color']}, Shape: {det['shape']}, Area: {int(det['area'])}, Angle: {int(det['angle'])}\n"
                    self.log_text.insert(tk.END, log_line)

        self.root.after(30, self.update_frame)

    def on_close(self):
        if self.cap and self.cap.isOpened():
            self.cap.release()
        self.root.destroy()
root = tk.Tk()
app = LegoApp(root)
root.protocol("WM_DELETE_WINDOW", app.on_close)
root.mainloop()
