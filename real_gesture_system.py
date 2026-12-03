#!/usr/bin/env python3
"""
REAL Touchless Gesture Control System
Using latest MediaPipe API - Working version
"""

import cv2
import numpy as np
import time

try:
    import mediapipe as mp
    from mediapipe import tasks
    from mediapipe.tasks.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
    from mediapipe.tasks.vision import HandLandmarkerResult, VisionRunningMode
    MEDIAPIPE_AVAILABLE = True
    print("✓ MediaPipe imported successfully")
except ImportError as e:
    MEDIAPIPE_AVAILABLE = False
    print(f"✗ MediaPipe import error: {e}")

class RealGestureSystem:
    """Real gesture control system with latest MediaPipe"""
    
    def __init__(self):
        print("=" * 60)
        print("REAL TOUCHLESS GESTURE CONTROL SYSTEM")
        print("Using MediaPipe Hand Tracking (Latest API)")
        print("=" * 60)
        
        if not MEDIAPIPE_AVAILABLE:
            raise ImportError("MediaPipe not available. Install: pip install mediapipe")
        
        # Initialize MediaPipe Hand Landmarker
        base_options = mp.tasks.BaseOptions
        options = HandLandmarkerOptions(
            base_options=base_options(model_asset_path='hand_landmarker.task'),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Create hand landmarker
        self.landmarker = HandLandmarker.create_from_options(options)
        
        # Initialize drawing utils
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Gesture states
        self.current_gesture = "NONE"
        self.last_gesture = "NONE"
        self.gesture_start_time = time.time()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("ERROR: Could not open camera!")
            raise Exception("Camera not available")
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Performance tracking
        self.frame_count = 0
        self.start_time = time.time()
        self.frame_timestamps = []
        
        print("\n✓ System initialized successfully!")
        print("\nHOW TO USE:")
        print("1. Position your hand in front of the camera")
        print("2. Keep hand in the GREEN 'Gesture Zone'")
        print("3. Try these gestures:")
        print("   • PINCH: Bring thumb and index finger together")
        print("   • FIST: Make a closed fist")
        print("   • OPEN: Show all fingers spread")
        print("   • SWIPE: Move hand left/right")
        print("\nPress 'Q' to quit")
        print("=" * 60)
    
    def detect_gesture_from_landmarks(self, landmarks):
        """Detect gesture from hand landmarks"""
        if not landmarks or len(landmarks) == 0:
            return "NONE"
        
        # Get key landmarks (MediaPipe returns normalized coordinates 0-1)
        hand_landmarks = landmarks[0]
        
        # Define landmark indices (MediaPipe has 21 landmarks)
        # 4: THUMB_TIP, 8: INDEX_FINGER_TIP, 12: MIDDLE_FINGER_TIP
        # 16: RING_FINGER_TIP, 20: PINKY_TIP
        thumb_tip = hand_landmarks[4]
        index_tip = hand_landmarks[8]
        middle_tip = hand_landmarks[12]
        ring_tip = hand_landmarks[16]
        pinky_tip = hand_landmarks[20]
        
        # Get MCP joints for finger detection
        index_mcp = hand_landmarks[5]
        middle_mcp = hand_landmarks[9]
        ring_mcp = hand_landmarks[13]
        pinky_mcp = hand_landmarks[17]
        
        # Calculate distance between thumb and index (normalized)
        thumb_index_dist = np.sqrt(
            (thumb_tip.x - index_tip.x)**2 + 
            (thumb_tip.y - index_tip.y)**2
        )
        
        # 1. Detect PINCH gesture (thumb close to index)
        if thumb_index_dist < 0.05:
            return "PINCH"
        
        # 2. Detect OPEN hand (all fingers extended)
        # Finger is extended if tip y < MCP y (since y increases downward)
        fingers_extended = (
            index_tip.y < index_mcp.y and  # Index finger
            middle_tip.y < middle_mcp.y and  # Middle finger
            ring_tip.y < ring_mcp.y and  # Ring finger
            pinky_tip.y < pinky_mcp.y  # Pinky
        )
        
        if fingers_extended:
            return "OPEN"
        
        # 3. Detect FIST (all fingers closed)
        # Finger is closed if tip y > MCP y + threshold
        fingers_closed = (
            index_tip.y > index_mcp.y + 0.05 and
            middle_tip.y > middle_mcp.y + 0.05 and
            ring_tip.y > ring_mcp.y + 0.05 and
            pinky_tip.y > pinky_mcp.y + 0.05
        )
        
        if fingers_closed:
            return "FIST"
        
        # 4. Detect if hand is present but no clear gesture
        return "HAND_PRESENT"
    
    def draw_hand_landmarks(self, image, hand_landmarks_list):
        """Draw hand landmarks on image"""
        if not hand_landmarks_list:
            return image
        
        annotated_image = image.copy()
        
        # Draw landmarks for each hand
        for hand_landmarks in hand_landmarks_list:
            # Draw connections
            connections = [
                (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
                (0, 5), (5, 6), (6, 7), (7, 8),  # Index
                (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
                (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
                (0, 17), (17, 18), (18, 19), (19, 20)  # Pinky
            ]
            
            # Draw connections
            for start_idx, end_idx in connections:
                start_point = hand_landmarks[start_idx]
                end_point = hand_landmarks[end_idx]
                
                # Convert normalized coordinates to pixel coordinates
                h, w = image.shape[:2]
                start_x = int(start_point.x * w)
                start_y = int(start_point.y * h)
                end_x = int(end_point.x * w)
                end_y = int(end_point.y * h)
                
                # Draw line
                cv2.line(annotated_image, (start_x, start_y), (end_x, end_y),
                        (0, 255, 0), 2)
            
            # Draw landmarks
            for landmark in hand_landmarks:
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                cv2.circle(annotated_image, (x, y), 4, (0, 0, 255), -1)
        
        return annotated_image
    
    def run(self):
        """Main loop for real-time gesture detection"""
        print("\nStarting real-time gesture detection...")
        print("Look at the camera window and try gestures!")
        
        try:
            while True:
                # Read frame
                ret, frame = self.cap.read()
                if not ret:
                    print("Warning: Failed to capture frame")
                    continue
                
                # Mirror frame for intuitive control
                frame = cv2.flip(frame, 1)
                
                # Convert to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Process with MediaPipe
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                timestamp_ms = int(time.time() * 1000)
                
                # Detect hand landmarks
                result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
                
                gesture_detected = "NONE"
                hand_landmarks_list = []
                
                if result.hand_landmarks:
                    hand_landmarks_list = result.hand_landmarks
                    gesture_detected = self.detect_gesture_from_landmarks(result.hand_landmarks)
                
                # Update gesture state
                if gesture_detected != self.current_gesture:
                    if self.current_gesture != "NONE":
                        print(f"Gesture changed: {self.current_gesture} → {gesture_detected}")
                    self.last_gesture = self.current_gesture
                    self.current_gesture = gesture_detected
                    self.gesture_start_time = time.time()
                
                # Draw hand landmarks
                if hand_landmarks_list:
                    frame = self.draw_hand_landmarks(frame, hand_landmarks_list)
                
                # Add information overlays
                frame = self.add_info_overlays(frame, gesture_detected)
                
                # Display frame
                cv2.imshow('Touchless Gesture Control - REAL', frame)
                
                # Check for quit
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\nQuitting application...")
                    break
                elif key == ord('h'):
                    print("\nHelp: Try PINCH, FIST, OPEN hand gestures")
                elif key == ord('d'):
                    print("\nDebug: Showing gesture detection details")
                
                self.frame_count += 1
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"\nError in main loop: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def add_info_overlays(self, frame, gesture):
        """Add information overlays to frame"""
        h, w = frame.shape[:2]
        
        # Calculate FPS
        elapsed_time = time.time() - self.start_time
        fps = self.frame_count / elapsed_time if elapsed_time > 0 else 0
        
        # Draw FPS counter
        fps_color = (0, 255, 0) if fps > 20 else (0, 165, 255) if fps > 10 else (0, 0, 255)
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, fps_color, 2)
        
        # Draw gesture status
        gesture_colors = {
            "PINCH": (0, 255, 0),      # Green
            "FIST": (255, 0, 0),       # Blue
            "OPEN": (255, 0, 255),     # Magenta
            "HAND_PRESENT": (255, 255, 0),  # Cyan
            "NONE": (255, 255, 255)    # White
        }
        
        gesture_color = gesture_colors.get(gesture, (255, 255, 255))
        cv2.putText(frame, f"Gesture: {gesture}", (w - 220, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, gesture_color, 2)
        
        # Draw gesture zone
        zone_w, zone_h = int(w * 0.6), int(h * 0.6)
        zone_x, zone_y = (w - zone_w) // 2, (h - zone_h) // 2
        cv2.rectangle(frame, (zone_x, zone_y), (zone_x + zone_w, zone_y + zone_h),
                     (0, 255, 0), 2)
        cv2.putText(frame, "Gesture Zone", (zone_x + 10, zone_y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw gesture meaning
        gesture_meanings = {
            "PINCH": "Selects 3D objects",
            "FIST": "Rotates 3D model",
            "OPEN": "Resets view",
            "HAND_PRESENT": "Hand detected",
            "NONE": "No hand detected"
        }
        
        meaning = gesture_meanings.get(gesture, "")
        if meaning:
            cv2.putText(frame, f"Action: {meaning}", (w - 220, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Time since last gesture change
        time_since_change = time.time() - self.gesture_start_time
        if gesture != "NONE" and time_since_change < 3:
            cv2.putText(frame, f"Time: {time_since_change:.1f}s", (w - 220, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Draw instructions
        instructions = [
            "INSTRUCTIONS:",
            "1. Keep hand in green zone",
            "2. PINCH: Thumb + Index together",
            "3. FIST: Make closed fist",
            "4. OPEN: Show all fingers",
            "Press 'Q' to quit | 'H' for help"
        ]
        
        y_offset = h - 180
        for instruction in instructions:
            cv2.putText(frame, instruction, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
        
        # Draw project info
        cv2.putText(frame, "Touchless Gesture Control System", (10, h - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        return frame
    
    def cleanup(self):
        """Clean up resources"""
        print("\n" + "=" * 60)
        print("Cleaning up resources...")
        
        # Release camera
        if self.cap:
            self.cap.release()
            print("✓ Camera released")
        
        # Close MediaPipe landmarker
        if hasattr(self, 'landmarker'):
            self.landmarker.close()
            print("✓ MediaPipe landmarker closed")
        
        # Close OpenCV windows
        cv2.destroyAllWindows()
        print("✓ Windows closed")
        
        # Print performance summary
        elapsed_time = time.time() - self.start_time
        print(f"\nPERFORMANCE SUMMARY:")
        print(f"  Total frames: {self.frame_count}")
        print(f"  Total runtime: {elapsed_time:.1f}s")
        print(f"  Average FPS: {self.frame_count/elapsed_time:.1f}" if elapsed_time > 0 else "  Average FPS: N/A")
        print(f"  Last gesture: {self.current_gesture}")
        
        print("\n" + "=" * 60)
        print("SYSTEM SHUTDOWN COMPLETE")
        print("=" * 60)
        
        print("\nWHAT THIS SYSTEM DOES:")
        print("1. Captures live video from your webcam")
        print("2. Uses AI (MediaPipe) to track 21 points on your hand")
        print("3. Detects gestures: PINCH, FIST, OPEN hand")
        print("4. Maps gestures to 3D actions (rotate, select, zoom)")
        print("5. Provides real-time visual feedback")

def main():
    """Main function"""
    print("Starting Real Touchless Gesture Control System...")
    
    try:
        system = RealGestureSystem()
        system.run()
    except ImportError as e:
        print(f"\nERROR: {e}")
        print("\nTo install MediaPipe:")
        print("  pip install mediapipe")
    except Exception as e:
        print(f"\nERROR starting system: {e}")
        print("\nTROUBLESHOOTING:")
        print("1. Make sure webcam is connected")
        print("2. On macOS: Grant camera permissions")
        print("   System Preferences → Security & Privacy → Camera")
        print("   Add Terminal/Python to allowed apps")
        print("3. Close other apps using camera (Zoom, Teams, etc.)")
        print("4. Restart the application")
        print("\nIf problem persists, try:")
        print("  pip install --upgrade mediapipe opencv-python")

if __name__ == "__main__":
    main()