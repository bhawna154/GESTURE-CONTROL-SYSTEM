# Installation Guide for Touchless 3D Gesture Control System

## Quick Start

### Option 1: Automated Setup (Recommended)
```bash
# Make the setup script executable
chmod +x setup.py

# Run the setup script
python3 setup.py
```

### Option 2: Manual Installation
```bash
# Install dependencies
python3 -m pip install -r requirements.txt

# Create necessary directories
mkdir -p models data logs

# Run tests to verify installation
python3 test_system.py
```

## System Requirements Verification

### 1. Check Python Version
```bash
python3 --version
```
**Required**: Python 3.8 or higher

### 2. Check Webcam
```bash
# macOS/Linux
ls /dev/video*

# Windows (PowerShell)
Get-PnpDevice -Class Camera
```

### 3. Verify Dependencies
```bash
# Check installed packages
python3 -c "import cv2, mediapipe, numpy; print('Dependencies check passed')"
```

## Detailed Installation Steps

### Step 1: Install Python Dependencies
```bash
# Core dependencies
python3 -m pip install opencv-python mediapipe open3d numpy

# Additional utilities
python3 -m pip install pyopengl pillow matplotlib scipy

# Development tools (optional)
python3 -m pip install pytest black flake8
```

### Step 2: Verify Installation

#### Test Camera Access
```python
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("Camera accessible ✓")
    cap.release()
else:
    print("Camera not accessible ✗")
```

#### Test MediaPipe
```python
import mediapipe as mp
print(f"MediaPipe version: {mp.__version__}")
```

#### Test Open3D
```python
import open3d as o3d
print(f"Open3D version: {o3d.__version__}")
```

### Step 3: Run the Application
```bash
# Start the main application
python3 src/main.py
```

## Troubleshooting Common Issues

### Issue 1: "ModuleNotFoundError" for dependencies
**Solution**:
```bash
# Install missing module
python3 -m pip install [module-name]

# Or install all requirements
python3 -m pip install -r requirements.txt
```

### Issue 2: Camera not detected
**Solutions**:
1. Check physical connection
2. Ensure no other application is using the camera
3. Try different USB port
4. Update camera drivers

### Issue 3: Permission errors on macOS/Linux
**Solution**:
```bash
# Grant camera permissions to terminal
# On macOS: System Preferences > Security & Privacy > Camera
# Add terminal app to allowed list

# On Linux:
sudo usermod -a -G video $USER
```

### Issue 4: OpenGL/Graphics issues
**Solution**:
```bash
# Install OpenGL utilities
# macOS
brew install glew

# Ubuntu/Debian
sudo apt-get install freeglut3-dev

# Fedora
sudo dnf install freeglut-devel
```

## Platform-Specific Instructions

### macOS
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and tools
brew install python3
brew install opencv
brew install glew

# Set up virtual environment (optional)
python3 -m venv venv
source venv/bin/activate
```

### Windows
1. Install Python from [python.org](https://python.org)
2. Add Python to PATH during installation
3. Open Command Prompt as Administrator
4. Run installation commands

### Linux (Ubuntu/Debian)
```bash
# Update package list
sudo apt update

# Install system dependencies
sudo apt install python3-pip python3-venv
sudo apt install libopencv-dev python3-opencv
sudo apt install freeglut3-dev

# Install Python packages
pip3 install -r requirements.txt
```

## Virtual Environment Setup (Recommended)

### Create Virtual Environment
```bash
# Create venv
python3 -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### Install in Virtual Environment
```bash
# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

## Testing the Installation

### Run Comprehensive Test
```bash
python3 test_system.py
```

### Expected Output
```
============================================================
TOUCHLESS 3D GESTURE CONTROL SYSTEM - TEST SUITE
============================================================
Testing system components and integration...

COMPONENT TESTS
============================================================

1. Testing project structure...
   ✓ requirements.txt - OK
   ✓ README.md - OK
   ✓ config.yaml - OK
   ✓ Project structure - OK

2. Testing Python version...
   ✓ Python 3.X.X - OK

3. Testing module imports...
   ✓ All modules imported successfully

============================================================
TEST SUMMARY: 6/6 tests passed
============================================================

✓ All component tests passed!
```

### Quick Function Test
```bash
# Test basic functionality
python3 -c "
from src.gesture_detector import GestureDetector
from src.camera_processor import CameraProcessor
from src.visualizer import ThreeDVisualizer

print('✓ GestureDetector imported')
print('✓ CameraProcessor imported')  
print('✓ ThreeDVisualizer imported')
print('\\nAll core components available ✓')
"
```

## Next Steps After Installation

1. **Run the application**: `python3 src/main.py`
2. **Position your webcam**: Eye level, good lighting
3. **Test gestures**: Start with pinch and fist gestures
4. **Adjust settings**: Modify `config.yaml` as needed
5. **Load custom models**: Place 3D files in `models/` directory

## Getting Help

If you encounter issues:
1. Check the `logs/` directory for error logs
2. Review the troubleshooting section above
3. Check online documentation
4. Contact project maintainers

## System Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Webcam connected and working
- [ ] Dependencies installed (`requirements.txt`)
- [ ] Project structure created
- [ ] Test script runs successfully
- [ ] Main application starts without errors
- [ ] Camera feed displays correctly
- [ ] 3D visualization window opens

---

**Note**: This system is designed for a Co-Op project on touchless gesture control systems.