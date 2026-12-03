"""
Camera Processor Module
Handles camera input, frame processing, and video stream management
"""

import cv2
import numpy as np
from typing import Optional, Tuple
import time

class CameraProcessor:
    """Manages camera input and frame processing"""
    
    def __init__(self, 
                 camera_id: int = 0,
                 frame_width: int = 640,
                 frame_height: int = 480,
                 fps: int = 30):
        """
        Initialize camera processor
        
        Args:
            camera_id: Camera device ID (0 for default webcam)
            frame_width: Desired frame width
            frame_height: Desired frame height
            fps: Desired frames per second
        """
        self.camera_id = camera_id
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.fps = fps
        
        self.cap = None
        self.is_camera_open = False
        self.frame_count = 0
        self.start_time = None
        self.actual_fps = 0
        
        # Mirror mode for more intuitive gesture control
        self.mirror = True
        
    def initialize_camera(self) -> bool:
        """
        Initialize and open camera
        
        Returns:
            True if camera initialized successfully
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                print(f"Error: Could not open camera {self.camera_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Get actual camera properties
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.cap.get(cv2.CAP_PROP_FPS))
            
            print(f"Camera initialized:")
            print(f"  Resolution: {actual_width}x{actual_height}")
            print(f"  FPS: {actual_fps}")
            print(f"  Mirror mode: {'Enabled' if self.mirror else 'Disabled'}")
            
            self.is_camera_open = True
            self.start_time = time.time()
            
            return True
            
        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False
    
    def get_frame(self) -> Tuple[Optional[np.ndarray], bool]:
        """
        Capture a single frame from camera
        
        Returns:
            Tuple of (frame, success)
        """
        if not self.is_camera_open or self.cap is None:
            return None, False
        
        ret, frame = self.cap.read()
        
        if not ret:
            return None, False
        
        self.frame_count += 1
        
        # Calculate FPS
        if self.frame_count % 30 == 0:
            elapsed_time = time.time() - self.start_time
            self.actual_fps = self.frame_count / elapsed_time
        
        # Mirror frame for more intuitive gesture control
        if self.mirror:
            frame = cv2.flip(frame, 1)
        
        return frame, True
    
    def get_frame_with_timestamp(self) -> Tuple[Optional[np.ndarray], float, bool]:
        """
        Capture frame with timestamp
        
        Returns:
            Tuple of (frame, timestamp, success)
        """
        frame, success = self.get_frame()
        timestamp = time.time()
        return frame, timestamp, success
    
    def process_frame(self, 
                     frame: np.ndarray,
                     apply_contrast: bool = True,
                     apply_brightness: float = 1.0,
                     apply_gamma: float = 1.0) -> np.ndarray:
        """
        Apply image processing to frame
        
        Args:
            frame: Input frame
            apply_contrast: Whether to enhance contrast
            apply_brightness: Brightness adjustment factor
            apply_gamma: Gamma correction value
            
        Returns:
            Processed frame
        """
        processed = frame.copy()
        
        # Convert to float for processing
        if apply_contrast or apply_brightness != 1.0:
            processed = processed.astype(np.float32) / 255.0
            
            # Adjust brightness
            if apply_brightness != 1.0:
                processed = np.clip(processed * apply_brightness, 0, 1)
            
            # Adjust contrast
            if apply_contrast:
                mean = np.mean(processed)
                processed = np.clip((processed - mean) * 1.5 + mean, 0, 1)
            
            # Convert back to uint8
            processed = (processed * 255).astype(np.uint8)
        
        # Apply gamma correction
        if apply_gamma != 1.0:
            inv_gamma = 1.0 / apply_gamma
            table = np.array([((i / 255.0) ** inv_gamma) * 255 
                             for i in np.arange(0, 256)]).astype("uint8")
            processed = cv2.LUT(processed, table)
        
        return processed
    
    def draw_fps(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw FPS counter on frame
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with FPS counter
        """
        annotated = frame.copy()
        
        fps_text = f"FPS: {self.actual_fps:.1f}"
        cv2.putText(annotated, fps_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return annotated
    
    def draw_camera_info(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw camera information on frame
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with camera info
        """
        annotated = frame.copy()
        
        info_lines = [
            f"Camera: {self.camera_id}",
            f"Resolution: {self.frame_width}x{self.frame_height}",
            f"Mirror: {'ON' if self.mirror else 'OFF'}"
        ]
        
        y_offset = 60
        for line in info_lines:
            cv2.putText(annotated, line, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
        
        return annotated
    
    def draw_gesture_zone(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw gesture detection zone on frame
        
        Args:
            frame: Input frame
            
        Returns:
            Frame with gesture zone overlay
        """
        annotated = frame.copy()
        h, w = annotated.shape[:2]
        
        # Define gesture zone (center 60% of frame)
        zone_width = int(w * 0.6)
        zone_height = int(h * 0.6)
        zone_x = (w - zone_width) // 2
        zone_y = (h - zone_height) // 2
        
        # Draw zone rectangle
        cv2.rectangle(annotated, 
                     (zone_x, zone_y), 
                     (zone_x + zone_width, zone_y + zone_height),
                     (0, 255, 0), 2)
        
        # Draw zone label
        cv2.putText(annotated, "Gesture Zone", 
                   (zone_x + 10, zone_y - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw instructional text
        instructions = [
            "Keep hand in green zone",
            "for best gesture detection"
        ]
        
        y_offset = zone_y + zone_height + 30
        for instruction in instructions:
            cv2.putText(annotated, instruction, 
                       (zone_x, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 20
        
        return annotated
    
    def get_camera_properties(self) -> dict:
        """
        Get current camera properties
        
        Returns:
            Dictionary of camera properties
        """
        if not self.is_camera_open or self.cap is None:
            return {}
        
        return {
            "camera_id": self.camera_id,
            "frame_width": int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "frame_height": int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "fps": int(self.cap.get(cv2.CAP_PROP_FPS)),
            "brightness": self.cap.get(cv2.CAP_PROP_BRIGHTNESS),
            "contrast": self.cap.get(cv2.CAP_PROP_CONTRAST),
            "saturation": self.cap.get(cv2.CAP_PROP_SATURATION),
            "hue": self.cap.get(cv2.CAP_PROP_HUE),
            "gain": self.cap.get(cv2.CAP_PROP_GAIN),
            "exposure": self.cap.get(cv2.CAP_PROP_EXPOSURE)
        }
    
    def set_camera_property(self, property_id: int, value: float) -> bool:
        """
        Set camera property
        
        Args:
            property_id: OpenCV property ID
            value: Property value
            
        Returns:
            True if property set successfully
        """
        if not self.is_camera_open or self.cap is None:
            return False
        
        try:
            return self.cap.set(property_id, value)
        except Exception as e:
            print(f"Error setting camera property: {e}")
            return False
    
    def release(self):
        """Release camera resources"""
        if self.cap is not None:
            self.cap.release()
            self.is_camera_open = False
            print("Camera released")
    
    def __del__(self):
        """Destructor to ensure camera is released"""
        self.release()