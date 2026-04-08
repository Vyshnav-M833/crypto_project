"""
Image Processing Module

Handles image loading, preprocessing, edge detection using Sobel operator,
and region classification for steganography.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from pathlib import Path


class ImageProcessor:
    """
    Image processing utilities for edge detection and adaptive embedding.
    
    Uses Sobel edge detection to classify pixels into edge/smooth regions
    for adaptive LSB steganography.
    """
    
    def __init__(self, image_path: str, normalize: bool = True):
        """
        Load and preprocess image.
        
        Args:
            image_path: Path to the image file
            normalize: Whether to normalize edge intensity [0, 1]
        """
        self.image_path = Path(image_path)
        self.original_image = cv2.imread(str(image_path))
        
        if self.original_image is None:
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Convert BGR (OpenCV) to RGB for display
        self.original_image_rgb = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
        
        # Store original dimensions
        self.height, self.width = self.original_image.shape[:2]
        
        # Convert to grayscale for edge detection
        self.grayscale = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2GRAY)
        
        # Compute edge map
        self.edge_map = self._compute_edge_map(normalize=normalize)
        
        # Storage for modified image
        self.stego_image = self.original_image.copy()
    
    def _compute_edge_map(self, normalize: bool = True) -> np.ndarray:
        """
        Compute edge intensity map using Sobel operator.
        
        Args:
            normalize: Whether to normalize to [0, 1]
            
        Returns:
            Edge intensity map
        """
        # Compute Sobel derivatives in X and Y directions
        sobel_x = cv2.Sobel(self.grayscale, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(self.grayscale, cv2.CV_64F, 0, 1, ksize=3)
        
        # Compute gradient magnitude
        edge_magnitude = np.sqrt(sobel_x**2 + sobel_y**2)
        
        if normalize:
            # Normalize to [0, 1]
            edge_map = edge_magnitude / (edge_magnitude.max() + 1e-8)
        else:
            edge_map = edge_magnitude
        
        return edge_map
    
    def get_region_classification(self, threshold: float = 0.5) -> np.ndarray:
        """
        Classify pixels into edge and smooth regions based on threshold.
        
        Args:
            threshold: Edge detection threshold [0, 1]
            
        Returns:
            Binary map (1 for edge, 0 for smooth)
        """
        return (self.edge_map > threshold).astype(np.uint8)
    
    def get_embedding_capacity(self, threshold: float = 0.5) -> dict:
        """
        Calculate embedding capacity based on region classification.
        
        Args:
            threshold: Edge detection threshold
            
        Returns:
            Dictionary with capacity statistics
        """
        regions = self.get_region_classification(threshold)
        channels = 3
        
        # Count pixels in each region
        edge_pixels = np.sum(regions == 1)
        smooth_pixels = np.sum(regions == 0)
        total_pixels = self.height * self.width
        
        # Calculate capacity (in bits)
        # Each pixel has 3 channels (RGB)
        edge_capacity = edge_pixels * channels * 2  # 2 bits per channel in edges
        smooth_capacity = smooth_pixels * channels * 1  # 1 bit per channel in smooth
        total_capacity = edge_capacity + smooth_capacity
        
        # Convert to bytes
        total_capacity_bytes = total_capacity // 8
        
        return {
            'edge_pixels': int(edge_pixels),
            'smooth_pixels': int(smooth_pixels),
            'total_pixels': int(total_pixels),
            'edge_capacity_bits': int(edge_capacity),
            'smooth_capacity_bits': int(smooth_capacity),
            'total_capacity_bits': int(total_capacity),
            'total_capacity_bytes': int(total_capacity_bytes),
            'edge_percentage': float(edge_pixels / total_pixels * 100),
            'smooth_percentage': float(smooth_pixels / total_pixels * 100)
        }
    
    def get_image(self) -> np.ndarray:
        """Return RGB image for display."""
        return self.original_image_rgb
    
    def get_grayscale(self) -> np.ndarray:
        """Return grayscale image."""
        return self.grayscale
    
    def get_edge_map(self) -> np.ndarray:
        """Return normalized edge intensity map."""
        return self.edge_map
    
    def get_edge_map_uint8(self) -> np.ndarray:
        """Return edge map as uint8 for visualization."""
        return (self.edge_map * 255).astype(np.uint8)
    
    def get_region_map(self, threshold: float = 0.5) -> np.ndarray:
        """Return binary region map (edge/smooth) as uint8."""
        return self.get_region_classification(threshold) * 255
    
    def get_stego_image(self) -> np.ndarray:
        """Return the stego image (with embedded data)."""
        return self.stego_image.copy()
    
    def set_stego_image(self, image: np.ndarray) -> None:
        """Set the stego image."""
        if image.shape != self.original_image.shape:
            raise ValueError("Stego image shape must match original image shape")
        self.stego_image = image.copy()
    
    def get_dimensions(self) -> Tuple[int, int]:
        """Return (height, width) of the image."""
        return self.height, self.width
    
    @staticmethod
    def create_synthetic_image(width: int = 512, height: int = 512) -> Tuple[str, np.ndarray]:
        """
        Create a synthetic test image with various patterns.
        
        Args:
            width: Image width
            height: Image height
            
        Returns:
            Tuple of (path_to_saved_image, numpy_array)
        """
        image = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add colored regions
        image[50:150, 50:150] = [255, 0, 0]  # Red square
        image[50:150, 200:300] = [0, 255, 0]  # Green square
        image[50:150, 350:450] = [0, 0, 255]  # Blue square
        
        # Add gradients
        for i in range(200, height):
            image[i, :, 0] = int(255 * (i - 200) / (height - 200))
        
        # Add text
        cv2.putText(image, "Steganography Test", (50, height - 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Save image
        test_path = "test_image.png"
        cv2.imwrite(test_path, image)
        
        return test_path, image


if __name__ == "__main__":
    print("=== Image Processing Module ===\n")
    
    # Create a synthetic test image
    image_path, test_image = ImageProcessor.create_synthetic_image()
    print(f"Created synthetic test image: {image_path}")
    
    # Process image
    processor = ImageProcessor(image_path)
    
    print(f"\nImage dimensions: {processor.get_dimensions()}")
    
    # Get capacity info
    capacity = processor.get_embedding_capacity(threshold=0.4)
    print(f"\nEmbedding Capacity (threshold=0.4):")
    print(f"  Edge pixels: {capacity['edge_pixels']} ({capacity['edge_percentage']:.1f}%)")
    print(f"  Smooth pixels: {capacity['smooth_pixels']} ({capacity['smooth_percentage']:.1f}%)")
    print(f"  Total capacity: {capacity['total_capacity_bytes']} bytes")
    
    print(f"\nEdge map computed successfully")
    print(f"Edge map shape: {processor.get_edge_map().shape}")
    print(f"Edge map range: [{processor.get_edge_map().min():.3f}, {processor.get_edge_map().max():.3f}]")
