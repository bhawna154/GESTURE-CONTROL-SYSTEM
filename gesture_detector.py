"""
Gesture Detector Module
Handles real-time hand gesture recognition using MediaPipe landmarks
"""

import cv2
import mediapipe as mp
import numpy as np
from enum import Enum
from typing import Tuple, Optional, List

class Gesture(Enum):
    """Enumeration of recognized gestures"""
    NONE = "none"
    PINCH = "pinch"
    PINCH_MOVE = "pinch_move"
    FIST = "fist"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"
    OPEN_HAND = "open_hand"
    POINT = "point"

class GestureDetector:
    """Main class for detecting hand gestures from camera input"""
    
    def __init__(self, 
                 static_image_mode: bool = False,
                 max_num_hands: int = 1,
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5):
        """
        Initialize the gesture detector
        
        Args:
            static_image_mode: Whether to treat input as static images
            max_num_hands: Maximum number of hands to detect
            min_detection_confidence: Minimum confidence for hand detection
            min_tracking_confidence: Minimum confidence for hand tracking
        """
        # For MediaPipe 1.1.0, we need to use the tasks API
        try:
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            from mediapipe import solutions
            from mediapipe.framework.formats import landmark_pb2
            
            self.mp_vision = vision
            self.mp_solutions = solutions
            self.mp_landmark_pb2 = landmark_pb2
            
            # Create hand landmarker
            base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=max_num_hands,
                min_hand_detection_confidence=min_detection_confidence,
                min_hand_presence_confidence=min_tracking_confidence,
                min_tracking_confidence=min_tracking_confidence
            )
            
            self.landmarker = vision.HandLandmarker.create_from_options(options)
            self.using_tasks_api = True
            
        except ImportError:
            # Fallback to older API if available
            try:
                self.mp_hands = mp.solutions.hands
                self.mp_drawing = mp.solutions.drawing_utils
                self.mp_drawing_styles = mp.solutions.drawing_styles
                
                self.hands = self.mp_hands.Hands(
                    static_image_mode=static_image_mode,
                    max_num_hands=max_num_hands,
                    min_detection_confidence=min_detection_confidence,
                    min_tracking_confidence=min_tracking_confidence
                )
                self.using_tasks_api = False
            except:
                print("ERROR: Could not initialize MediaPipe. Make sure it's installed correctly.")
                raise
        
        # Gesture state tracking
        self.previous_gesture = Gesture.NONE
        self.current_gesture = Gesture.NONE
        self.gesture_start_time = None
        self.gesture_confidence = 0.0
        
        # Pinch tracking
        self.pinch_distance = 0.0
        self.previous_pinch_distance = 0.0
        self.pinch_threshold = 0.05  # Normalized distance threshold
        
        # Swipe tracking
        self.swipe_start_position = None
        self.swipe_threshold = 0.1  # Normalized movement threshold
        
        # Fist tracking
        self.fist_closed = False
        
    def process_frame(self, image: np.ndarray) -> Tuple[np.ndarray, Optional[Gesture]]:
        """
        Process a single frame and detect gestures
        
        Args:
            image: Input BGR image from camera
            
        Returns:
            Tuple of (annotated_image, detected_gesture)
        """
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image_rgb.flags.writeable = False
        
        # Process the image
        results = self.hands.process(image_rgb)
        
        # Convert back to BGR for OpenCV
        image_rgb.flags.writeable = True
        annotated_image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
        
        detected_gesture = Gesture.NONE
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    annotated_image,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Detect gesture
                detected_gesture = self._detect_gesture(hand_landmarks)
                
                # Update gesture state
                self.previous_gesture = self.current_gesture
                self.current_gesture = detected_gesture
                
                # Draw gesture label
                self._draw_gesture_label(annotated_image, detected_gesture, hand_landmarks)
                
        return annotated_image, detected_gesture
    
    def _detect_gesture(self, landmarks) -> Gesture:
        """
        Detect specific gestures from hand landmarks
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            Detected gesture type
        """
        # Get landmark coordinates
        landmarks_array = np.array([(lm.x, lm.y, lm.z) for lm in landmarks.landmark])
        
        # Calculate distances between key points
        thumb_tip = landmarks_array[4]  # Thumb tip
        index_tip = landmarks_array[8]  # Index finger tip
        middle_tip = landmarks_array[12]  # Middle finger tip
        ring_tip = landmarks_array[16]  # Ring finger tip
        pinky_tip = landmarks_array[20]  # Pinky tip
        
        # Calculate pinch distance (thumb to index)
        pinch_distance = np.linalg.norm(thumb_tip - index_tip)
        self.pinch_distance = pinch_distance
        
        # Calculate fist closure (distance from finger tips to palm center)
        wrist = landmarks_array[0]  # Wrist
        finger_tips = np.array([index_tip, middle_tip, ring_tip, pinky_tip])
        finger_distances = np.linalg.norm(finger_tips - wrist, axis=1)
        avg_finger_distance = np.mean(finger_distances)
        
        # Detect gestures
        if pinch_distance < self.pinch_threshold:
            # Check if moving (pinch vs pinch_move)
            if abs(pinch_distance - self.previous_pinch_distance) > 0.02:
                return Gesture.PINCH_MOVE
            else:
                return Gesture.PINCH
        
        elif avg_finger_distance < 0.15:  # All fingers close to palm
            self.fist_closed = True
            return Gesture.FIST
        
        elif self._is_swipe_gesture(landmarks_array):
            swipe_direction = self._get_swipe_direction(landmarks_array)
            return swipe_direction
        
        elif self._is_open_hand(landmarks_array):
            return Gesture.OPEN_HAND
        
        elif self._is_pointing_gesture(landmarks_array):
            return Gesture.POINT
        
        self.previous_pinch_distance = pinch_distance
        return Gesture.NONE
    
    def _is_swipe_gesture(self, landmarks: np.ndarray) -> bool:
        """
        Detect if hand is in swipe position
        
        Args:
            landmarks: Array of landmark coordinates
            
        Returns:
            True if hand is in swipe position
        """
        # Check if fingers are extended
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # All finger tips should be above palm (y coordinate smaller means higher in frame)
        palm_base = landmarks[0]  # Wrist
        return (index_tip[1] < palm_base[1] and 
                middle_tip[1] < palm_base[1] and 
                ring_tip[1] < palm_base[1] and 
                pinky_tip[1] < palm_base[1])
    
    def _get_swipe_direction(self, landmarks: np.ndarray) -> Gesture:
        """
        Determine swipe direction (left or right)
        
        Args:
            landmarks: Array of landmark coordinates
            
        Returns:
            Swipe direction gesture
        """
        if self.swipe_start_position is None:
            self.swipe_start_position = landmarks[9][0]  # Middle finger MCP
            
        current_position = landmarks[9][0]
        movement = current_position - self.swipe_start_position
        
        if abs(movement) > self.swipe_threshold:
            if movement > 0:
                self.swipe_start_position = None
                return Gesture.SWIPE_RIGHT
            else:
                self.swipe_start_position = None
                return Gesture.SWIPE_LEFT
        
        return Gesture.NONE
    
    def _is_open_hand(self, landmarks: np.ndarray) -> bool:
        """
        Detect open hand gesture
        
        Args:
            landmarks: Array of landmark coordinates
            
        Returns:
            True if hand is open
        """
        # Check distances between finger tips
        finger_tips = landmarks[[8, 12, 16, 20]]  # Index, middle, ring, pinky tips
        distances = []
        
        for i in range(len(finger_tips)):
            for j in range(i+1, len(finger_tips)):
                distance = np.linalg.norm(finger_tips[i] - finger_tips[j])
                distances.append(distance)
        
        avg_distance = np.mean(distances)
        return avg_distance > 0.15  # Threshold for open hand
    
    def _is_pointing_gesture(self, landmarks: np.ndarray) -> bool:
        """
        Detect pointing gesture (index finger extended, others curled)
        
        Args:
            landmarks: Array of landmark coordinates
            
        Returns:
            True if pointing gesture detected
        """
        index_tip = landmarks[8]
        index_pip = landmarks[6]  # Index PIP joint
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        
        # Index finger should be extended
        index_extended = index_tip[1] < index_pip[1]
        
        # Other fingers should be curled
        middle_curled = middle_tip[1] > landmarks[10][1]  # Middle DIP
        ring_curled = ring_tip[1] > landmarks[14][1]  # Ring DIP
        pinky_curled = pinky_tip[1] > landmarks[18][1]  # Pinky DIP
        
        return index_extended and middle_curled and ring_curled and pinky_curled
    
    def _draw_gesture_label(self, image: np.ndarray, gesture: Gesture, landmarks) -> None:
        """
        Draw gesture label on image
        
        Args:
            image: Image to draw on
            gesture: Gesture to display
            landmarks: Hand landmarks for positioning
        """
        # Get position for label (above wrist)
        wrist_pos = landmarks.landmark[0]
        h, w, _ = image.shape
        x = int(wrist_pos.x * w)
        y = int(wrist_pos.y * h) - 20
        
        # Draw background rectangle
        text = f"Gesture: {gesture.value}"
        (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(image, (x-5, y-text_h-5), (x+text_w+5, y+5), (0, 0, 0), -1)
        
        # Draw text
        cv2.putText(image, text, (x, y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    def get_gesture_data(self) -> dict:
        """
        Get comprehensive gesture data
        
        Returns:
            Dictionary with gesture information
        """
        return {
            "gesture": self.current_gesture.value,
            "previous_gesture": self.previous_gesture.value,
            "pinch_distance": float(self.pinch_distance),
            "fist_closed": self.fist_closed,
            "confidence": float(self.gesture_confidence)
        }
    
    def cleanup(self):
        """Clean up resources"""
        self.hands.close()