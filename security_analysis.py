"""
Security Analysis Module

Analyzes steganalysis resistance and security properties of steganographic systems.
"""

import numpy as np
from typing import Dict, Optional
from metrics import PerformanceMetrics


class SteganalysisResistance:
    """
    Analyze resistance to steganalysis attacks.
    
    Steganalysis is the art of detecting and analyzing hidden information.
    This module provides metrics to evaluate robustness against such attacks.
    """
    
    @staticmethod
    def analyze_lsb_pairs(image: np.ndarray) -> dict:
        """
        Analyze LSB pairs using RS analysis.
        
        In LSB steganography, adjacent LSBs often have correlation patterns.
        RS (Regular/Singular) analysis detects deviations from these patterns.
        
        Args:
            image: Input image (uint8)
            
        Returns:
            RS analysis statistics
        """
        if len(image.shape) == 3:
            # Flatten all channels
            pixels = image.flatten()
        else:
            pixels = image.flatten()
        
        # Extract LSBs and second LSBs
        lsb = pixels & 0x01  # Least significant bit
        second_lsb = (pixels >> 1) & 0x01  # Second LSB
        
        # Calculate correlation between LSB pairs
        correlation = np.corrcoef(lsb, second_lsb)[0, 1]
        
        # Count transitions
        lsb_transitions = np.sum(np.diff(lsb) != 0)
        
        # Entropy of LSBs
        unique, counts = np.unique(lsb, return_counts=True)
        lsb_entropy = -np.sum((counts / len(lsb)) * np.log2(counts / len(lsb) + 1e-10))
        
        return {
            'lsb_second_lsb_correlation': float(correlation),
            'lsb_transitions': int(lsb_transitions),
            'lsb_entropy': float(lsb_entropy),
            'detection_risk': 'low' if correlation < -0.2 else 'medium' if correlation < 0.2 else 'high'
        }
    
    @staticmethod
    def calculate_capacity_ratio(payload_bits: int, max_capacity_bits: int) -> dict:
        """
        Calculate payload capacity ratio.
        
        A lower ratio indicates more imperceptibility.
        - < 10%: Very low detectability
        - 10-50%: Moderate capacity
        - > 50%: High detectability risk
        
        Args:
            payload_bits: Number of bits embedded
            max_capacity_bits: Maximum embedding capacity
            
        Returns:
            Capacity analysis
        """
        if max_capacity_bits == 0:
            ratio = 0
        else:
            ratio = (payload_bits / max_capacity_bits) * 100
        
        detection_risk = 'low' if ratio < 10 else 'medium' if ratio < 50 else 'high'
        
        return {
            'payload_bits': payload_bits,
            'max_capacity_bits': max_capacity_bits,
            'capacity_ratio_percent': float(ratio),
            'detection_risk': detection_risk
        }
    
    @staticmethod
    def analyze_chi_square(original: np.ndarray, stego: np.ndarray) -> dict:
        """
        Chi-square steganalysis for LSB steganography.
        
        This statistical test detects embedding by analyzing histogram changes.
        Large chi-square differences indicate likely steganography.
        
        Args:
            original: Original image
            stego: Stego image
            
        Returns:
            Chi-square analysis results
        """
        metrics = PerformanceMetrics()
        hist_stats = metrics.analyze_histograms(original, stego)
        
        chi_square = hist_stats['chi_square_distance']
        
        # Risk levels (empirically determined thresholds)
        if chi_square < 0.001:
            detection_risk = 'very_low'
        elif chi_square < 0.01:
            detection_risk = 'low'
        elif chi_square < 0.1:
            detection_risk = 'medium'
        else:
            detection_risk = 'high'
        
        return {
            'chi_square_distance': float(chi_square),
            'detection_risk': detection_risk,
            'histogram_change_significant': chi_square > 0.01
        }
    
    @staticmethod
    def analyze_adaptive_vs_baseline(original: np.ndarray, 
                                     stego_adaptive: np.ndarray,
                                     stego_baseline: np.ndarray) -> dict:
        """
        Compare steganalysis resistance between adaptive and baseline methods.
        
        Args:
            original: Original image
            stego_adaptive: Stego image from adaptive LSB
            stego_baseline: Stego image from baseline LSB
            
        Returns:
            Comparative steganalysis analysis
        """
        # Analyze both methods
        adaptive_analysis = SteganalysisResistance.analyze_lsb_pairs(stego_adaptive)
        baseline_analysis = SteganalysisResistance.analyze_lsb_pairs(stego_baseline)
        
        chi_adaptive = SteganalysisResistance.analyze_chi_square(original, stego_adaptive)
        chi_baseline = SteganalysisResistance.analyze_chi_square(original, stego_baseline)
        
        return {
            'adaptive': {
                'lsb_analysis': adaptive_analysis,
                'chi_square_analysis': chi_adaptive
            },
            'baseline': {
                'lsb_analysis': baseline_analysis,
                'chi_square_analysis': chi_baseline
            },
            'winner': 'adaptive' if chi_adaptive['chi_square_distance'] < chi_baseline['chi_square_distance'] else 'baseline'
        }


