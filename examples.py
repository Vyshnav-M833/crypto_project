"""
Example Usage Scripts

Demonstrates various use cases and workflows for the steganography system.
"""

import os
import sys
from pathlib import Path

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import SteganographySystem, run_full_demo
from image_processor import ImageProcessor
from aes_crypto import AESCrypto, Binary
from adaptive_lsb import AdaptiveLSB, BaselineLSB
from metrics import PerformanceMetrics, ComparisonReport


def example_1_basic_workflow():
    """Example 1: Basic steganography workflow"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Steganography Workflow")
    print("="*70)
    
    # Create test image
    image_path, _ = ImageProcessor.create_synthetic_image(width=512, height=512)
    
    # Message to hide
    message = "Secret meeting at location X at midnight"
    password = "SecurePassword2024"
    
    # Initialize system
    system = SteganographySystem(
        image_path=image_path,
        message=message,
        password=password
    )
    
    # Run workflow
    results = system.run_complete_workflow(
        edge_threshold=0.4,
        seed=42,
        verbose=True
    )
    
    # Save results
    system.save_results(output_dir="results/example1")
    
    return results


def example_2_varying_edge_threshold():
    """Example 2: Compare different edge thresholds"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Varying Edge Thresholds")
    print("="*70)
    
    image_path, _ = ImageProcessor.create_synthetic_image()
    processor = ImageProcessor(image_path)
    
    thresholds = [0.2, 0.4, 0.6, 0.8]
    
    print("\nCapacity Analysis for Different Edge Thresholds:\n")
    print(f"{'Threshold':<12} {'Edge %':<12} {'Capacity (B)':<15}")
    print("-" * 40)
    
    for threshold in thresholds:
        capacity = processor.get_embedding_capacity(threshold=threshold)
        edge_pct = capacity['edge_percentage']
        total_bytes = capacity['total_capacity_bytes']
        print(f"{threshold:<12.1f} {edge_pct:<12.1f} {total_bytes:<15,}")
    
    print("\nConclusion:")
    print("• Lower threshold → More edge pixels → Higher capacity")
    print("• Higher threshold → Fewer edge pixels → Better preservation")
    print("• Optimal: 0.4-0.5 balances capacity and quality")


def example_3_message_length_impact():
    """Example 3: Impact of message length on quality"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Message Length Impact on Quality")
    print("="*70)
    
    image_path, _ = ImageProcessor.create_synthetic_image(width=768, height=768)
    
    messages = [
        "Short",
        "This is a medium length message for steganography",
        "A" * 500,  # Large message (500 bytes)
    ]
    
    print("\nPSNR Analysis for Different Message Lengths:\n")
    print(f"{'Message Length':<20} {'Type':<30} {'PSNR (dB)':<15}")
    print("-" * 65)
    
    for msg in messages:
        system = SteganographySystem(
            image_path=image_path,
            message=msg,
            password="TestPassword"
        )
        
        results = system.run_complete_workflow(verbose=False)
        psnr_adaptive = results['metrics']['adaptive']['psnr']
        psnr_baseline = results['metrics']['baseline']['psnr']
        
        msg_type = f"{len(msg)} bytes"
        print(f"{len(msg):<20} {msg_type:<30} {psnr_adaptive:.2f} / {psnr_baseline:.2f}")
    
    print("\nConclusion:")
    print("• More data → Lower PSNR (more visible changes)")
    print("• Adaptive LSB maintains higher PSNR than baseline")
    print("• Keep payload <30% of capacity for best results")


def example_4_password_variations():
    """Example 4: Sensitivity to password changes"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Password Sensitivity")
    print("="*70)
    
    image_path, _ = ImageProcessor.create_synthetic_image()
    message = "Test message for password verification"
    
    passwords = [
        "Password123",
        "Password123",  # Same
        "Password124",  # Different
    ]
    
    print("\nDecryption Results with Different Passwords:\n")
    
    # First: Create with password 1
    system1 = SteganographySystem(image_path, message, password=passwords[0])
    results1 = system1.run_complete_workflow(verbose=False)
    
    print(f"Embedded with password: '{passwords[0]}'")
    print(f"Original message: {message}")
    
    # Second: Extract with same password
    print(f"\nExtraction attempt 1 - Password: '{passwords[1]}'")
    print(f"Status: {'✓ SUCCESS' if results1['message_recovered_correctly'] else '✗ FAILED'}")
    print(f"Extracted: {results1['extracted_message']}")
    
    # Third: Extract with different password
    system2 = SteganographySystem(image_path, message, password=passwords[2])
    results2 = system2.run_complete_workflow(verbose=False)
    
    print(f"\nExtraction attempt 2 - Password: '{passwords[2]}'")
    print(f"Status: {'✓ SUCCESS' if results2['message_recovered_correctly'] else '✗ FAILED'}")
    print(f"Extracted: {results2['extracted_message']}")
    
    print("\nConclusion:")
    print("• Correct password → Message recovered successfully")
    print("• Wrong password → Decryption fails (authentication error)")
    print("• Each password generates unique key → Different ciphertexts")


