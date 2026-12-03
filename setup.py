#!/usr/bin/env python3
"""
Setup script for Touchless 3D Gesture Control System
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    if sys.version_info < (3, 8):
        print(f"ERROR: Python 3.8 or higher is required (found {sys.version_info.major}.{sys.version_info.minor})")
        return False
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    print("\nChecking dependencies...")
    
    required_packages = [
        ("opencv-python", "cv2"),
        ("mediapipe", "mediapipe"),
        ("open3d", "open3d"),
        ("numpy", "numpy"),
        ("PIL", "PIL")
    ]
    
    all_installed = True
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✓ {package_name}")
        except ImportError:
            print(f"✗ {package_name} - NOT INSTALLED")
            all_installed = False
    
    return all_installed

def install_dependencies():
    """Install required dependencies"""
    print("\nInstalling dependencies...")
    
    # Read requirements from requirements.txt
    try:
        with open("requirements.txt", "r") as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    except FileNotFoundError:
        print("ERROR: requirements.txt not found")
        return False
    
    # Install each package
    for requirement in requirements:
        print(f"Installing {requirement}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
            print(f"✓ {requirement}")
        except subprocess.CalledProcessError:
            print(f"✗ Failed to install {requirement}")
            return False
    
    return True

def check_webcam():
    """Check if webcam is available"""
    print("\nChecking webcam...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Webcam detected")
            cap.release()
            return True
        else:
            print("✗ No webcam detected")
            return False
    except Exception as e:
        print(f"✗ Error checking webcam: {e}")
        return False

def setup_project_structure():
    """Create necessary project directories"""
    print("\nSetting up project structure...")
    
    directories = [
        "models",
        "data",
        "tests",
        "docs",
        "logs"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created {directory}/")
        else:
            print(f"✓ {directory}/ already exists")
    
    return True

def create_sample_model():
    """Create a sample 3D model for testing"""
    print("\nCreating sample 3D model...")
    
    models_dir = "models"
    sample_model_path = os.path.join(models_dir, "sample_cube.ply")
    
    try:
        import open3d as o3d
        import numpy as np
        
        # Create a simple 3D cube
        mesh = o3d.geometry.TriangleMesh.create_box(width=1.0, height=1.0, depth=1.0)
        mesh.compute_vertex_normals()
        mesh.paint_uniform_color([0.7, 0.7, 0.9])
        
        # Add some spheres for detail
        sphere1 = o3d.geometry.TriangleMesh.create_sphere(radius=0.2)
        sphere1.translate([0.5, 0.5, 0.5])
        sphere1.paint_uniform_color([0.9, 0.2, 0.2])
        sphere1.compute_vertex_normals()
        
        sphere2 = o3d.geometry.TriangleMesh.create_sphere(radius=0.15)
        sphere2.translate([-0.3, -0.3, 0.3])
        sphere2.paint_uniform_color([0.2, 0.9, 0.2])
        sphere2.compute_vertex_normals()
        
        # Combine and save
        combined_mesh = mesh + sphere1 + sphere2
        o3d.io.write_triangle_mesh(sample_model_path, combined_mesh)
        
        print(f"✓ Sample model created: {sample_model_path}")
        return True
        
    except Exception as e:
        print(f"✗ Error creating sample model: {e}")
        return False

def print_system_info():
    """Print system information"""
    print("\n" + "=" * 60)
    print("SYSTEM INFORMATION")
    print("=" * 60)
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {sys.version}")
    print("=" * 60)

def print_usage_instructions():
    """Print usage instructions"""
    print("\n" + "=" * 60)
    print("USAGE INSTRUCTIONS")
    print("=" * 60)
    print("1. Run the main application:")
    print("   python src/main.py")
    print("\n2. Available command-line options:")
    print("   python src/main.py --help")
    print("\n3. Test the system:")
    print("   python -m pytest tests/")
    print("\n4. Gesture controls:")
    print("   - PINCH: Select 3D object")
    print("   - PINCH & MOVE: Zoom in/out")
    print("   - CLOSED FIST: Rotate model")
    print("   - SWIPE: Navigate")
    print("   - OPEN HAND: Reset view")
    print("=" * 60)

def main():
    """Main setup function"""
    print("=" * 60)
    print("TOUCHLESS 3D GESTURE CONTROL SYSTEM - SETUP")
    print("=" * 60)
    
    # Print system info
    print_system_info()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    dependencies_ok = check_dependencies()
    
    # Install missing dependencies
    if not dependencies_ok:
        print("\nSome dependencies are missing. Installing...")
        if not install_dependencies():
            print("\nERROR: Failed to install dependencies")
            sys.exit(1)
    
    # Check webcam
    if not check_webcam():
        print("\nWARNING: No webcam detected. The system may not work properly.")
        print("You can still run the application, but gesture detection will be limited.")
    
    # Setup project structure
    if not setup_project_structure():
        print("\nERROR: Failed to setup project structure")
        sys.exit(1)
    
    # Create sample model
    create_sample_model()
    
    # Print success message
    print("\n" + "=" * 60)
    print("SETUP COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    
    # Print usage instructions
    print_usage_instructions()
    
    print("\nThe Touchless 3D Gesture Control System is now ready to use!")
    print("Run 'python src/main.py' to start the application.")
    print("\nProject by Project Developer")
    print("Academic Institution")

if __name__ == "__main__":
    main()