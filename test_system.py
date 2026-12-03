#!/usr/bin/env python3
"""
Test script for Touchless 3D Gesture Control System
Tests individual components and integration
"""

import sys
import os
import unittest
import tempfile
import numpy as np

# Add src directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from src.gesture_detector import GestureDetector, Gesture
    from src.camera_processor import CameraProcessor
    from src.visualizer import ThreeDVisualizer, ModelAction
    from src.main import TouchlessGestureControlSystem
    HAS_MODULES = True
except ImportError as e:
    print(f"Import error: {e}")
    HAS_MODULES = False

class TestGestureDetector(unittest.TestCase):
    """Test gesture detector functionality"""
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_gesture_detector_initialization(self):
        """Test gesture detector initialization"""
        detector = GestureDetector()
        self.assertIsNotNone(detector)
        self.assertIsNotNone(detector.hands)
        
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_gesture_enum(self):
        """Test gesture enumeration"""
        self.assertEqual(Gesture.PINCH.value, "pinch")
        self.assertEqual(Gesture.FIST.value, "fist")
        self.assertEqual(Gesture.SWIPE_LEFT.value, "swipe_left")
        self.assertEqual(Gesture.SWIPE_RIGHT.value, "swipe_right")
        self.assertEqual(Gesture.NONE.value, "none")
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_gesture_data_structure(self):
        """Test gesture data structure"""
        detector = GestureDetector()
        data = detector.get_gesture_data()
        
        expected_keys = ["gesture", "previous_gesture", "pinch_distance", "fist_closed", "confidence"]
        for key in expected_keys:
            self.assertIn(key, data)

class TestCameraProcessor(unittest.TestCase):
    """Test camera processor functionality"""
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_camera_processor_initialization(self):
        """Test camera processor initialization"""
        processor = CameraProcessor()
        self.assertIsNotNone(processor)
        self.assertEqual(processor.camera_id, 0)
        self.assertEqual(processor.frame_width, 640)
        self.assertEqual(processor.frame_height, 480)
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_frame_processing(self):
        """Test frame processing functions"""
        # Create a dummy frame
        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        dummy_frame[100:200, 100:200] = 255  # White square
        
        processor = CameraProcessor()
        
        # Test processing
        processed = processor.process_frame(dummy_frame)
        self.assertEqual(processed.shape, dummy_frame.shape)
        self.assertEqual(processed.dtype, np.uint8)
        
        # Test FPS drawing
        with_fps = processor.draw_fps(dummy_frame)
        self.assertEqual(with_fps.shape, dummy_frame.shape)
        
        # Test gesture zone drawing
        with_zone = processor.draw_gesture_zone(dummy_frame)
        self.assertEqual(with_zone.shape, dummy_frame.shape)

class TestThreeDVisualizer(unittest.TestCase):
    """Test 3D visualizer functionality"""
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_visualizer_initialization(self):
        """Test visualizer initialization"""
        visualizer = ThreeDVisualizer()
        self.assertIsNotNone(visualizer)
        self.assertEqual(visualizer.window_width, 800)
        self.assertEqual(visualizer.window_height, 600)
        self.assertEqual(visualizer.background_color, (0.1, 0.1, 0.1))
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_model_action_enum(self):
        """Test model action enumeration"""
        self.assertEqual(ModelAction.ROTATE.value, "rotate")
        self.assertEqual(ModelAction.ZOOM_IN.value, "zoom_in")
        self.assertEqual(ModelAction.ZOOM_OUT.value, "zoom_out")
        self.assertEqual(ModelAction.PAN.value, "pan")
        self.assertEqual(ModelAction.SELECT.value, "select")
        self.assertEqual(ModelAction.RESET.value, "reset")
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_default_model_creation(self):
        """Test default model creation"""
        visualizer = ThreeDVisualizer()
        success = visualizer.create_default_model()
        self.assertTrue(success)
        self.assertTrue(visualizer.is_model_loaded)
        self.assertIsNotNone(visualizer.current_model)
        
        # Get model info
        info = visualizer.get_model_info()
        self.assertEqual(info["status"], "loaded")
        self.assertIn("vertex_count", info)
        self.assertIn("bounds", info)

class TestIntegration(unittest.TestCase):
    """Test integration between components"""
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_system_initialization(self):
        """Test main system initialization"""
        system = TouchlessGestureControlSystem()
        self.assertIsNotNone(system)
        self.assertIsNotNone(system.camera)
        self.assertIsNotNone(system.gesture_detector)
        self.assertIsNotNone(system.visualizer)
        
        # Check gesture action mapping
        self.assertIn(Gesture.PINCH, system.gesture_actions)
        self.assertIn(Gesture.FIST, system.gesture_actions)
        self.assertIn(Gesture.SWIPE_LEFT, system.gesture_actions)
        self.assertIn(Gesture.SWIPE_RIGHT, system.gesture_actions)
    
    @unittest.skipIf(not HAS_MODULES, "Required modules not available")
    def test_gesture_to_action_mapping(self):
        """Test gesture to action mapping"""
        system = TouchlessGestureControlSystem()
        
        # Test mapping
        self.assertEqual(system.gesture_actions[Gesture.PINCH], ModelAction.SELECT)
        self.assertEqual(system.gesture_actions[Gesture.PINCH_MOVE], ModelAction.ZOOM_IN)
        self.assertEqual(system.gesture_actions[Gesture.FIST], ModelAction.ROTATE)
        self.assertEqual(system.gesture_actions[Gesture.OPEN_HAND], ModelAction.RESET)

