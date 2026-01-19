🚗 Gesture-Controlled Car Navigation System
Control your car/game using head tilts and hand gestures! No keyboard or mouse needed.

🎯 What It Does
Tilt your head left/right → Steer left/right
Open your hand → Move forward
Close your fist → Move backward
🚀 Quick Start
1. Install Dependencies
pip install -r requirements.txt
2. Run the Program
python main.py
3. Test It
Open Notepad
Make gestures in front of your webcam
Watch the keys (W/A/S/D) being pressed!
📋 Requirements
opencv-python>=4.5.0
mediapipe>=0.10.0
numpy>=1.23.5,<2.0.0
pyautogui>=0.9.54
🎮 Controls
Gesture	Key	Action
Head Left	A	Steer Left
Head Right	D	Steer Right
Hand Open	W	Forward
Hand Closed	S	Backward
Press Q	-	Quit
🛠️ Tech Stack
Python 3.10+
OpenCV (video processing)
MediaPipe (gesture detection)
PyAutoGUI (keyboard control)
🐛 Troubleshooting
Camera not working?

python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
NumPy error?

pip install "numpy>=1.23.5,<2.0.0" --force-reinstall
