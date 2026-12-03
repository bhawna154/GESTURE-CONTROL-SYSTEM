# User Manual: Touchless 3D Gesture Control System

## Table of Contents
1. [Introduction](#introduction)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Getting Started](#getting-started)
5. [Gesture Controls](#gesture-controls)
6. [3D Model Interaction](#3d-model-interaction)
7. [Application Features](#application-features)
8. [Troubleshooting](#troubleshooting)
9. [FAQs](#faqs)

## Introduction

Welcome to the Touchless 3D Gesture Control System! This innovative software enables you to interact with 3D models using hand gestures captured by a standard webcam, eliminating the need for physical contact with input devices. Ideal for sterile environments, hazardous workplaces, and interactive educational settings.

### Key Benefits
- **Infection-Free**: No physical contact required
- **Intuitive**: Natural hand gestures for 3D manipulation
- **Cost-Effective**: Works with standard webcams
- **Versatile**: Suitable for medical, industrial, and educational applications

## System Requirements

### Minimum Requirements
- **Operating System**: Windows 10, macOS 10.15+, or Ubuntu 18.04+
- **Processor**: Intel Core i5 or equivalent (4 cores)
- **Memory**: 8 GB RAM
- **Storage**: 2 GB available space
- **Webcam**: Standard USB webcam (720p resolution minimum)
- **Graphics**: OpenGL 3.3 compatible GPU

### Recommended Requirements
- **Processor**: Intel Core i7 or equivalent (8 cores)
- **Memory**: 16 GB RAM
- **Webcam**: 1080p or higher resolution
- **Graphics**: Dedicated GPU with 2GB VRAM

### Software Requirements
- **Python**: 3.8 or higher
- **pip**: Latest version
- **Internet Connection**: For initial dependency installation

## Installation

### Step 1: Download the Project
```bash
# Clone the repository or download the zip file
git clone <repository-url>
cd touchless-gesture-control
```

### Step 2: Run Setup Script
```bash
# Make setup script executable (Linux/macOS)
chmod +x setup.py

# Run setup
python setup.py
```

The setup script will:
1. Check Python version compatibility
2. Install required dependencies
3. Test webcam connectivity
4. Create necessary directories
5. Generate a sample 3D model

### Step 3: Manual Installation (Alternative)
If the setup script fails, install dependencies manually:
```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
# Run test script
python test_system.py
```

## Getting Started

### Launching the Application
```bash
# Navigate to project directory
cd touchless-gesture-control

# Start the application
python src/main.py
```

### First-Time Setup
1. **Camera Calibration**: Ensure your webcam is properly positioned
   - Place camera at eye level or slightly above
   - Ensure good lighting (avoid backlighting)
   - Clear background recommended

2. **Gesture Zone**: When the application starts, you'll see a green rectangle
   - This is the optimal gesture detection area
   - Keep your hand within this zone for best results

3. **System Check**: The application performs automatic checks:
   - Camera connectivity ✓
   - Gesture detector initialization ✓
   - 3D visualization startup ✓

## Gesture Controls

### Basic Gestures

#### 1. Pinch Gesture
- **Gesture**: Bring thumb and index finger together
- **Action**: Select or grab 3D object
- **Visual Feedback**: Blue highlight on selected object
- **Tips**:
  - Make clear, deliberate pinch motion
  - Hold for 0.5 seconds for selection
  - Release to deselect

#### 2. Pinch & Move Gesture
- **Gesture**: Pinch fingers together and move hand forward/backward
- **Action**: Zoom in/out on 3D model
- **Visual Feedback**: Model scales appropriately
- **Tips**:
  - Move hand toward camera to zoom in
  - Move hand away from camera to zoom out
  - Small movements for precise control

#### 3. Closed Fist Gesture
- **Gesture**: Make a closed fist
- **Action**: Rotate 3D model
- **Visual Feedback**: Model rotates in hand direction
- **Tips**:
  - Move hand left/right for horizontal rotation
  - Move hand up/down for vertical rotation
  - Circular motion for free rotation

#### 4. Hand Swipe Gesture
- **Gesture**: Open hand moving left or right
- **Action**: Navigate between views or pages
- **Visual Feedback**: Smooth transition between views
- **Tips**:
  - Fast swipe for quick navigation
  - Slow swipe for precise control
  - Can be used with other gestures

#### 5. Open Hand Gesture
- **Gesture**: Fully open hand with fingers spread
- **Action**: Reset view to default position
- **Visual Feedback**: Model returns to initial position
- **Tips**:
  - Hold for 1 second to confirm reset
  - Useful after extensive manipulation

### Advanced Gestures (Combination)

#### Zoom + Rotate
1. Start with pinch gesture to select object
2. Transition to closed fist while maintaining selection
3. Move hand to simultaneously zoom and rotate

#### Multi-Object Selection
1. Pinch to select first object
2. Swipe to navigate to next object
3. Pinch again to add to selection

## 3D Model Interaction

### Loading Models
The system supports various 3D model formats:
- **PLY** (.ply) - Recommended format
- **OBJ** (.obj) - Common 3D format
- **STL** (.stl) - 3D printing format
- **PCD** (.pcd) - Point cloud data

#### To Load a Model:
1. Place model file in the `models/` directory
2. Restart application or use load command
3. Default model loads automatically on startup

### Model Manipulation

#### Rotation
- **Horizontal**: Move fist left/right
- **Vertical**: Move fist up/down
- **Free Rotation**: Circular hand motion
- **Reset**: Open hand gesture

#### Zoom
- **Zoom In**: Move pinched hand toward camera
- **Zoom Out**: Move pinched hand away from camera
- **Fine Control**: Small hand movements
- **Reset**: Open hand gesture

#### Pan (Translation)
- **Left/Right**: Swipe gesture
- **Up/Down**: Not directly supported (use rotation)
- **Reset**: Open hand gesture

#### Selection
- **Single Object**: Pinch gesture
- **Multiple Objects**: Sequential pinches
- **Deselect**: Release pinch or reset

### View Modes
- **Wireframe**: Press 'W' key
- **Solid**: Press 'S' key
- **Point Cloud**: Press 'P' key
- **Textured**: Press 'T' key (if model has textures)

## Application Features

### Display Overlays

#### 1. Gesture Zone Indicator
- Green rectangle showing optimal detection area
- Adjusts based on camera resolution
- Provides visual feedback for hand positioning

#### 2. FPS Counter
- Real-time frames per second display
- Located in top-left corner
- Helps monitor system performance

#### 3. Gesture Status
- Current detected gesture displayed
- Located in top-right corner
- Color-coded feedback (green = active)

#### 4. Help Overlay
- Toggle with 'H' key
- Shows gesture controls and keyboard shortcuts
- Semi-transparent for minimal obstruction

#### 5. Debug Information
- Toggle with 'D' key
- Shows technical details for troubleshooting
- Includes performance metrics

### Keyboard Shortcuts

| Key | Function | Description |
|-----|----------|-------------|
| **H** | Toggle Help | Show/hide help overlay |
| **D** | Toggle Debug | Show/hide debug information |
| **R** | Reset View | Reset 3D model to default position |
| **W** | Wireframe | Switch to wireframe view |
| **S** | Solid | Switch to solid view |
| **P** | Point Cloud | Switch to point cloud view |
| **T** | Textured | Switch to textured view (if available) |
| **L** | Load Model | Open model selection dialog |
| **ESC** or **Q** | Quit | Exit application |

### Performance Optimization

#### For Low-End Systems
1. Reduce camera resolution in `config.yaml`:
   ```yaml
   camera:
     width: 640
     height: 480
   ```

2. Disable visual effects:
   ```yaml
   visualization:
     show_coordinate_frame: false
     enable_lighting: false
   ```

3. Lower target FPS:
   ```yaml
   application:
     target_fps: 20
   ```

#### For High-End Systems
1. Increase camera resolution:
   ```yaml
   camera:
     width: 1920
     height: 1080
   ```

2. Enable advanced features:
   ```yaml
   visualization:
     enable_shadows: true
     enable_reflections: true
   ```

## Troubleshooting

### Common Issues

#### 1. Camera Not Detected
**Symptoms**: Black screen or "No camera" error
**Solutions**:
- Check physical connection
- Ensure camera is not being used by another application
- Try different USB port
- Update camera drivers
- Test with system camera app first

#### 2. Poor Gesture Detection
**Symptoms**: Gestures not recognized or false positives
**Solutions**:
- Improve lighting conditions
- Ensure hand is within green detection zone
- Make slower, more deliberate gestures
- Clean camera lens
- Adjust detection thresholds in config.yaml

#### 3. Low Frame Rate
**Symptoms**: Laggy response, low FPS counter
**Solutions**:
- Close other applications
- Reduce camera resolution
- Disable debug overlay (press D)
- Update graphics drivers
- Check system resource usage

#### 4. 3D Model Not Loading
**Symptoms**: Blank 3D window or error message
**Solutions**:
- Verify model file exists in `models/` directory
- Check file format compatibility
- Ensure model file is not corrupted
- Try sample model first

### Error Messages

#### "Failed to initialize camera"
- Check camera permissions
- Ensure camera is connected
- Restart application

#### "MediaPipe initialization failed"
- Verify MediaPipe installation: `pip show mediapipe`
- Update MediaPipe: `pip install --upgrade mediapipe`
- Check Python version compatibility

#### "Open3D visualization error"
- Verify OpenGL compatibility
- Update graphics drivers
- Try software rendering mode

### Log Files
Application logs are saved in `logs/` directory:
- `system.log`: General application logs
- `error.log`: Error messages and warnings
- `performance.log`: Performance metrics

## FAQs

### General Questions

**Q: Can I use this system with surgical gloves?**
A: Yes, the system works with most types of gloves. For best results with thick gloves, adjust detection thresholds in the configuration.

**Q: What's the maximum distance from the camera?**
A: Optimal range is 0.5 to 2 meters (1.5 to 6 feet). Beyond this, hand detection may become less accurate.

**Q: Can multiple users control the system simultaneously?**
A: The current version supports single-hand detection. Multi-user support is planned for future releases.

**Q: Is the system compatible with VR headsets?**
A: Not directly, but the architecture can be extended for VR integration. Contact support for custom solutions.

### Technical Questions

**Q: What programming language is used?**
A: Python 3.8+ with OpenCV, MediaPipe, and Open3D libraries.

**Q: Can I extend the system with custom gestures?**
A: Yes, the gesture detector module is designed for extension. See developer documentation.

**Q: How accurate is the gesture recognition?**
A: Under optimal conditions, accuracy exceeds 95%. Accuracy may vary based on lighting and camera quality.

**Q: What 3D model formats are supported?**
A: PLY, OBJ, STL, and PCD formats. PLY is recommended for best performance.

### Application Questions

**Q: Can I save my 3D model modifications?**
A: Currently, modifications are session-based. Export functionality is planned for future releases.

**Q: Is there a way to record gesture sessions?**
A: Not in the current version, but session recording is on the development roadmap.

**Q: Can I use the system for presentations?**
A: Yes, the system is excellent for interactive presentations. Use the demo mode for best results.

**Q: How do I report bugs or request features?**
A: Use the issue tracker in the repository or contact the development team directly.

## Support and Contact

### Getting Help
- **Documentation**: Check `docs/` directory for detailed guides
- **Community Forum**: Visit project repository discussions
- **Email Support**: [Project Email]
- **Issue Tracker**: GitHub issues for bug reports

### Contributing
We welcome contributions! See `CONTRIBUTING.md` for guidelines on:
- Code contributions
- Documentation improvements
- Bug reports
- Feature requests

### License
This project is open-source under the MIT License. See `LICENSE` file for details.

### Acknowledgments
- MediaPipe team for hand tracking technology
- Open3D community for 3D visualization tools
- Academic institution for support
- All contributors and testers

---

**Last Updated**: July 2026  
**Version**: 1.0  
**Contact**: [Project Maintainer]  
**Website**: [Project Repository]

---

*Note: This user manual is part of a Co-Op project on touchless gesture control systems.*