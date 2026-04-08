"""
Adaptive LSB Steganography Module

Implements adaptive LSB embedding and extraction that intelligently
embeds 2 bits in edge regions and 1 bit in smooth regions.
"""

import numpy as np
from typing import Tuple, Optional
from image_processor import ImageProcessor
from aes_crypto import Binary


class AdaptiveLSB:
    """
    Adaptive Least Significant Bit steganography.
    
    Embeds data by:
    - 1 bit per pixel channel in edge regions
    - 0 bits per pixel channel in smooth regions
    
    This approach minimizes visual distortion while maximizing capacity.
    """
    
    def __init__(self, image_processor: ImageProcessor, edge_threshold: float = 0.4, strong_edge_threshold: float = 0.7):
        """
        Initialize adaptive LSB embedder.
        
        Args:
            image_processor: ImageProcessor instance with loaded image
            edge_threshold: Threshold for edge classification
            strong_edge_threshold: Threshold for strong edge classification (kept for compatibility)
        """
        self.image_processor = image_processor
        self.edge_threshold = edge_threshold
        self.strong_edge_threshold = strong_edge_threshold
        
        # Get region classification
        self.region_map = image_processor.get_region_classification(edge_threshold)
        self.edge_map = image_processor.get_edge_map()
        
        # Store embedding indices and bits per pixel for extraction
        self.embedding_info = None

    def _get_bits_per_pixel(self, y: int, x: int) -> int:
        """Return embedding depth for a pixel based on edge strength."""
        strength = float(self.edge_map[y, x])
        if strength >= self.edge_threshold:
            return 1
        return 0
    
    def embed(self, binary_data: str, seed: int = 42) -> Tuple[np.ndarray, dict]:
        """
        Embed binary data into image using adaptive LSB.
        
        Args:
            binary_data: Binary string to embed (e.g., '010110...')
            seed: Random seed for pseudo-random pixel ordering (for security)
            
        Returns:
            Tuple of (stego_image, embedding_info)
            - stego_image: Image with embedded data
            - embedding_info: Metadata for extraction
        """
        stego_image = self.image_processor.get_image().copy()
        
        # Convert to BGR for OpenCV compatibility
        stego_image_bgr = stego_image[:, :, ::-1].copy()
        
        height, width = stego_image.shape[:2]
        
        # Generate pseudo-random pixel order
        np.random.seed(seed)
        pixel_indices = np.random.permutation(height * width)
        
        # Track embedding progress
        bit_index = 0
        total_bits = len(binary_data)
        
        embedding_log = []
        
        # Embed bits into pixels
        for linear_idx in pixel_indices:
            if bit_index >= total_bits:
                break
            
            y, x = divmod(linear_idx, width)
            bits_per_pixel = self._get_bits_per_pixel(y, x)
            if bits_per_pixel == 0:
                continue

            is_edge = bits_per_pixel == 1
            channels_to_use = 3  # Use all RGB channels
            
            total_bits_in_pixel = bits_per_pixel * channels_to_use
            
            # Extract bits for this pixel
            if bit_index + total_bits_in_pixel <= total_bits:
                bits_to_embed = binary_data[bit_index:bit_index + total_bits_in_pixel]
            else:
                # Pad remaining bits
                bits_to_embed = binary_data[bit_index:]
                bits_to_embed = bits_to_embed.ljust(total_bits_in_pixel, '0')
            
            # Embed bits into each channel
            bit_sub_idx = 0
            for channel in range(channels_to_use):
                channel_bits = bits_to_embed[bit_sub_idx:bit_sub_idx + bits_per_pixel]
                bit_sub_idx += bits_per_pixel
                
                # Get current pixel value
                pixel_val = stego_image_bgr[y, x, channel]
                
                # Standard LSB on edge pixels only.
                bit = int(channel_bits[0])
                stego_image_bgr[y, x, channel] = (pixel_val & 0xFE) | bit
                
                embedding_log.append({
                    'position': (y, x, channel),
                    'bits': int(channel_bits, 2),
                    'bits_count': bits_per_pixel,
                    'is_edge': is_edge
                })
            
            bit_index += total_bits_in_pixel
        
        # Prepare embedding info for extraction
        embedding_info = {
            'total_bits': total_bits,
            'seed': seed,
            'edge_threshold': self.edge_threshold,
            'strong_edge_threshold': self.strong_edge_threshold,
            'data_bits_embedded': bit_index,
            'embedding_log': embedding_log
        }
        
        self.embedding_info = embedding_info
        
        # Convert back to RGB
        stego_image_rgb = stego_image_bgr[:, :, ::-1]
        self.image_processor.set_stego_image(stego_image_rgb)
        
        return stego_image_rgb, embedding_info
    
    def extract(self, stego_image: np.ndarray, embedding_info: dict, 
                seed: Optional[int] = None) -> str:
        """
        Extract binary data from stego image using adaptive LSB.
        
        Args:
            stego_image: Stego image with embedded data
            embedding_info: Metadata from embedding
            seed: Random seed (if None, uses seed from embedding_info)
            
        Returns:
            Binary string of extracted data
        """
        if seed is None:
            seed = embedding_info['seed']
        
        # Convert to BGR
        stego_bgr = stego_image[:, :, ::-1].copy()
        
        height, width = stego_image.shape[:2]
        
        # Generate same pseudo-random pixel order
        np.random.seed(seed)
        pixel_indices = np.random.permutation(height * width)
        
        extracted_bits = []
        total_bits_target = embedding_info['total_bits']
        bits_extracted = 0
        
        # Extract bits from pixels
        for linear_idx in pixel_indices:
            if bits_extracted >= total_bits_target:
                break
            
            y, x = divmod(linear_idx, width)
            bits_per_pixel = self._get_bits_per_pixel(y, x)
            if bits_per_pixel == 0:
                continue

            channels_to_use = 3
            
            # Extract bits from channels
            for channel in range(channels_to_use):
                if bits_extracted >= total_bits_target:
                    break
                
                pixel_val = stego_bgr[y, x, channel]
                
                # Extract 1 LSB from edge pixels only.
                bit = pixel_val & 0x01
                extracted_bits.append(str(bit))
                bits_extracted += 1
        
        return ''.join(extracted_bits)