class TestConfiguration(unittest.TestCase):
    """Test configuration and setup"""
    
    def test_requirements_file(self):
        """Test requirements.txt file exists and has content"""
        self.assertTrue(os.path.exists("requirements.txt"))
        
        with open("requirements.txt", "r") as f:
            content = f.read()
            self.assertGreater(len(content), 0)
            self.assertIn("opencv-python", content)
            self.assertIn("mediapipe", content)
            self.assertIn("open3d", content)
    
    def test_readme_file(self):
        """Test README.md file exists and has content"""
        self.assertTrue(os.path.exists("README.md"))
        
        with open("README.md", "r") as f:
            content = f.read()
            self.assertGreater(len(content), 0)
            self.assertIn("Touchless Spatial", content)
            self.assertIn("Gesture Control", content)
    
    def test_config_file(self):
        """Test configuration file exists"""
        self.assertTrue(os.path.exists("config.yaml"))
        
    def test_project_structure(self):
        """Test project directory structure"""
        required_dirs = ["src", "models", "docs", "tests"]
        for directory in required_dirs:
            self.assertTrue(os.path.exists(directory), f"Directory {directory} not found")
        
        # Check source files
        required_files = [
            "src/main.py",
            "src/gesture_detector.py",
            "src/camera_processor.py",
            "src/visualizer.py"
        ]
        for file in required_files:
            self.assertTrue(os.path.exists(file), f"File {file} not found")

def run_component_tests():
    """Run component tests without requiring all dependencies"""
    print("=" * 60)
    print("COMPONENT TESTS")
    print("=" * 60)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Check project structure
    print("\n1. Testing project structure...")
    test = TestConfiguration()
    
    try:
        test.test_requirements_file()
        print("   ✓ requirements.txt - OK")
        tests_passed += 1
    except AssertionError as e:
        print(f"   ✗ requirements.txt - FAILED: {e}")
    tests_total += 1
    
    try:
        test.test_readme_file()
        print("   ✓ README.md - OK")
        tests_passed += 1
    except AssertionError as e:
        print(f"   ✗ README.md - FAILED: {e}")
    tests_total += 1
    
    try:
        test.test_config_file()
        print("   ✓ config.yaml - OK")
        tests_passed += 1
    except AssertionError as e:
        print(f"   ✗ config.yaml - FAILED: {e}")
    tests_total += 1
    
    try:
        test.test_project_structure()
        print("   ✓ Project structure - OK")
        tests_passed += 1
    except AssertionError as e:
        print(f"   ✗ Project structure - FAILED: {e}")
    tests_total += 1
    
    # Test 2: Check Python version
    print("\n2. Testing Python version...")
    if sys.version_info >= (3, 8):
        print(f"   ✓ Python {sys.version_info.major}.{sys.version_info.minor} - OK")
        tests_passed += 1
    else:
        print(f"   ✗ Python 3.8+ required (found {sys.version_info.major}.{sys.version_info.minor})")
    tests_total += 1
    
    # Test 3: Check module imports
    print("\n3. Testing module imports...")
    if HAS_MODULES:
        print("   ✓ All modules imported successfully")
        tests_passed += 1
    else:
        print("   ✗ Some modules failed to import")
        print("     Run 'pip install -r requirements.txt' to install dependencies")
    tests_total += 1
    
    # Summary
    print("\n" + "=" * 60)
    print(f"TEST SUMMARY: {tests_passed}/{tests_total} tests passed")
    print("=" * 60)
    
    if tests_passed == tests_total:
        print("\n✓ All component tests passed!")
        return True
    else:
        print(f"\n✗ {tests_total - tests_passed} test(s) failed")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("TOUCHLESS 3D GESTURE CONTROL SYSTEM - TEST SUITE")
    print("=" * 60)
    print("Testing system components and integration...")
    
    # Run component tests
    if run_component_tests():
        print("\nSystem is ready for use!")
        print("Run 'python src/main.py' to start the application.")
    else:
        print("\nSome tests failed. Please check the errors above.")
        print("Make sure all dependencies are installed:")
        print("  pip install -r requirements.txt")
    
    print("\n" + "=" * 60)
    print("Project by Project Developer")
    print("Academic Institution")
    print("=" * 60)

if __name__ == "__main__":
    main()