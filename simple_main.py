#!/usr/bin/env python3
"""
Simple Touchless Gesture Control System
Demonstrates gesture recognition without 3D visualization
"""

import cv2
import numpy as np
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.gesture_detector import GestureDetector, Gesture
    from src.camera_processor import CameraProcessor
    HAS_MODULES = True
except ImportError as e:
    print(f"Import error: {e}")
    HAS_MODULES = False

class SimpleTouchlessSystem:
    """Simple version showing gesture recognition"""
    
    def __init__(self):
        print("=" * 60)
        print("SIMPLE TOUCHLESS GESTURE CONTROL SYSTEM")
        print("=" * 60)
        print("Co-Op Project - Academic Institution")
        print("Student: Project Developer")
        print("Guide: Project Mentor")
        print("=" * 60)
        
        # Initialize components
        self.camera = CameraProcessor(camera_id=0, frame_width=640, frame_height=480)
        self.gesture_detector = GestureDetector(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Application state
        self.running = False
        self.last_gesture_time = time.time()
        self.gesture_history = []
        self.frame_count = 0
        self.start_time = time.time()
        
    def initialize(self) -> bool:
        """Initialize system components"""
        print("\nInitializing system...")
        
        # Initialize camera
        if not self.camera.initialize_camera():
            print("ERROR: Failed to initialize camera")
            return False
        print("✓ Camera initialized")
        
        print("\nSystem ready!")
        print("Gestures to try:")
        print("1. PINCH: Bring thumb and index finger together")
        print("2. FIST: Make a closed fist")
        print("3. SWIPE: Move open hand left/right")
        print("4. OPEN HAND: Show all fingers spread")
        print("\nPress 'Q' or ESC to quit")
        print("=" * 60)
        
        return True
    
    def run(self):
        """Main application loop"""
        if not self.initialize():
            return
        
        self.running = True
        
        try:
            while self.running:
                # Capture frame
                frame, success = self.camera.get_frame()
                if not success:
                    print("Warning: Failed to capture frame")
                    continue
                
                # Process frame and detect gestures
                annotated_frame, gesture = self.gesture_detector.process_frame(frame)
                
                # Update gesture history
                if gesture != Gesture.NONE:
                    self.last_gesture_time = time.time()
                    self.gesture_history.append((gesture, time.time()))
                    
                    # Keep only last 10 gestures
                    if len(self.gesture_history) > 10:
                        self.gesture_history.pop(0)
                    
                    # Print gesture info
                    self._print_gesture_info(gesture)
                
                # Add overlays
                annotated_frame = self._add_overlays(annotated_frame, gesture)
                
                # Display frame
                cv2.imshow('Touchless Gesture Control', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # 'q' or ESC
                    print("\nQuitting application...")
                    self.running = False
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"\nError in main loop: {e}")
        finally:
            self.cleanup()
    
    def _print_gesture_info(self, gesture: Gesture):
        """Print information about detected gesture"""
        if gesture != Gesture.NONE:
            gesture_data = self.gesture_detector.get_gesture_data()
            print(f"Gesture: {gesture.value.upper():12} | Pinch Distance: {gesture_data['pinch_distance']:.3f} | Fist: {gesture_data['fist_closed']}")
    
    def _add_overlays(self, frame: np.ndarray, current_gesture: Gesture) -> np.ndarray:
        """Add informational overlays to frame"""
        annotated = frame.copy()
        h, w = annotated.shape[:2]
        
        # Add FPS counter
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        fps = self.frame_count / elapsed_time if elapsed_time > 0 else 0
        
        fps_text = f"FPS: {fps:.1f}"
        cv2.putText(annotated, fps_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add gesture zone
        annotated = self.camera.draw_gesture_zone(annotated)
        
        # Current gesture display
        gesture_text = f"Gesture: {current_gesture.value.upper()}"
        cv2.putText(annotated, gesture_text, (w - 250, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Time since last gesture
        time_since_gesture = time.time() - self.last_gesture_time
        if time_since_gesture < 2.0:  # Show for 2 seconds after gesture
            time_text = f"Last gesture: {time_since_gesture:.1f}s ago"
            cv2.putText(annotated, time_text, (w - 250, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Gesture history (last 3)
        y_offset = 90
        for i, (gesture, timestamp) in enumerate(reversed(self.gesture_history[-3:])):
            time_ago = time.time() - timestamp
            if time_ago < 5.0:  # Only show recent gestures
                text = f"{gesture.value} ({time_ago:.1f}s ago)"
                cv2.putText(annotated, text, (w - 250, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                y_offset += 20
        
        # Add instructions
        instructions = [
            "INSTRUCTIONS:",
            "1. PINCH: Thumb + Index together",
            "2. FIST: Closed hand",
            "3. SWIPE: Move hand left/right",
            "4. OPEN: All fingers spread",
            "Press 'Q' to quit"
        ]
        
        y_offset = h - 150
        for instruction in instructions:
            cv2.putText(annotated, instruction, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
        
        # System status
        status_text = "SYSTEM: RUNNING"
        cv2.putText(annotated, status_text, (10, h - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return annotated
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up resources...")
        
        self.running = False
        
        # Release camera
        self.camera.release()
        print("✓ Camera released")
        
        # Cleanup gesture detector
        self.gesture_detector.cleanup()
        print("✓ Gesture detector cleaned up")
        
        # Close OpenCV windows
        cv2.destroyAllWindows()
        print("✓ Windows closed")
        
        # Print summary
        print(f"\nSummary:")
        print(f"  Total frames: {self.frame_count}")
        print(f"  Total runtime: {time.time() - self.start_time:.1f}s")
        print(f"  Gestures detected: {len(self.gesture_history)}")
        print("\n" + "=" * 60)
        print("APPLICATION SHUTDOWN COMPLETE")
        print("=" * 60)

def main():
    """Main entry point"""
    print("Starting Simple Touchless Gesture Control System...")
    
    # Check if modules are available
    if not HAS_MODULES:
        print("ERROR: Required modules not found")
        print("Make sure to install dependencies:")
        print("  pip3 install -r requirements_simple.txt")
        return
    
    # Create and run the system
    system = SimpleTouchlessSystem()
    system.run()
    
    print("\nThank you for using the Touchless Gesture Control System!")
    print("Project by Project Developer")
    print("Academic Institution")

if __name__ == "__main__":
    main()