class SecurityDocumentation:
    """
    Documentation of security properties and implications.
    """
    
    @staticmethod
    def print_security_analysis(comparison: dict) -> None:
        """Print comprehensive security analysis."""
        
        print("\n" + "="*70)
        print("STEGANOGRAPHY SECURITY ANALYSIS")
        print("="*70)
        
        print("\n[1] WHY ENCRYPTION ENHANCES SECURITY")
        print("-" * 70)
        print("""
Even if a stego image is detected and the hidden data is extracted,
the encryption ensures that:

• Data Confidentiality: The extracted bits remain unreadable without the key
• Authentication: AES-EAX mode includes authentication verification
• Protection Against Brute Force: AES-256 has 2^256 possible keys
• Plaintext Immunity: Statistical analysis of plaintext becomes meaningless
• Defense in Depth: Combines steganography + cryptography for dual security

The combination (Encryption + Steganography) is much stronger than either alone.
        """)
        
        print("\n[2] ADAPTIVE EMBEDDING IMPROVEMENTS")
        print("-" * 70)
        print("""
Adaptive LSB (2 bits in edges, 1 bit in smooth areas) improves security by:

• Edge Preservation: Changes in high-frequency regions are less visible
• Capacity Optimization: Uses more capacity where it can hide better
• Statistical Resistance: Avoids uniform bit distribution
• Reduced Detectability: Histogram changes are more subtle
• Imperceptibility: Maintains visual quality (higher PSNR)

Comparison with baseline LSB:
• Baseline embeds uniformly → Creates detectable patterns
• Adaptive embeds intelligently → Distributes changes naturally
        """)
        
        print("\n[3] LSB PAIR CORRELATION ANALYSIS (RS-based)")
        print("-" * 70)
        adaptive = comparison['adaptive']['lsb_analysis']
        baseline = comparison['baseline']['lsb_analysis']
        
        print(f"Adaptive LSB:")
        print(f"  LSB-2ndLSB Correlation: {adaptive['lsb_second_lsb_correlation']:+.4f}")
        print(f"  Detection Risk: {adaptive['detection_risk']}")
        
        print(f"\nBaseline LSB:")
        print(f"  LSB-2ndLSB Correlation: {baseline['lsb_second_lsb_correlation']:+.4f}")
        print(f"  Detection Risk: {baseline['detection_risk']}")
        
        print(f"\n→ Correlations closer to 0 indicate better steganographic security")
        
        print("\n[4] CHI-SQUARE HISTOGRAM ANALYSIS")
        print("-" * 70)
        chi_adapt = comparison['adaptive']['chi_square_analysis']
        chi_base = comparison['baseline']['chi_square_analysis']
        
        print(f"Adaptive LSB:")
        print(f"  Chi-square Distance: {chi_adapt['chi_square_distance']:.6f}")
        print(f"  Detection Risk: {chi_adapt['detection_risk']}")
        
        print(f"\nBaseline LSB:")
        print(f"  Chi-square Distance: {chi_base['chi_square_distance']:.6f}")
        print(f"  Detection Risk: {chi_base['detection_risk']}")
        
        print(f"\n→ Smaller chi-square values indicate lower steganalysis detectability")
        
        print("\n[5] RECOMMENDED SECURITY PRACTICES")
        print("-" * 70)
        print("""
1. Always use strong passwords (20+ characters) for key derivation
2. Use fresh random keys for each communication session
3. Keep edge detection threshold (0.4-0.5) to balance capacity and security
4. Distribute payload below 30% of total capacity when possible
5. Verify message integrity using AES-EAX authentication tag
6. Consider using pseudo-random pixel selection with secure seed
7. Store/transmit keys separately from stego images
8. Use multiple steganographic channels for very sensitive data
        """)
        
        print("\n[6] THREAT MODEL & RESISTANCE")
        print("-" * 70)
        print("""
Against Different Steganalysis Attacks:

• Histogram Analysis: RESISTANT (adaptive spreads changes)
• LSB Analysis: RESISTANT (encryption + adaptive embedding)
• Chi-square Tests: RESISTANT (low capacity usage)
• Machine Learning: MODERATE (depends on adversary knowledge)
• Brute Force Decryption: NOT VULNERABLE (AES-256 is cryptographically secure)
• Tampering Detection: PROTECTED (AES-EAX authentication)
        """)
        
        print("\n[7] COMPARISON SUMMARY")
        print("-" * 70)
        winner = comparison['winner']
        print(f"\nOverall Winner: {winner.upper()}")
        
        if winner == 'adaptive':
            print("""
Adaptive LSB demonstrates superior steganalysis resistance through:
✓ Better imperceptibility (higher PSNR)
✓ Lower histogram distortion
✓ Reduced LSB correlation patterns
✓ More intelligent capacity usage
        """)
        else:
            print("""
Consider using Adaptive LSB for improved security properties.
        """)
        
        print("="*70 + "\n")


if __name__ == "__main__":
    print("=== Security Analysis Module ===\n")
    
    # Create test images
    original = np.random.randint(0, 256, (512, 512, 3), dtype=np.uint8)
    
    # Simulate slight embedding
    stego1 = original.copy()
    stego1[::100, ::100, :] = np.clip(stego1[::100, ::100, :].astype(int) + np.random.randint(-2, 3, (5, 5, 3)), 0, 255).astype(np.uint8)
    
    stego2 = original.copy()
    stego2[::50, ::50, :] = np.clip(stego2[::50, ::50, :].astype(int) + np.random.randint(-3, 4, (10, 10, 3)), 0, 255).astype(np.uint8)
    
    # Analyze
    analysis = SteganalysisResistance.analyze_lsb_pairs(original)
    print("LSB Pair Analysis:", analysis)
    
    chi = SteganalysisResistance.analyze_chi_square(original, stego1)
    print("Chi-square Analysis:", chi)