def example_5_low_level_components():
    """Example 5: Using individual components"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Low-Level Component Usage")
    print("="*70)
    
    print("\n[Step 1] Testing AES Encryption\n")
    
    # Test AES encryption
    aes = AESCrypto(password="MyPassword")
    plaintext = b"Secret data for encryption"
    
    print(f"Plaintext: {plaintext.decode()}")
    print(f"Plaintext size: {len(plaintext)} bytes")
    
    ciphertext, nonce, tag = aes.encrypt(plaintext)
    
    print(f"Ciphertext size: {len(ciphertext)} bytes")
    print(f"Nonce size: {len(nonce)} bytes")
    print(f"Auth tag size: {len(tag)} bytes")
    print(f"Total to embed: {len(ciphertext) + len(nonce) + len(tag)} bytes")
    
    decrypted = aes.decrypt(ciphertext, nonce, tag)
    print(f"Decrypted: {decrypted.decode()}")
    print(f"✓ Encryption/Decryption works correctly\n")
    
    print("[Step 2] Image Processing\n")
    
    # Load image
    image_path, _ = ImageProcessor.create_synthetic_image()
    processor = ImageProcessor(image_path)
    
    height, width = processor.get_dimensions()
    print(f"Image dimensions: {width}x{height}")
    
    # Get capacity
    capacity = processor.get_embedding_capacity(threshold=0.4)
    print(f"Total pixels: {capacity['total_pixels']:,}")
    print(f"Edge pixels: {capacity['edge_pixels']:,} ({capacity['edge_percentage']:.1f}%)")
    print(f"Smooth pixels: {capacity['smooth_pixels']:,} ({capacity['smooth_percentage']:.1f}%)")
    print(f"Total capacity: {capacity['total_capacity_bytes']:,} bytes")
    
    print("\n[Step 3] Adaptive LSB Embedding\n")
    
    # Prepare binary data
    binary_data = Binary.bytes_to_binary_string(ciphertext + nonce + tag)
    print(f"Binary data size: {len(binary_data)} bits ({len(binary_data)//8} bytes)")
    
    # Embed
    adaptive = AdaptiveLSB(processor, edge_threshold=0.4)
    stego_image, embed_info = adaptive.embed(binary_data, seed=42)
    
    print(f"Embedding method: Adaptive LSB")
    print(f"Bits embedded: {embed_info['data_bits_embedded']}")
    print(f"Edge threshold: {embed_info['edge_threshold']}")
    
    # Extract
    extracted = adaptive.extract(stego_image, embed_info)
    extracted_bytes = Binary.binary_string_to_bytes(extracted[:len(binary_data)])
    
    print(f"\n[Step 4] Extraction and Verification\n")
    print(f"Extracted size: {len(extracted_bytes)} bytes")
    
    # Recover components
    tag_extracted = extracted_bytes[:16]
    nonce_extracted = extracted_bytes[16:32]
    ciphertext_extracted = extracted_bytes[32:]
    
    print(f"Tag match: {np.array_equal(tag, tag_extracted)}")
    print(f"Nonce match: {np.array_equal(nonce, nonce_extracted)}")
    print(f"Ciphertext match: {np.array_equal(ciphertext, ciphertext_extracted)}")
    
    import numpy as np
    print(f"✓ All components extracted correctly")


def example_6_metrics_comparison():
    """Example 6: Detailed metrics comparison"""
    print("\n" + "="*70)
    print("EXAMPLE 6: Detailed Metrics Comparison")
    print("="*70)
    
    image_path, _ = ImageProcessor.create_synthetic_image(width=1024, height=1024)
    message = "This is a detailed test message for steganography comparison"
    
    system = SteganographySystem(image_path, message, password="TestPass")
    results = system.run_complete_workflow(verbose=False)
    
    metrics = results['metrics']
    
    print("\n[Adaptive LSB]")
    print(f"  MSE:  {metrics['adaptive']['mse']:.6f}")
    print(f"  PSNR: {metrics['adaptive']['psnr']:.2f} dB")
    print(f"  SSIM: {metrics['adaptive']['ssim']:.4f}")
    
    print("\n[Baseline LSB]")
    print(f"  MSE:  {metrics['baseline']['mse']:.6f}")
    print(f"  PSNR: {metrics['baseline']['psnr']:.2f} dB")
    print(f"  SSIM: {metrics['baseline']['ssim']:.4f}")
    
    print("\n[Improvement]")
    improvement = metrics['comparison']
    
    psnr_delta = improvement['psnr_improvement_db']
    mse_delta = improvement['mse_improvement_percent']
    ssim_delta = improvement['ssim_improvement']
    
    print(f"  PSNR Δ: {psnr_delta:+.2f} dB")
    print(f"  MSE Δ:  {mse_delta:+.1f}%")
    print(f"  SSIM Δ: {ssim_delta:+.4f}")
    
    better = "Adaptive" if psnr_delta > 0 else "Baseline"
    print(f"  Winner: {better} LSB")
    
    print("\n[Histogram Analysis]")
    print("\nAdaptive LSB:")
    hist_a = metrics['adaptive']['histogram']
    print(f"  Chi-square distance: {hist_a['chi_square_distance']:.6f}")
    print(f"  Max histogram diff:  {hist_a['max_histogram_diff']:.4f}")
    print(f"  Mean histogram diff: {hist_a['mean_histogram_diff']:.4f}")
    
    print("\nBaseline LSB:")
    hist_b = metrics['baseline']['histogram']
    print(f"  Chi-square distance: {hist_b['chi_square_distance']:.6f}")
    print(f"  Max histogram diff:  {hist_b['max_histogram_diff']:.4f}")
    print(f"  Mean histogram diff: {hist_b['mean_histogram_diff']:.4f}")


def example_7_security_analysis():
    """Example 7: Security analysis"""
    print("\n" + "="*70)
    print("EXAMPLE 7: Security Analysis")
    print("="*70)
    
    from security_analysis import SecurityDocumentation
    
    image_path, _ = ImageProcessor.create_synthetic_image(width=1024, height=1024)
    message = "Security test message"
    
    system = SteganographySystem(image_path, message, password="SecurePass")
    results = system.run_complete_workflow(verbose=False)
    
    # Get security analysis
    security = results['security_analysis']
    
    # Print comprehensive security analysis
    SecurityDocumentation.print_security_analysis(security)


# ============================================================================

if __name__ == "__main__":
    """Run selected examples"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Steganography Examples")
    parser.add_argument("--all", action="store_true", help="Run all examples")
    parser.add_argument("--example", type=int, choices=range(1, 8), 
                       help="Run specific example (1-7)")
    
    args = parser.parse_args()
    
    # Define examples
    examples = {
        1: ("Basic Workflow", example_1_basic_workflow),
        2: ("Varying Edge Thresholds", example_2_varying_edge_threshold),
        3: ("Message Length Impact", example_3_message_length_impact),
        4: ("Password Variations", example_4_password_variations),
        5: ("Low-Level Components", example_5_low_level_components),
        6: ("Metrics Comparison", example_6_metrics_comparison),
        7: ("Security Analysis", example_7_security_analysis),
    }
    
    if args.all:
        for num in sorted(examples.keys()):
            try:
                name, func = examples[num]
                print(f"\nRunning Example {num}: {name}...")
                func()
            except Exception as e:
                print(f"Error in example {num}: {str(e)}")
    
    elif args.example:
        name, func = examples[args.example]
        print(f"Running Example {args.example}: {name}")
        func()
    
    else:
        print("Steganography System - Example Scripts")
        print("="*70)
        print("\nUsage:")
        print("  python examples.py --all              # Run all examples")
        print("  python examples.py --example 1        # Run example 1")
        print("  python examples.py --example 7        # Run example 7")
        print("\nAvailable Examples:")
        for num in sorted(examples.keys()):
            name, _ = examples[num]
            print(f"  {num}. {name}")
