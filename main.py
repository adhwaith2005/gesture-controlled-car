import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import time

class GestureCarControl:
    def __init__(self):
        # Initialize MediaPipe
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize face mesh and hands
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.hands = self.mp_hands.Hands(
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
            max_num_hands=1
        )
        
        # Control states
        self.steering = "CENTER"
        self.movement = "STOP"
        self.prev_steering = "CENTER"
        self.prev_movement = "STOP"
        
        # Calibration values
        self.tilt_threshold = 0.02
        
        # PyAutoGUI settings
        pyautogui.PAUSE = 0.01  # Minimal delay for responsiveness
        
    def calculate_head_tilt(self, face_landmarks, frame_width):
        """Calculate head tilt from facial landmarks"""
        # Get key landmarks for tilt calculation
        # Left eye outer corner (33) and right eye outer corner (263)
        left_eye = face_landmarks.landmark[33]
        right_eye = face_landmarks.landmark[263]
        
        # Calculate tilt ratio
        tilt = (left_eye.y - right_eye.y)
        
        if tilt > self.tilt_threshold:
            return "LEFT"
        elif tilt < -self.tilt_threshold:
            return "RIGHT"
        else:
            return "CENTER"
    
    def detect_hand_gesture(self, hand_landmarks):
        """Detect if hand is open or closed"""
        # Get fingertip and base landmarks
        fingertips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
        finger_bases = [6, 10, 14, 18]
        
        # Count extended fingers
        extended_count = 0
        
        for tip, base in zip(fingertips, finger_bases):
            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[base].y:
                extended_count += 1
        
        # Thumb check (different axis)
        if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
            extended_count += 1
        
        # Open hand (3+ fingers extended) = Forward
        # Closed hand (0-2 fingers) = Reverse
        if extended_count >= 3:
            return "FORWARD"
        else:
            return "REVERSE"
    
    def apply_controls(self):
        """Apply keyboard controls based on detected gestures"""
        # Release previous keys if state changed
        if self.prev_movement == "FORWARD" and self.movement != "FORWARD":
            pyautogui.keyUp('w')
        if self.prev_movement == "REVERSE" and self.movement != "REVERSE":
            pyautogui.keyUp('s')
        if self.prev_steering == "LEFT" and self.steering != "LEFT":
            pyautogui.keyUp('a')
        if self.prev_steering == "RIGHT" and self.steering != "RIGHT":
            pyautogui.keyUp('d')
        
        # Apply movement (forward/reverse)
        if self.movement == "FORWARD" and self.prev_movement != "FORWARD":
            pyautogui.keyDown('w')
        elif self.movement == "REVERSE" and self.prev_movement != "REVERSE":
            pyautogui.keyDown('s')
        
        # Apply steering
        if self.steering == "LEFT" and self.prev_steering != "LEFT":
            pyautogui.keyDown('a')
        elif self.steering == "RIGHT" and self.prev_steering != "RIGHT":
            pyautogui.keyDown('d')
        
        # Update previous states
        self.prev_steering = self.steering
        self.prev_movement = self.movement
    
    def draw_ui(self, frame):
        """Draw control status on frame"""
        height, width = frame.shape[:2]
        
        # Semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (300, 140), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Display control states with color coding
        steering_color = (0, 255, 0) if self.steering != "CENTER" else (255, 255, 255)
        movement_color = (0, 255, 0) if self.movement != "STOP" else (255, 255, 255)
        
        cv2.putText(frame, f"Steering: {self.steering}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, steering_color, 2)
        cv2.putText(frame, f"Movement: {self.movement}", (20, 75),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, movement_color, 2)
        cv2.putText(frame, "Press 'Q' to quit", (20, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Instructions
        cv2.putText(frame, "Tilt head L/R | Open/Close hand", (20, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)
        
        # Steering indicator
        center_x = width // 2
        cv2.circle(frame, (center_x, height - 50), 40, (50, 50, 50), -1)
        
        if self.steering == "LEFT":
            cv2.circle(frame, (center_x - 60, height - 50), 30, (0, 255, 0), -1)
            cv2.putText(frame, "L", (center_x - 68, height - 43),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        elif self.steering == "RIGHT":
            cv2.circle(frame, (center_x + 60, height - 50), 30, (0, 255, 0), -1)
            cv2.putText(frame, "R", (center_x + 52, height - 43),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        else:
            cv2.circle(frame, (center_x, height - 50), 30, (100, 100, 100), -1)
            cv2.putText(frame, "C", (center_x - 8, height - 43),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Movement indicator
        if self.movement == "FORWARD":
            cv2.arrowedLine(frame, (center_x, height - 50), 
                          (center_x, height - 100), (0, 255, 0), 4, tipLength=0.3)
            cv2.putText(frame, "FWD", (center_x - 25, height - 110),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        elif self.movement == "REVERSE":
            cv2.arrowedLine(frame, (center_x, height - 50), 
                          (center_x, height - 5), (0, 0, 255), 4, tipLength=0.3)
            cv2.putText(frame, "REV", (center_x - 25, height + 15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        return frame
    
    def run(self):
        """Main control loop"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Error: Could not open camera!")
            print("Please check if your webcam is connected and not in use by another application.")
            return
        
        print("=" * 60)
        print("🚗 GESTURE CAR CONTROL SYSTEM")
        print("=" * 60)
        print("\n📋 Controls:")
        print("  👤 Head Tilt LEFT/RIGHT  → Steering (A/D keys)")
        print("  ✋ Hand OPEN             → Forward (W key)")
        print("  ✊ Hand CLOSED           → Reverse (S key)")
        print("\n⌨️  Keyboard Output:")
        print("  W = Forward | S = Reverse | A = Left | D = Right")
        print("\n💡 Tips:")
        print("  • Open Notepad or a game to see keyboard inputs")
        print("  • Keep face visible for steering control")
        print("  • Show hand clearly for movement control")
        print("  • Press 'Q' in the video window to quit")
        print("\n⏳ Starting in 3 seconds...")
        print("=" * 60)
        
        time.sleep(3)  # Give user time to read and switch windows
        
        fps_time = time.time()
        fps = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to grab frame")
                break
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            
            # Convert to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process face mesh
            face_results = self.face_mesh.process(rgb_frame)
            if face_results.multi_face_landmarks:
                for face_landmarks in face_results.multi_face_landmarks:
                    # Calculate head tilt
                    self.steering = self.calculate_head_tilt(face_landmarks, width)
                    
                    # Draw face mesh (subtle)
                    self.mp_drawing.draw_landmarks(
                        frame,
                        face_landmarks,
                        self.mp_face_mesh.FACEMESH_CONTOURS,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=self.mp_drawing.DrawingSpec(
                            color=(80, 110, 10), thickness=1, circle_radius=1
                        )
                    )
            else:
                self.steering = "CENTER"
            
            # Process hands
            hand_results = self.hands.process(rgb_frame)
            if hand_results.multi_hand_landmarks:
                for hand_landmarks in hand_results.multi_hand_landmarks:
                    # Detect gesture
                    self.movement = self.detect_hand_gesture(hand_landmarks)
                    
                    # Draw hand landmarks
                    self.mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                        self.mp_drawing.DrawingSpec(color=(255, 255, 255), thickness=2)
                    )
            else:
                self.movement = "STOP"
            
            # Apply controls
            self.apply_controls()
            
            # Calculate FPS
            current_time = time.time()
            fps = 1 / (current_time - fps_time)
            fps_time = current_time
            
            # Draw FPS
            cv2.putText(frame, f"FPS: {int(fps)}", (width - 120, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Draw UI
            frame = self.draw_ui(frame)
            
            # Display
            cv2.imshow('Gesture Car Control - Press Q to Quit', frame)
            
            # Exit on 'q'
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == ord('Q'):
                print("\n👋 Exiting...")
                break
        
        # Cleanup - release all keys
        print("🧹 Cleaning up...")
        try:
            pyautogui.keyUp('w')
            pyautogui.keyUp('s')
            pyautogui.keyUp('a')
            pyautogui.keyUp('d')
        except Exception as e:
            print(f"Warning: {e}")
        
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Done!")

if __name__ == "__main__":
    try:
        controller = GestureCarControl()
        controller.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()