class BaselineLSB:
    """
    Standard LSB steganography for comparison.
    
    Embeds 1 bit uniformly across all pixel channels.
    """
    
    def __init__(self, image_processor: ImageProcessor):
        """Initialize baseline LSB embedder."""
        self.image_processor = image_processor
        self.embedding_info = None
    
    def embed(self, binary_data: str, seed: int = 42) -> Tuple[np.ndarray, dict]:
        """
        Embed binary data using standard LSB.
        
        Args:
            binary_data: Binary string to embed
            seed: Random seed for pixel ordering
            
        Returns:
            Tuple of (stego_image, embedding_info)
        """
        stego_image = self.image_processor.get_image().copy()
        stego_image_bgr = stego_image[:, :, ::-1].copy()
        
        height, width = stego_image.shape[:2]
        
        # Generate pseudo-random pixel order
        np.random.seed(seed)
        pixel_indices = np.random.permutation(height * width)
        
        bit_index = 0
        total_bits = len(binary_data)
        
        # Embed bits sequentially
        for linear_idx in pixel_indices:
            if bit_index >= total_bits:
                break
            
            y, x = divmod(linear_idx, width)
            
            # Process all 3 channels
            for channel in range(3):
                if bit_index >= total_bits:
                    break
                
                bit = int(binary_data[bit_index])
                pixel_val = stego_image_bgr[y, x, channel]
                
                # Replace LSB
                stego_image_bgr[y, x, channel] = (pixel_val & 0xFE) | bit
                
                bit_index += 1
        
        embedding_info = {
            'total_bits': total_bits,
            'seed': seed,
            'data_bits_embedded': bit_index,
            'method': 'baseline_lsb'
        }
        
        self.embedding_info = embedding_info
        stego_image_rgb = stego_image_bgr[:, :, ::-1]
        self.image_processor.set_stego_image(stego_image_rgb)
        
        return stego_image_rgb, embedding_info
    
    def extract(self, stego_image: np.ndarray, embedding_info: dict,
                seed: Optional[int] = None) -> str:
        """
        Extract binary data using standard LSB.
        
        Args:
            stego_image: Stego image with embedded data
            embedding_info: Metadata from embedding
            seed: Random seed
            
        Returns:
            Binary string
        """
        if seed is None:
            seed = embedding_info['seed']
        
        stego_bgr = stego_image[:, :, ::-1].copy()
        height, width = stego_image.shape[:2]
        
        np.random.seed(seed)
        pixel_indices = np.random.permutation(height * width)
        
        extracted_bits = []
        total_bits_target = embedding_info['total_bits']
        bits_extracted = 0
        
        for linear_idx in pixel_indices:
            if bits_extracted >= total_bits_target:
                break
            
            y, x = divmod(linear_idx, width)
            
            for channel in range(3):
                if bits_extracted >= total_bits_target:
                    break
                
                pixel_val = stego_bgr[y, x, channel]
                bit = pixel_val & 0x01
                extracted_bits.append(str(bit))
                bits_extracted += 1
        
        return ''.join(extracted_bits)


if __name__ == "__main__":
    print("=== Adaptive LSB Module ===\n")
    
    from image_processor import ImageProcessor
    
    # Create test image
    image_path, _ = ImageProcessor.create_synthetic_image()
    
    # Process image
    processor = ImageProcessor(image_path)
    capacity = processor.get_embedding_capacity()
    print(f"Embedding capacity: {capacity['total_capacity_bytes']} bytes")
    
    # Test adaptive LSB
    message = "Hello World! Testing Adaptive LSB Steganography."
    binary_msg = Binary.bytes_to_binary_string(message.encode())
    
    print(f"\nTest message: {message}")
    print(f"Message length: {len(message)} bytes")
    print(f"Binary length: {len(binary_msg)} bits")
    
    adaptive = AdaptiveLSB(processor, edge_threshold=0.4)
    stego_adaptive, info_adaptive = adaptive.embed(binary_msg)
    
    print(f"\nAdaptive LSB embedded successfully")
    print(f"Bits embedded: {info_adaptive['data_bits_embedded']}")
    
    extracted_adaptive = adaptive.extract(stego_adaptive, info_adaptive)
    extracted_msg = Binary.binary_string_to_bytes(extracted_adaptive[:len(binary_msg)]).decode(errors='ignore')
    print(f"Extracted message: {extracted_msg[:len(message)]}")
    
    # Test baseline LSB
    print(f"\n--- Baseline LSB ---")
    baseline = BaselineLSB(processor)
    stego_baseline, info_baseline = baseline.embed(binary_msg)
    
    print(f"Baseline LSB embedded successfully")
    print(f"Bits embedded: {info_baseline['data_bits_embedded']}")
    
    extracted_baseline = baseline.extract(stego_baseline, info_baseline)
    extracted_msg_baseline = Binary.binary_string_to_bytes(extracted_baseline[:len(binary_msg)]).decode(errors='ignore')
    print(f"Extracted message: {extracted_msg_baseline[:len(message)]}")
