#!/usr/bin/env python3
"""
Basic Touchless Gesture Control Demo
A simplified demonstration showing the concept without complex dependencies
"""

import cv2
import numpy as np
import time

class BasicGestureDemo:
    """Basic demo showing gesture control concept"""
    
    def __init__(self):
        print("=" * 60)
        print("BASIC TOUCHLESS GESTURE CONTROL DEMO")
        print("=" * 60)
        print("Co-Op Project - Academic Institution")
        print("Student: Project Developer")
        print("Guide: Project Mentor")
        print("=" * 60)
        
        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("ERROR: Could not open camera")
            raise Exception("Camera not available")
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Demo state
        self.running = True
        self.gesture_detected = "NONE"
        self.last_gesture_time = time.time()
        self.frame_count = 0
        self.start_time = time.time()
        
        # Color tracking (simplified gesture detection)
        self.gesture_colors = {
            "PINCH": (0, 255, 0),      # Green
            "FIST": (255, 0, 0),       # Blue
            "SWIPE": (0, 255, 255),    # Yellow
            "OPEN": (255, 0, 255),     # Magenta
            "NONE": (255, 255, 255)    # White
        }
        
        print("\nDemo initialized!")
        print("This demo simulates gesture detection")
        print("Move your hand in front of the camera")
        print("The system will detect simulated gestures")
        print("\nPress 'Q' or ESC to quit")
        print("=" * 60)
    
    def simulate_gesture_detection(self, frame):
        """Simulate gesture detection (in real system, this would use MediaPipe)"""
        h, w = frame.shape[:2]
        center_x, center_y = w // 2, h // 2
        
        # Create a gesture zone
        zone_size = 200
        zone_x1 = center_x - zone_size // 2
        zone_y1 = center_y - zone_size // 2
        zone_x2 = center_x + zone_size // 2
        zone_y2 = center_y + zone_size // 2
        
        # Draw gesture zone
        cv2.rectangle(frame, (zone_x1, zone_y1), (zone_x2, zone_y2), (0, 255, 0), 2)
        cv2.putText(frame, "Gesture Zone", (zone_x1, zone_y1 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Simulate different gestures based on time
        current_time = time.time()
        time_segment = int(current_time) % 5
        
        gestures = ["NONE", "PINCH", "FIST", "SWIPE", "OPEN"]
        simulated_gesture = gestures[time_segment]
        
        # Update gesture if changed
        if simulated_gesture != self.gesture_detected:
            self.gesture_detected = simulated_gesture
            self.last_gesture_time = current_time
            print(f"Gesture detected: {simulated_gesture}")
        
        return frame, simulated_gesture
    
    def draw_info_overlay(self, frame, gesture):
        """Draw information overlay on frame"""
        h, w = frame.shape[:2]
        
        # Calculate FPS
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        fps = self.frame_count / elapsed_time if elapsed_time > 0 else 0
        
        # Draw FPS counter
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw current gesture
        gesture_color = self.gesture_colors.get(gesture, (255, 255, 255))
        cv2.putText(frame, f"Gesture: {gesture}", (w - 200, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, gesture_color, 2)
        
        # Time since last gesture change
        time_since_change = time.time() - self.last_gesture_time
        cv2.putText(frame, f"Time: {time_since_change:.1f}s", (w - 200, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        # Draw project info
        cv2.putText(frame, "Touchless 3D Gesture Control System", (10, h - 100),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Co-Op Project - Chitkara University", (10, h - 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Student: Bhawna (2310993801)", (10, h - 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, "Guide: Dr. Manu Midha", (10, h - 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw instructions
        cv2.putText(frame, "Press 'Q' to quit", (10, h - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw gesture legend
        legend_x, legend_y = w - 250, 100
        cv2.putText(frame, "Gesture Legend:", (legend_x, legend_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        legend_items = [
            ("PINCH", "Select object"),
            ("FIST", "Rotate 3D model"),
            ("SWIPE", "Navigate views"),
            ("OPEN", "Reset view")
        ]
        
        y_offset = legend_y + 30
        for gesture_name, action in legend_items:
            color = self.gesture_colors.get(gesture_name, (255, 255, 255))
            cv2.putText(frame, f"{gesture_name}:", (legend_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            cv2.putText(frame, action, (legend_x + 80, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            y_offset += 25
        
        return frame
    
    def run(self):
        """Main demo loop"""
        try:
            while self.running:
                # Capture frame
                ret, frame = self.cap.read()
                if not ret:
                    print("Warning: Failed to capture frame")
                    continue
                
                # Mirror frame for intuitive control
                frame = cv2.flip(frame, 1)
                
                # Simulate gesture detection
                processed_frame, gesture = self.simulate_gesture_detection(frame.copy())
                
                # Add information overlay
                final_frame = self.draw_info_overlay(processed_frame, gesture)
                
                # Display frame
                cv2.imshow('Touchless Gesture Control Demo', final_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == 27:  # 'q' or ESC
                    print("\nQuitting demo...")
                    self.running = False
        
        except KeyboardInterrupt:
            print("\nDemo interrupted by user")
        except Exception as e:
            print(f"\nError in demo: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up resources...")
        
        self.running = False
        
        if self.cap is not None:
            self.cap.release()
            print("✓ Camera released")
        
        cv2.destroyAllWindows()
        print("✓ Windows closed")
        
        # Print summary
        print(f"\nDemo Summary:")
        print(f"  Total frames: {self.frame_count}")
        print(f"  Total runtime: {time.time() - self.start_time:.1f}s")
        print(f"  Gesture changes: {self.frame_count // 30}")  # Rough estimate
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETE")
        print("=" * 60)
        print("\nThis demo shows the concept of touchless gesture control.")
        print("In the full system, gestures would be detected using MediaPipe")
        print("and would control actual 3D models.")
        print("\nProject by Project Developer")
        print("Academic Institution")

def main():
    """Main entry point"""
    print("Starting Basic Touchless Gesture Control Demo...")
    
    try:
        demo = BasicGestureDemo()
        demo.run()
    except Exception as e:
        print(f"ERROR: {e}")
        print("\nMake sure:")
        print("1. Your webcam is connected")
        print("2. You have OpenCV installed: pip3 install opencv-python")
        print("3. No other application is using the camera")

if __name__ == "__main__":
    main()