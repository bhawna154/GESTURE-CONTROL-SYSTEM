#!/usr/bin/env python3
"""
Main Application for Touchless 3D Gesture Control System
Co-Op Project: Touchless Spatial and 3D Gesture Control System for Infection-Free Environments
Student: Project Developer
Guide: Project Mentor
Academic Institution
"""

import cv2
import numpy as np
import time
import sys
import os

# Add src directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gesture_detector import GestureDetector, Gesture
from src.camera_processor import CameraProcessor
from src.visualizer import ThreeDVisualizer, ModelAction

class TouchlessGestureControlSystem:
    """Main application class integrating all components"""
    
    def __init__(self):
        """Initialize the touchless gesture control system"""
        print("=" * 60)
        print("TOUCHLESS 3D GESTURE CONTROL SYSTEM")
        print("For Infection-Free Environments")
        print("=" * 60)
        print("Co-Op Project - Academic Institution")
        print("Student: Project Developer")
        print("Guide: Project Mentor")
        print("=" * 60)
        
        # Initialize components
        self.camera = CameraProcessor(camera_id=0, frame_width=1280, frame_height=720)
        self.gesture_detector = GestureDetector(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.visualizer = ThreeDVisualizer(
            window_width=1024,
            window_height=768,
            background_color=(0.05, 0.05, 0.1)  # Dark blue background
        )
        
        # Application state
        self.running = False
        self.show_help = True
        self.show_debug = False
        self.last_gesture_time = time.time()
        self.gesture_history = []
        
        # Gesture to action mapping
        self.gesture_actions = {
            Gesture.PINCH: ModelAction.SELECT,
            Gesture.PINCH_MOVE: ModelAction.ZOOM_IN,
            Gesture.FIST: ModelAction.ROTATE,
            Gesture.SWIPE_LEFT: ModelAction.PAN,
            Gesture.SWIPE_RIGHT: ModelAction.PAN,
            Gesture.OPEN_HAND: ModelAction.RESET
        }
        
        # Performance tracking
        self.frame_times = []
        self.gesture_recognition_times = []
        
    def initialize(self) -> bool:
        """
        Initialize all system components
        
        Returns:
            True if initialization successful
        """
        print("\nInitializing system components...")
        
        # Initialize camera
        if not self.camera.initialize_camera():
            print("ERROR: Failed to initialize camera")
            return False
        print("✓ Camera initialized")
        
        # Create default 3D model
        if not self.visualizer.create_default_model():
            print("ERROR: Failed to create 3D model")
            return False
        print("✓ 3D model created")
        
        # Start visualization
        self.visualizer.start_visualization()
        print("✓ 3D visualization started")
        
        print("\nSystem initialized successfully!")
        self._print_instructions()
        
        return True
    
    def _print_instructions(self):
        """Print user instructions"""
        print("\n" + "=" * 60)
        print("GESTURE CONTROLS:")
        print("=" * 60)
        print("PINCH (Thumb + Index together):\t\t Select/Grab 3D object")
        print("PINCH & MOVE (Move pinched fingers):\t Zoom In/Out")
        print("CLOSED FIST & ROTATE:\t\t\t Rotate 3D model 360°")
        print("HAND SWIPE (Left/Right):\t\t Navigate/Change views")
        print("OPEN HAND:\t\t\t\t Reset view")
        print("\nTIPS:")
        print("- Keep hand in green detection zone")
        print("- Ensure good lighting conditions")
        print("- Make deliberate, clear gestures")
        print("- Press 'H' to toggle help")
        print("- Press 'D' to toggle debug info")
        print("- Press 'Q' or ESC to quit")
        print("=" * 60)
    
    def run(self):
        """Main application loop"""
        if not self.initialize():
            return
        
        self.running = True
        print("\nStarting touchless gesture control system...")
        print("Press 'Q' or ESC to exit\n")
        
        try:
            while self.running:
                frame_start_time = time.time()
                
                # Capture frame
                frame, success = self.camera.get_frame()
                if not success:
                    print("Warning: Failed to capture frame")
                    continue
                
                # Process frame and detect gestures
                gesture_start_time = time.time()
                annotated_frame, gesture = self.gesture_detector.process_frame(frame)
                gesture_time = time.time() - gesture_start_time
                self.gesture_recognition_times.append(gesture_time)
                
                # Apply gesture to 3D model
                if gesture != Gesture.NONE:
                    self._handle_gesture(gesture)
                    self.last_gesture_time = time.time()
                    self.gesture_history.append((gesture, time.time()))
                    
                    # Keep only last 10 gestures in history
                    if len(self.gesture_history) > 10:
                        self.gesture_history.pop(0)
                
                # Add overlay information
                annotated_frame = self._add_overlays(annotated_frame, gesture)
                
                # Display frame
                cv2.imshow('Touchless 3D Gesture Control', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                self._handle_keyboard_input(key)
                
                # Calculate frame time
                frame_time = time.time() - frame_start_time
                self.frame_times.append(frame_time)
                
                # Keep only last 100 samples
                if len(self.frame_times) > 100:
                    self.frame_times.pop(0)
                if len(self.gesture_recognition_times) > 100:
                    self.gesture_recognition_times.pop(0)
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"\nError in main loop: {e}")
        finally:
            self.cleanup()
    
    def _handle_gesture(self, gesture: Gesture):
        """
        Handle detected gesture and apply corresponding 3D action
        
        Args:
            gesture: Detected gesture type
        """
        if gesture in self.gesture_actions:
            action = self.gesture_actions[gesture]
            
            # Get gesture data for parameters
            gesture_data = self.gesture_detector.get_gesture_data()
            
            # Prepare parameters based on gesture
            parameters = {}
            
            if gesture == Gesture.PINCH_MOVE:
                # Use pinch distance for zoom amount
                pinch_distance = gesture_data.get("pinch_distance", 0.0)
                parameters["amount"] = pinch_distance * 2.0
            
            elif gesture == Gesture.FIST:
                # For rotation, we might want to track hand movement
                # This would require additional tracking state
                pass
            
            elif gesture in [Gesture.SWIPE_LEFT, Gesture.SWIPE_RIGHT]:
                # Determine swipe direction
                direction = -1.0 if gesture == Gesture.SWIPE_LEFT else 1.0
                parameters["delta_x"] = direction * 0.5
                parameters["delta_y"] = 0.0
            
            # Apply action to 3D model
            self.visualizer.apply_gesture_action(action, parameters)
            
            # Print gesture feedback
            if self.show_debug:
                print(f"Gesture: {gesture.value} -> Action: {action.value}")
    
    def _add_overlays(self, frame: np.ndarray, current_gesture: Gesture) -> np.ndarray:
        """
        Add informational overlays to frame
        
        Args:
            frame: Input frame
            current_gesture: Currently detected gesture
            
        Returns:
            Frame with overlays
        """
        annotated = frame.copy()
        
        # Add FPS counter
        annotated = self.camera.draw_fps(annotated)
        
        # Add gesture zone
        annotated = self.camera.draw_gesture_zone(annotated)
        
        # Add gesture status
        h, w = annotated.shape[:2]
        
        # Current gesture display
        gesture_text = f"Current: {current_gesture.value.upper()}"
        cv2.putText(annotated, gesture_text, (w - 250, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Last gesture time
        time_since_gesture = time.time() - self.last_gesture_time
        if time_since_gesture < 2.0:  # Show for 2 seconds after gesture
            feedback_color = (0, 255, 0)  # Green
        else:
            feedback_color = (100, 100, 100)  # Gray
        
        # Gesture history (last 3)
        y_offset = 60
        for i, (gesture, timestamp) in enumerate(reversed(self.gesture_history[-3:])):
            time_ago = time.time() - timestamp
            if time_ago < 5.0:  # Only show recent gestures
                text = f"{gesture.value} ({time_ago:.1f}s ago)"
                cv2.putText(annotated, text, (w - 250, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                y_offset += 20
        
        # Add help text if enabled
        if self.show_help:
            self._draw_help_overlay(annotated)
        
        # Add debug info if enabled
        if self.show_debug:
            self._draw_debug_overlay(annotated)
        
        # Add system status
        status_text = "SYSTEM: RUNNING"
        cv2.putText(annotated, status_text, (10, h - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return annotated
    
    def _draw_help_overlay(self, frame: np.ndarray):
        """Draw help overlay on frame"""
        h, w = frame.shape[:2]
        
        # Semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, h - 200), (400, h - 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Help text
        help_lines = [
            "CONTROLS:",
            "PINCH: Select object",
            "PINCH+MOVE: Zoom",
            "FIST: Rotate model",
            "SWIPE: Navigate",
            "OPEN HAND: Reset",
            "",
            "KEYS:",
            "H: Toggle help",
            "D: Toggle debug",
            "Q/ESC: Quit"
        ]
        
        y_offset = h - 180
        for line in help_lines:
            cv2.putText(frame, line, (20, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
    
    def _draw_debug_overlay(self, frame: np.ndarray):
        """Draw debug information overlay"""
        h, w = frame.shape[:2]
        
        # Calculate performance metrics
        avg_frame_time = np.mean(self.frame_times) if self.frame_times else 0
        avg_gesture_time = np.mean(self.gesture_recognition_times) if self.gesture_recognition_times else 0
        fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
        
        # Debug text
        debug_lines = [
            "DEBUG INFO:",
            f"FPS: {fps:.1f}",
            f"Frame time: {avg_frame_time*1000:.1f}ms",
            f"Gesture time: {avg_gesture_time*1000:.1f}ms",
            f"Gestures detected: {len(self.gesture_history)}",
            f"Camera: {self.camera.camera_id}",
            f"Resolution: {self.camera.frame_width}x{self.camera.frame_height}"
        ]
        
        # Draw on right side
        x_offset = w - 300
        y_offset = h - 200
        
        # Semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (x_offset - 10, y_offset - 20), 
                     (w - 10, y_offset + len(debug_lines) * 20 + 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        for line in debug_lines:
            cv2.putText(frame, line, (x_offset, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 100), 1)
            y_offset += 20
    
    def _handle_keyboard_input(self, key: int):
        """
        Handle keyboard input
        
        Args:
            key: Key code from cv2.waitKey
        """
        if key == ord('q') or key == 27:  # 'q' or ESC
            print("\nQuitting application...")
            self.running = False
        
        elif key == ord('h'):  # Toggle help
            self.show_help = not self.show_help
            print(f"Help display: {'ON' if self.show_help else 'OFF'}")
        
        elif key == ord('d'):  # Toggle debug
            self.show_debug = not self.show_debug
            print(f"Debug display: {'ON' if self.show_debug else 'OFF'}")
        
        elif key == ord('r'):  # Reset view
            print("Resetting 3D view...")
            self.visualizer.apply_gesture_action(ModelAction.RESET)
        
        elif key == ord('l'):  # Load model (placeholder)
            print("Load model feature - would open file dialog")
            # In a full implementation, this would open a file dialog
        
        elif key == ord('s'):  # Save screenshot
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            # Get current frame and save it
            print(f"Saving screenshot as {filename} (placeholder)")
    
    def cleanup(self):
        """Clean up all resources"""
        print("\nCleaning up resources...")
        
        self.running = False
        
        # Stop visualization
        self.visualizer.stop_visualization()
        print("✓ 3D visualization stopped")
        
        # Release camera
        self.camera.release()
        print("✓ Camera released")
        
        # Cleanup gesture detector
        self.gesture_detector.cleanup()
        print("✓ Gesture detector cleaned up")
        
        # Close OpenCV windows
        cv2.destroyAllWindows()
        print("✓ Windows closed")
        
        # Print performance summary
        self._print_performance_summary()
        
        print("\n" + "=" * 60)
        print("APPLICATION SHUTDOWN COMPLETE")
        print("=" * 60)
    
    def _print_performance_summary(self):
        """Print performance statistics"""
        if self.frame_times:
            avg_frame_time = np.mean(self.frame_times)
            avg_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
            avg_gesture_time = np.mean(self.gesture_recognition_times) if self.gesture_recognition_times else 0
            
            print("\n" + "-" * 40)
            print("PERFORMANCE SUMMARY:")
            print("-" * 40)
            print(f"Average FPS: {avg_fps:.1f}")
            print(f"Average frame time: {avg_frame_time*1000:.1f}ms")
            print(f"Average gesture recognition time: {avg_gesture_time*1000:.1f}ms")
            print(f"Total frames processed: {len(self.frame_times)}")
            print(f"Total gestures detected: {len(self.gesture_history)}")
            print("-" * 40)

def main():
    """Main entry point"""
    print("Starting Touchless 3D Gesture Control System...")
    
    # Create and run the system
    system = TouchlessGestureControlSystem()
    system.run()
    
    print("\nThank you for using the Touchless 3D Gesture Control System!")
    print("Project by Project Developer")
    print("Academic Institution")

if __name__ == "__main__":
    main()