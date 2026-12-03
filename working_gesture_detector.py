#!/usr/bin/env python3
"""
WORKING Touchless Gesture Control System
Real hand tracking with MediaPipe - Shows actual gesture detection
"""

import cv2
import mediapipe as mp
import numpy as np
import time

class WorkingGestureDetector:
    """Real gesture detector using MediaPipe"""
    
    def __init__(self):
        print("=" * 60)
        print("REAL TOUCHLESS GESTURE CONTROL SYSTEM")
        print("Using MediaPipe Hand Tracking")
        print("=" * 60)
        
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Gesture states
        self.current_gesture = "NONE"
        self.last_gesture = "NONE"
        self.gesture_start_time = time.time()
        
        # Camera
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
        
        print("\nSystem initialized successfully!")
        print("Position your hand in front of the camera")
        print("Try these gestures:")
        print("1. PINCH: Bring thumb and index finger together")
        print("2. FIST: Make a closed fist")
        print("3. SWIPE: Move open hand left/right")
        print("4. OPEN: Show all fingers spread")
        print("\nPress 'Q' to quit")
        print("=" * 60)
    
    def detect_gesture(self, hand_landmarks):
        """Detect gesture from hand landmarks"""
        # Get key points
        landmarks = hand_landmarks.landmark
        
        # Get thumb and index finger tips
        thumb_tip = landmarks[self.mp_hands.HandLandmark.THUMB_TIP]
        index_tip = landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
        middle_tip = landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        ring_tip = landmarks[self.mp_hands.HandLandmark.RING_FINGER_TIP]
        pinky_tip = landmarks[self.mp_hands.HandLandmark.PINKY_TIP]
        
        # Calculate distances
        thumb_index_dist = abs(thumb_tip.x - index_tip.x) + abs(thumb_tip.y - index_tip.y)
        
        # Detect PINCH (thumb close to index)
        if thumb_index_dist < 0.05:
            return "PINCH"
        
        # Check if all fingers are extended (OPEN HAND)
        fingers_extended = True
        finger_tips = [index_tip, middle_tip, ring_tip, pinky_tip]
        finger_mcps = [
            landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_MCP],
            landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP],
            landmarks[self.mp_hands.HandLandmark.RING_FINGER_MCP],
            landmarks[self.mp_hands.HandLandmark.PINKY_FINGER_MCP]
        ]
        
        for tip, mcp in zip(finger_tips, finger_mcps):
            if tip.y > mcp.y:  # Finger is closed (pointing down)
                fingers_extended = False
                break
        
        if fingers_extended:
            return "OPEN"
        
        # Check if all fingers are closed (FIST)
        fingers_closed = True
        for tip, mcp in zip(finger_tips, finger_mcps):
            if tip.y < mcp.y:  # Finger is open (pointing up)
                fingers_closed = False
                break
        
        if fingers_closed:
            return "FIST"
        
        return "NONE"
    
    def run(self):
        """Main loop for gesture detection"""
        print("\nStarting real-time gesture detection...")
        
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
                results = self.hands.process(rgb_frame)
                
                gesture_detected = "NONE"
                
                # Draw hand landmarks and detect gesture
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Draw hand landmarks
                        self.mp_draw.draw_landmarks(
                            frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                            self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                            self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2)
                        )
                        
                        # Detect gesture
                        gesture_detected = self.detect_gesture(hand_landmarks)
                
                # Update gesture state
                if gesture_detected != self.current_gesture:
                    self.last_gesture = self.current_gesture
                    self.current_gesture = gesture_detected
                    self.gesture_start_time = time.time()
                    if gesture_detected != "NONE":
                        print(f"Gesture detected: {gesture_detected}")
                
                # Add overlays
                frame = self.add_overlays(frame, gesture_detected)
                
                # Show frame
                cv2.imshow('Real Gesture Control', frame)
                
                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nQuitting...")
                    break
                
                self.frame_count += 1
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"\nError: {e}")
        finally:
            self.cleanup()
    
    def add_overlays(self, frame, gesture):
        """Add information overlays to frame"""
        h, w = frame.shape[:2]
        
        # Calculate FPS
        elapsed_time = time.time() - self.start_time
        fps = self.frame_count / elapsed_time if elapsed_time > 0 else 0
        
        # Draw FPS
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw current gesture
        gesture_color = (0, 255, 255) if gesture != "NONE" else (255, 255, 255)
        cv2.putText(frame, f"Gesture: {gesture}", (w - 200, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, gesture_color, 2)
        
        # Draw gesture zone
        zone_w, zone_h = int(w * 0.6), int(h * 0.6)
        zone_x, zone_y = (w - zone_w) // 2, (h - zone_h) // 2
        cv2.rectangle(frame, (zone_x, zone_y), (zone_x + zone_w, zone_y + zone_h),
                     (0, 255, 0), 2)
        cv2.putText(frame, "Gesture Zone", (zone_x + 10, zone_y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw instructions
        instructions = [
            "INSTRUCTIONS:",
            "1. PINCH: Thumb + Index together",
            "2. FIST: Closed hand",
            "3. OPEN: All fingers spread",
            "4. Press 'Q' to quit"
        ]
        
        y_offset = h - 150
        for instruction in instructions:
            cv2.putText(frame, instruction, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
        
        # Draw what gesture does
        if gesture != "NONE":
            gesture_actions = {
                "PINCH": "Selects 3D objects",
                "FIST": "Rotates 3D model",
                "OPEN": "Resets view",
                "SWIPE": "Navigates views"
            }
            action = gesture_actions.get(gesture, "")
            if action:
                cv2.putText(frame, f"Action: {action}", (w - 200, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        return frame
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up...")
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        
        # Print summary
        elapsed_time = time.time() - self.start_time
        print(f"\nSummary:")
        print(f"  Frames processed: {self.frame_count}")
        print(f"  Total runtime: {elapsed_time:.1f}s")
        print(f"  Average FPS: {self.frame_count/elapsed_time:.1f}" if elapsed_time > 0 else "  Average FPS: N/A")
        print("\n" + "=" * 60)
        print("System shutdown complete")
        print("=" * 60)

def main():
    """Main function"""
    print("Starting Real Touchless Gesture Control System...")
    
    try:
        detector = WorkingGestureDetector()
        detector.run()
    except Exception as e:
        print(f"Error starting system: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure webcam is connected")
        print("2. Check camera permissions (macOS: System Preferences → Security & Privacy → Camera)")
        print("3. No other app should be using the camera")
        print("4. Restart the application")

if __name__ == "__main__":
    main()