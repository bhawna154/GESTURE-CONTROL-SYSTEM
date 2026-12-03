"""
3D Visualizer Module
Handles 3D model visualization and manipulation based on gesture input
"""

import open3d as o3d
import numpy as np
from typing import Optional, Tuple, List
import threading
import time
from enum import Enum

class ModelAction(Enum):
    """Enumeration of 3D model actions"""
    ROTATE = "rotate"
    ZOOM_IN = "zoom_in"
    ZOOM_OUT = "zoom_out"
    PAN = "pan"
    SELECT = "select"
    RESET = "reset"

class ThreeDVisualizer:
    """Manages 3D model visualization and interaction"""
    
    def __init__(self, 
                 window_width: int = 800,
                 window_height: int = 600,
                 background_color: Tuple[float, float, float] = (0.1, 0.1, 0.1)):
        """
        Initialize 3D visualizer
        
        Args:
            window_width: Window width in pixels
            window_height: Window height in pixels
            background_color: RGB background color (0-1 range)
        """
        self.window_width = window_width
        self.window_height = window_height
        self.background_color = background_color
        
        # Visualization components
        self.vis = None
        self.geometries = []
        self.current_model = None
        self.model_path = None
        
        # Interaction state
        self.is_rotating = False
        self.is_zooming = False
        self.is_panning = False
        self.is_model_loaded = False
        
        # Camera state
        self.camera_distance = 3.0
        self.camera_angles = np.array([0.0, 0.0, 0.0])  # yaw, pitch, roll
        self.camera_target = np.array([0.0, 0.0, 0.0])
        
        # Rotation sensitivity
        self.rotation_sensitivity = 0.5
        self.zoom_sensitivity = 0.1
        self.pan_sensitivity = 0.05
        
        # Model properties
        self.model_scale = 1.0
        self.model_color = np.array([0.7, 0.7, 0.9])  # Light blue
        
        # Threading for visualization
        self.vis_thread = None
        self.running = False
        
    def load_model(self, model_path: str) -> bool:
        """
        Load a 3D model from file
        
        Args:
            model_path: Path to 3D model file (PLY, OBJ, STL, etc.)
            
        Returns:
            True if model loaded successfully
        """
        try:
            print(f"Loading model from: {model_path}")
            
            # Try different file formats
            if model_path.endswith('.ply'):
                mesh = o3d.io.read_triangle_mesh(model_path)
            elif model_path.endswith('.obj'):
                mesh = o3d.io.read_triangle_mesh(model_path)
            elif model_path.endswith('.stl'):
                mesh = o3d.io.read_triangle_mesh(model_path)
            elif model_path.endswith('.pcd'):
                mesh = o3d.io.read_point_cloud(model_path)
            else:
                print(f"Unsupported file format: {model_path}")
                return False
            
            # Check if mesh is valid
            if mesh is None or (hasattr(mesh, 'vertices') and len(mesh.vertices) == 0):
                print("Failed to load model or model is empty")
                return False
            
            # Center and scale the model
            mesh = self._prepare_model(mesh)
            
            # Store model
            self.current_model = mesh
            self.model_path = model_path
            self.is_model_loaded = True
            
            print(f"Model loaded successfully")
            print(f"  Vertices: {len(mesh.vertices)}")
            print(f"  Triangles: {len(mesh.triangles)}" if hasattr(mesh, 'triangles') else "  Points: Point cloud")
            
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def _prepare_model(self, mesh) -> o3d.geometry.TriangleMesh:
        """
        Prepare model for visualization
        
        Args:
            mesh: Input mesh
            
        Returns:
            Prepared mesh
        """
        # Compute center and scale
        if hasattr(mesh, 'get_center'):
            center = mesh.get_center()
        else:
            vertices = np.asarray(mesh.vertices)
            center = vertices.mean(axis=0)
        
        # Translate to origin
        mesh.translate(-center)
        
        # Compute bounding box and scale
        if hasattr(mesh, 'get_axis_aligned_bounding_box'):
            bbox = mesh.get_axis_aligned_bounding_box()
            max_dim = np.max(bbox.get_max_bound() - bbox.get_min_bound())
        else:
            vertices = np.asarray(mesh.vertices)
            max_dim = np.max(np.ptp(vertices, axis=0))
        
        # Scale to unit size
        if max_dim > 0:
            scale = 2.0 / max_dim
            mesh.scale(scale, center=np.array([0, 0, 0]))
        
        # Add color if missing
        if not hasattr(mesh, 'vertex_colors') or len(mesh.vertex_colors) == 0:
            mesh.paint_uniform_color(self.model_color)
        
        # Compute normals for better rendering
        if hasattr(mesh, 'compute_vertex_normals'):
            mesh.compute_vertex_normals()
        
        return mesh
    
    def create_default_model(self) -> bool:
        """
        Create a default 3D model for demonstration
        
        Returns:
            True if model created successfully
        """
        try:
            print("Creating default 3D model...")
            
            # Create a simple 3D cube
            mesh = o3d.geometry.TriangleMesh.create_box(width=1.0, height=1.0, depth=1.0)
            mesh.compute_vertex_normals()
            mesh.paint_uniform_color(self.model_color)
            
            # Add some spheres for detail
            sphere1 = o3d.geometry.TriangleMesh.create_sphere(radius=0.2)
            sphere1.translate([0.5, 0.5, 0.5])
            sphere1.paint_uniform_color([0.9, 0.2, 0.2])
            sphere1.compute_vertex_normals()
            
            sphere2 = o3d.geometry.TriangleMesh.create_sphere(radius=0.15)
            sphere2.translate([-0.3, -0.3, 0.3])
            sphere2.paint_uniform_color([0.2, 0.9, 0.2])
            sphere2.compute_vertex_normals()
            
            # Combine geometries
            self.current_model = mesh + sphere1 + sphere2
            self.is_model_loaded = True
            
            print("Default model created successfully")
            return True
            
        except Exception as e:
            print(f"Error creating default model: {e}")
            return False
    
    def start_visualization(self):
        """Start 3D visualization window"""
        if self.vis_thread is not None and self.vis_thread.is_alive():
            print("Visualization already running")
            return
        
        self.running = True
        self.vis_thread = threading.Thread(target=self._visualization_loop)
        self.vis_thread.daemon = True
        self.vis_thread.start()
        print("3D visualization started")
    
    def _visualization_loop(self):
        """Main visualization loop"""
        try:
            # Create visualizer
            self.vis = o3d.visualization.Visualizer()
            self.vis.create_window(
                width=self.window_width,
                height=self.window_height,
                window_name="Touchless 3D Gesture Control"
            )
            
            # Set render options
            render_opt = self.vis.get_render_option()
            render_opt.background_color = np.array(self.background_color)
            render_opt.light_on = True
            render_opt.point_size = 3.0
            
            # Add coordinate frame
            coordinate_frame = o3d.geometry.TriangleMesh.create_coordinate_frame(size=0.5)
            self.vis.add_geometry(coordinate_frame)
            
            # Add model if loaded
            if self.is_model_loaded and self.current_model is not None:
                self.vis.add_geometry(self.current_model)
            
            # Main loop
            while self.running:
                # Update visualization
                if self.is_model_loaded and self.current_model is not None:
                    self.vis.update_geometry(self.current_model)
                
                # Poll events
                if not self.vis.poll_events():
                    break
                
                self.vis.update_renderer()
                time.sleep(0.01)  # 100 FPS limit
            
            # Cleanup
            self.vis.destroy_window()
            
        except Exception as e:
            print(f"Error in visualization loop: {e}")
        finally:
            self.running = False
    
    def apply_gesture_action(self, action: ModelAction, parameters: dict = None):
        """
        Apply gesture action to 3D model
        
        Args:
            action: Type of action to apply
            parameters: Additional parameters for the action
        """
        if not self.is_model_loaded or self.current_model is None:
            return
        
        if parameters is None:
            parameters = {}
        
        try:
            if action == ModelAction.ROTATE:
                self._rotate_model(parameters)
            elif action == ModelAction.ZOOM_IN:
                self._zoom_model(True, parameters)
            elif action == ModelAction.ZOOM_OUT:
                self._zoom_model(False, parameters)
            elif action == ModelAction.PAN:
                self._pan_model(parameters)
            elif action == ModelAction.SELECT:
                self._select_model(parameters)
            elif action == ModelAction.RESET:
                self._reset_view()
            
        except Exception as e:
            print(f"Error applying gesture action: {e}")
    
    def _rotate_model(self, parameters: dict):
        """Rotate model based on gesture"""
        if 'delta_x' in parameters and 'delta_y' in parameters:
            delta_x = parameters.get('delta_x', 0)
            delta_y = parameters.get('delta_y', 0)
            
            # Update camera angles
            self.camera_angles[0] += delta_x * self.rotation_sensitivity  # Yaw
            self.camera_angles[1] += delta_y * self.rotation_sensitivity  # Pitch
            
            # Apply rotation to model
            rotation_matrix = self._get_rotation_matrix()
            self.current_model.rotate(rotation_matrix, center=self.camera_target)
    
    def _zoom_model(self, zoom_in: bool, parameters: dict):
        """Zoom in/out on model"""
        if 'amount' in parameters:
            amount = parameters['amount']
        else:
            amount = 0.1
        
        if zoom_in:
            self.camera_distance *= (1.0 - amount * self.zoom_sensitivity)
        else:
            self.camera_distance *= (1.0 + amount * self.zoom_sensitivity)
        
        # Clamp camera distance
        self.camera_distance = max(0.5, min(self.camera_distance, 10.0))
    
    def _pan_model(self, parameters: dict):
        """Pan (translate) model"""
        if 'delta_x' in parameters and 'delta_y' in parameters:
            delta_x = parameters.get('delta_x', 0)
            delta_y = parameters.get('delta_y', 0)
            
            # Calculate pan vector
            pan_vector = np.array([
                delta_x * self.pan_sensitivity,
                -delta_y * self.pan_sensitivity,  # Invert Y for intuitive control
                0
            ])
            
            # Apply pan to model and camera target
            self.current_model.translate(pan_vector)
            self.camera_target += pan_vector
    
    def _select_model(self, parameters: dict):
        """Select/highlight part of model"""
        # This would require raycasting to select specific parts
        # For now, just change model color briefly
        if 'intensity' in parameters:
            intensity = parameters['intensity']
            
            # Create highlight color
            highlight_color = np.array([
                min(1.0, self.model_color[0] * intensity),
                min(1.0, self.model_color[1] * intensity),
                min(1.0, self.model_color[2] * intensity)
            ])
            
            self.current_model.paint_uniform_color(highlight_color)
    
    def _reset_view(self):
        """Reset view to initial state"""
        self.camera_distance = 3.0
        self.camera_angles = np.array([0.0, 0.0, 0.0])
        self.camera_target = np.array([0.0, 0.0, 0.0])
        
        # Reset model position if we have the original
        if self.model_path:
            self.load_model(self.model_path)
        elif self.current_model:
            # Recenter model
            self.current_model = self._prepare_model(self.current_model)
    
    def _get_rotation_matrix(self) -> np.ndarray:
        """Create rotation matrix from camera angles"""
        # Convert to rotation matrix (simplified)
        yaw, pitch, _ = self.camera_angles
        
        # Create rotation around Y axis (yaw)
        cos_yaw = np.cos(yaw)
        sin_yaw = np.sin(yaw)
        rotation_y = np.array([
            [cos_yaw, 0, sin_yaw],
            [0, 1, 0],
            [-sin_yaw, 0, cos_yaw]
        ])
        
        # Create rotation around X axis (pitch)
        cos_pitch = np.cos(pitch)
        sin_pitch = np.sin(pitch)
        rotation_x = np.array([
            [1, 0, 0],
            [0, cos_pitch, -sin_pitch],
            [0, sin_pitch, cos_pitch]
        ])
        
        # Combine rotations
        return rotation_x @ rotation_y
    
    def get_model_info(self) -> dict:
        """
        Get current model information
        
        Returns:
            Dictionary with model information
        """
        if not self.is_model_loaded or self.current_model is None:
            return {"status": "no_model"}
        
        info = {
            "status": "loaded",
            "model_path": self.model_path,
            "camera_distance": float(self.camera_distance),
            "camera_angles": self.camera_angles.tolist(),
            "camera_target": self.camera_target.tolist()
        }
        
        if hasattr(self.current_model, 'vertices'):
            vertices = np.asarray(self.current_model.vertices)
            info["vertex_count"] = len(vertices)
            info["bounds"] = {
                "min": vertices.min(axis=0).tolist(),
                "max": vertices.max(axis=0).tolist(),
                "center": vertices.mean(axis=0).tolist()
            }
        
        return info
    
    def stop_visualization(self):
        """Stop 3D visualization"""
        self.running = False
        if self.vis_thread is not None and self.vis_thread.is_alive():
            self.vis_thread.join(timeout=2.0)
        print("3D visualization stopped")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.stop_visualization()