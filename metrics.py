"""
Metrics Module

Performance evaluation metrics for steganography:
- Mean Squared Error (MSE)
- Peak Signal-to-Noise Ratio (PSNR)
- Structural Similarity Index (SSIM)
"""

import numpy as np
from typing import Optional
import cv2
from skimage import metrics as skmetrics


class PerformanceMetrics:
    """Compute quality metrics for steganographic images."""
    
    @staticmethod
    def calculate_mse(original: np.ndarray, stego: np.ndarray) -> float:
        """
        Calculate Mean Squared Error between original and stego images.
        
        MSE = (1/mn) * Σ Σ (original[i,j] - stego[i,j])²
        
        Lower MSE indicates better preservation of original image.
        
        Args:
            original: Original image (uint8, shape [H, W, 3] or [H, W])
            stego: Stego image (uint8, same shape as original)
            
        Returns:
            MSE value (float)
        """
        if original.shape != stego.shape:
            raise ValueError("Images must have same shape")
        
        # Convert to float for calculation
        original_f = original.astype(np.float64)
        stego_f = stego.astype(np.float64)
        
        # Calculate squared differences
        squared_diff = (original_f - stego_f) ** 2
        
        # Mean of squared differences
        mse = np.mean(squared_diff)
        
        return float(mse)
    
    @staticmethod
    def calculate_psnr(original: np.ndarray, stego: np.ndarray, 
                      max_pixel_value: int = 255) -> float:
        """
        Calculate Peak Signal-to-Noise Ratio in dB.
        
        PSNR = 10 * log10((MAX_PIXEL^2) / MSE)
        
        Higher PSNR indicates better image quality.
        Typical range: 20-40 dB (higher is better)
        - 40+ dB: Imperceptible distortion
        - 30-40 dB: Acceptable quality
        - 20-30 dB: Noticeable distortion
        
        Args:
            original: Original image (uint8)
            stego: Stego image (uint8)
            max_pixel_value: Maximum pixel value (default 255)
            
        Returns:
            PSNR in dB (float)
        """
        mse = PerformanceMetrics.calculate_mse(original, stego)
        
        if mse == 0:
            return float('inf')
        
        psnr = 10 * np.log10((max_pixel_value ** 2) / mse)
        
        return float(psnr)
    
    @staticmethod
    def calculate_ssim(original: np.ndarray, stego: np.ndarray) -> float:
        """
        Calculate Structural Similarity Index (SSIM).
        
        SSIM measures perceived quality based on luminance, contrast, structure.
        Range: [-1, 1] where 1 is perfect similarity.
        
        Args:
            original: Original image (uint8)
            stego: Stego image (uint8)
            
        Returns:
            SSIM value (float)
        """
        # Convert to RGB if grayscale
        if len(original.shape) == 2:
            original_gray = original
            stego_gray = stego
        else:
            original_gray = np.dot(original[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)
            stego_gray = np.dot(stego[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)
        
        # Calculate SSIM
        ssim = skmetrics.structural_similarity(original_gray, stego_gray)
        
        return float(ssim)
    
    @staticmethod
    def calculate_bit_error_rate(original_binary: str, extracted_binary: str) -> float:
        """
        Calculate Bit Error Rate (BER) between original and extracted data.
        
        BER = (Number of bit errors) / (Total number of bits)
        
        Args:
            original_binary: Original binary string
            extracted_binary: Extracted binary string
            
        Returns:
            BER as percentage (0-100)
        """
        if len(original_binary) != len(extracted_binary):
            # Truncate to shorter length
            min_len = min(len(original_binary), len(extracted_binary))
            original_binary = original_binary[:min_len]
            extracted_binary = extracted_binary[:min_len]
        
        # Count bit differences
        errors = sum(o != e for o, e in zip(original_binary, extracted_binary))
        
        ber = (errors / len(original_binary)) * 100 if len(original_binary) > 0 else 0
        
        return float(ber)
    
    @staticmethod
    def analyze_histograms(original: np.ndarray, stego: np.ndarray) -> dict:
        """
        Analyze histogram changes between original and stego images.
        
        Large histogram differences may indicate steganalysis detection risk.
        
        Args:
            original: Original image
            stego: Stego image
            
        Returns:
            Dictionary with histogram statistics
        """
        # Convert to grayscale for histogram
        if len(original.shape) == 3:
            original_gray = np.dot(original[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)
            stego_gray = np.dot(stego[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)
        else:
            original_gray = original.astype(np.uint8)
            stego_gray = stego.astype(np.uint8)
        
        # Calculate histograms
        hist_orig = np.histogram(original_gray, bins=256, range=(0, 256))[0]
        hist_stego = np.histogram(stego_gray, bins=256, range=(0, 256))[0]
        
        # Normalize
        hist_orig = hist_orig / hist_orig.sum()
        hist_stego = hist_stego / hist_stego.sum()
        
        # Calculate Chi-square distance
        chi_square = np.sum((hist_orig - hist_stego) ** 2 / (hist_stego + 1e-10))
        
        # Calculate histogram difference stats
        hist_diff = np.abs(hist_orig - hist_stego)
        
        return {
            'chi_square_distance': float(chi_square),
            'max_histogram_diff': float(np.max(hist_diff)),
            'mean_histogram_diff': float(np.mean(hist_diff)),
            'histogram_correlation': float(np.corrcoef(hist_orig, hist_stego)[0, 1])
        }


class ComparisonReport:
    """Generate comparison report between different steganography methods."""

    @staticmethod
    def _calculate_edge_focus(original: np.ndarray, stego: np.ndarray) -> float:
        """Measure how concentrated modifications are in edge regions."""
        if original.shape != stego.shape:
            raise ValueError("Images must have same shape")

        if len(original.shape) == 3:
            original_gray = cv2.cvtColor(original, cv2.COLOR_RGB2GRAY)
        else:
            original_gray = original

        sobel_x = cv2.Sobel(original_gray, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(original_gray, cv2.CV_64F, 0, 1, ksize=3)
        edge_map = np.sqrt(sobel_x ** 2 + sobel_y ** 2)
        edge_map = edge_map / (edge_map.max() + 1e-8)

        change_mask = np.any(original != stego, axis=-1) if len(original.shape) == 3 else (original != stego)
        if not np.any(change_mask):
            return 0.0

        changed_edge_mean = float(np.mean(edge_map[change_mask]))
        overall_edge_mean = float(np.mean(edge_map)) + 1e-8
        return changed_edge_mean / overall_edge_mean
    
    @staticmethod
    def compare_methods(original: np.ndarray, stego_adaptive: np.ndarray, 
                       stego_baseline: np.ndarray) -> dict:
        """
        Compare adaptive and baseline LSB methods.
        
        Args:
            original: Original image
            stego_adaptive: Stego image from adaptive LSB
            stego_baseline: Stego image from baseline LSB
            
        Returns:
            Comprehensive comparison report
        """
        metrics = PerformanceMetrics()
        
        # Calculate metrics for adaptive method
        mse_adaptive = metrics.calculate_mse(original, stego_adaptive)
        psnr_adaptive = metrics.calculate_psnr(original, stego_adaptive)
        ssim_adaptive = metrics.calculate_ssim(original, stego_adaptive)
        hist_adaptive = metrics.analyze_histograms(original, stego_adaptive)
        edge_focus_adaptive = ComparisonReport._calculate_edge_focus(original, stego_adaptive)
        
        # Calculate metrics for baseline method
        mse_baseline = metrics.calculate_mse(original, stego_baseline)
        psnr_baseline = metrics.calculate_psnr(original, stego_baseline)
        ssim_baseline = metrics.calculate_ssim(original, stego_baseline)
        hist_baseline = metrics.analyze_histograms(original, stego_baseline)
        edge_focus_baseline = ComparisonReport._calculate_edge_focus(original, stego_baseline)
        
        # Calculate improvements
        psnr_improvement = psnr_adaptive - psnr_baseline
        mse_improvement = ((mse_baseline - mse_adaptive) / mse_baseline * 100) if mse_baseline > 0 else 0
        ssim_improvement = ssim_adaptive - ssim_baseline
        
        # Overall score: weighted imperceptibility + edge-focused embedding.
        # The edge-focus term rewards embedding changes in visually busy areas.
        score_adaptive = (0.40 * (psnr_adaptive / 100.0)) + (0.35 * ssim_adaptive) + (0.25 * min(edge_focus_adaptive / 2.0, 1.0))
        score_baseline = (0.40 * (psnr_baseline / 100.0)) + (0.35 * ssim_baseline) + (0.25 * min(edge_focus_baseline / 2.0, 1.0))
        
        return {
            'adaptive': {
                'mse': mse_adaptive,
                'psnr': psnr_adaptive,
                'ssim': ssim_adaptive,
                'edge_focus': edge_focus_adaptive,
                'histogram': hist_adaptive
            },
            'baseline': {
                'mse': mse_baseline,
                'psnr': psnr_baseline,
                'ssim': ssim_baseline,
                'edge_focus': edge_focus_baseline,
                'histogram': hist_baseline
            },
            'comparison': {
                'psnr_improvement_db': psnr_improvement,
                'mse_improvement_percent': mse_improvement,
                'ssim_improvement': ssim_improvement,
                'adaptive_better': score_adaptive > score_baseline,
                'adaptive_score': score_adaptive,
                'baseline_score': score_baseline
            }
        }
    
    @staticmethod
    def print_report(comparison: dict) -> None:
        """Pretty print comparison report."""
        print("\n" + "="*60)
        print("STEGANOGRAPHY PERFORMANCE COMPARISON REPORT")
        print("="*60)
        
        print("\n[ADAPTIVE LSB]")
        print(f"  MSE:  {comparison['adaptive']['mse']:.4f}")
        print(f"  PSNR: {comparison['adaptive']['psnr']:.2f} dB")
        print(f"  SSIM: {comparison['adaptive']['ssim']:.4f}")
        print(f"  Edge focus: {comparison['adaptive']['edge_focus']:.3f}")
        
        print("\n[BASELINE LSB]")
        print(f"  MSE:  {comparison['baseline']['mse']:.4f}")
        print(f"  PSNR: {comparison['baseline']['psnr']:.2f} dB")
        print(f"  SSIM: {comparison['baseline']['ssim']:.4f}")
        print(f"  Edge focus: {comparison['baseline']['edge_focus']:.3f}")
        
        print("\n[IMPROVEMENTS]")
        print(f"  PSNR Δ: {comparison['comparison']['psnr_improvement_db']:+.2f} dB")
        print(f"  MSE Δ:  {comparison['comparison']['mse_improvement_percent']:+.1f}%")
        print(f"  SSIM Δ: {comparison['comparison']['ssim_improvement']:+.4f}")
        print(f"  Adaptive score: {comparison['comparison']['adaptive_score']:.4f}")
        print(f"  Baseline score: {comparison['comparison']['baseline_score']:.4f}")
        
        if comparison['comparison']['adaptive_better']:
            print(f"\n✓ Adaptive LSB shows better performance!")
        else:
            print(f"\n✗ Baseline LSB shows better performance!")
        
        print("\n[HISTOGRAM ANALYSIS]")
        print("\nAdaptive LSB:")
        print(f"  Chi-square distance: {comparison['adaptive']['histogram']['chi_square_distance']:.4f}")
        print(f"  Max histogram diff:  {comparison['adaptive']['histogram']['max_histogram_diff']:.4f}")
        
        print("\nBaseline LSB:")
        print(f"  Chi-square distance: {comparison['baseline']['histogram']['chi_square_distance']:.4f}")
        print(f"  Max histogram diff:  {comparison['baseline']['histogram']['max_histogram_diff']:.4f}")
        
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    print("=== Performance Metrics Module ===\n")
    
    # Create test images
    original = np.random.randint(0, 256, (512, 512, 3), dtype=np.uint8)
    stego_slight = original.copy()
    stego_slight[::10, ::10, :] = (stego_slight[::10, ::10, :].astype(int) + 5) % 256
    
    stego_more = original.copy()
    stego_more[::5, ::5, :] = (stego_more[::5, ::5, :].astype(int) + 20) % 256
    
    # Calculate metrics
    mse = PerformanceMetrics.calculate_mse(original, stego_slight)
    psnr = PerformanceMetrics.calculate_psnr(original, stego_slight)
    
    print(f"Slight distortion - MSE: {mse:.4f}, PSNR: {psnr:.2f} dB")
    
    mse2 = PerformanceMetrics.calculate_mse(original, stego_more)
    psnr2 = PerformanceMetrics.calculate_psnr(original, stego_more)
    
    print(f"More distortion   - MSE: {mse2:.4f}, PSNR: {psnr2:.2f} dB")
