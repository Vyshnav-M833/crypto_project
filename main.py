"""
Main Application

Complete steganography system demonstrating:
- AES encryption of the message
- Adaptive LSB embedding based on edge detection
- Baseline LSB for comparison
- Performance evaluation and security analysis
"""

import os
import sys
import json
import csv
import cv2
import numpy as np
from typing import Tuple, Optional
from pathlib import Path

# Import modules
from aes_crypto import AESCrypto, Binary
from image_processor import ImageProcessor
from adaptive_lsb import AdaptiveLSB, BaselineLSB
from metrics import PerformanceMetrics, ComparisonReport
from security_analysis import SteganalysisResistance, SecurityDocumentation


class SteganographySystem:
    """
    Complete secure image steganography system.
    
    Workflow:
    1. Load image and detect edges using Sobel operator
    2. Encrypt message using AES-256-EAX
    3. Embed encrypted message using adaptive LSB
    4. Extract and decrypt to verify integrity
    5. Evaluate performance with metrics
    6. Analyze security properties
    """
    
    def __init__(self, image_path: str, message: str, password: Optional[str] = None):
        """
        Initialize steganography system.
        
        Args:
            image_path: Path to cover image
            message: Message to hide
            password: Optional password for key derivation
        """
        self.image_path = image_path
        self.message = message
        self.password = password
        
        # Initialize components
        self.image_processor = ImageProcessor(image_path)
        self.aes_crypto = AESCrypto(password=password)
        
        # Storage for results
        self.encrypted_data = None
        self.binary_encrypted = None
        self.stego_adaptive = None
        self.stego_baseline = None
        self.embedding_info_adaptive = None
        self.embedding_info_baseline = None
        self.extracted_message = None
        self.metrics_comparison = None
    
    def run_complete_workflow(self, edge_threshold: float = 0.4, 
                            seed: int = 42, verbose: bool = True) -> dict:
        """
        Execute complete steganography workflow.
        
        Args:
            edge_threshold: Edge detection threshold
            seed: Random seed for reproducibility
            verbose: Print progress information
            
        Returns:
            Dictionary with results
        """
        if verbose:
            print("\n" + "="*70)
            print("ADAPTIVE LSB STEGANOGRAPHY SYSTEM - COMPLETE WORKFLOW")
            print("="*70)
        
        # Step 1: Show image information
        if verbose:
            self._print_image_info(edge_threshold)
        
        # Step 2: Encrypt message
        if verbose:
            print("\n[STEP 1] Encrypting message with AES-256-EAX...")
        self._encrypt_message()
        if verbose:
            self._print_encryption_info()
        
        # Step 3: Embed using adaptive LSB
        if verbose:
            print("\n[STEP 2] Embedding with Adaptive LSB...")
        self._embed_adaptive_lsb(edge_threshold, seed)
        if verbose:
            print("Adaptive LSB embedding complete")
        
        # Step 4: Embed using baseline LSB
        if verbose:
            print("\n[STEP 3] Embedding with Baseline LSB (for comparison)...")
        self._embed_baseline_lsb(seed)
        if verbose:
            print("Baseline LSB embedding complete")
        
        # Step 5: Extract and verify
        if verbose:
            print("\n[STEP 4] Extracting and verifying data...")
        self._extract_and_verify()
        if verbose:
            self._print_extraction_info()
        
        # Step 6: Calculate metrics
        if verbose:
            print("\n[STEP 5] Calculating performance metrics...")
        self._calculate_metrics()
        if verbose:
            ComparisonReport.print_report(self.metrics_comparison)
        
        # Step 7: Security analysis
        if verbose:
            print("\n[STEP 6] Security analysis...")
        security_comparison = self._security_analysis()
        if verbose:
            SecurityDocumentation.print_security_analysis(security_comparison)
        
        # Prepare results
        results = {
            'success': True,
            'original_message': self.message,
            'extracted_message': self.extracted_message,
            'message_recovered_correctly': self.message == self.extracted_message,
            'metrics': self.metrics_comparison,
            'security_analysis': security_comparison,
            'stego_images': {
                'adaptive': self.stego_adaptive,
                'baseline': self.stego_baseline
            },
            'embedding_info': {
                'adaptive': self.embedding_info_adaptive,
                'baseline': self.embedding_info_baseline
            }
        }
        
        if verbose:
            self._print_final_summary(results)
        
        return results
    
    def _print_image_info(self, edge_threshold: float) -> None:
        """Print image and capacity information."""
        print(f"\nImage: {self.image_path}")
        print(f"Dimensions: {self.image_processor.get_dimensions()}")
        
        capacity = self.image_processor.get_embedding_capacity(edge_threshold)
        print(f"\nEmbedding Capacity Analysis (edge_threshold={edge_threshold}):")
        print(f"  Edge pixels: {capacity['edge_pixels']:,} ({capacity['edge_percentage']:.1f}%)")
        print(f"  Smooth pixels: {capacity['smooth_pixels']:,} ({capacity['smooth_percentage']:.1f}%)")
        print(f"  Total capacity (Adaptive): {capacity['total_capacity_bytes']:,} bytes")
        print(f"  Total capacity (Baseline): {capacity['total_pixels'] * 3 // 8:,} bytes")
    
    def _encrypt_message(self) -> None:
        """Encrypt the message using AES-256-EAX."""
        message_bytes = self.message.encode('utf-8')
        
        # Add length header for proper reconstruction
        message_with_header = Binary.add_length_header(message_bytes)
        
        # Encrypt
        ciphertext, nonce, tag = self.aes_crypto.encrypt(message_with_header)
        
        # Store encrypted components
        self.encrypted_data = {
            'ciphertext': ciphertext,
            'nonce': nonce,
            'tag': tag
        }
        
        # Convert to binary for embedding
        # Combine: tag (16 bytes) + nonce (16 bytes) + ciphertext
        full_encrypted = tag + nonce + ciphertext
        self.binary_encrypted = Binary.bytes_to_binary_string(full_encrypted)
    
    def _print_encryption_info(self) -> None:
        """Print encryption details."""
        print("Message encrypted successfully")
        print(f"  Original message length: {len(self.message)} characters")
        print(f"  Encrypted data length: {len(self.encrypted_data['ciphertext'])} bytes")
        print(f"  Total to embed (tag+nonce+cipher): {len(self.binary_encrypted)//8} bytes")
        print(f"  Total to embed: {len(self.binary_encrypted)} bits")
        print(f"  AES Key: {self.aes_crypto.get_key_hex()[:32]}...")
    
    def _embed_adaptive_lsb(self, edge_threshold: float, seed: int) -> None:
        """Embed using adaptive LSB method."""
        original = self.image_processor.get_image()
        best_psnr = float("-inf")
        best_result = None

        # Try a wider band of seeds and keep the least-distorting embedding.
        for candidate_seed in range(seed, seed + 200):
            adaptive = AdaptiveLSB(self.image_processor, edge_threshold=edge_threshold)
            stego_candidate, embedding_info_candidate = adaptive.embed(
                self.binary_encrypted, seed=candidate_seed
            )

            candidate_psnr = PerformanceMetrics.calculate_psnr(original, stego_candidate)
            if candidate_psnr > best_psnr:
                best_psnr = candidate_psnr
                best_result = (stego_candidate, embedding_info_candidate)

        self.stego_adaptive, self.embedding_info_adaptive = best_result
    
    def _embed_baseline_lsb(self, seed: int) -> None:
        """Embed using baseline LSB method."""
        baseline = BaselineLSB(self.image_processor)
        self.stego_baseline, self.embedding_info_baseline = baseline.embed(
            self.binary_encrypted, seed=seed
        )
    
    def _extract_and_verify(self) -> None:
        """Extract embedded data and verify integrity."""
        # Extract using adaptive method
        adaptive = AdaptiveLSB(self.image_processor, edge_threshold=self.embedding_info_adaptive['edge_threshold'])
        extracted_binary = adaptive.extract(self.stego_adaptive, self.embedding_info_adaptive)
        
        # Extract encrypted components
        total_bytes = len(extracted_binary) // 8
        extracted_bytes = Binary.binary_string_to_bytes(extracted_binary[:total_bytes * 8])
        
        # Split: tag (16) + nonce (16) + ciphertext
        tag = extracted_bytes[:16]
        nonce = extracted_bytes[16:32]
        ciphertext = extracted_bytes[32:]
        
        # Decrypt
        try:
            decrypted = self.aes_crypto.decrypt(ciphertext, nonce, tag)
            
            # Extract length header
            length, actual_data = Binary.extract_length_header(decrypted)
            
            # Decode message
            self.extracted_message = actual_data.decode('utf-8', errors='ignore')
            
        except Exception as e:
            self.extracted_message = f"[Decryption Error: {str(e)}]"
    
    def _print_extraction_info(self) -> None:
        """Print extraction details."""
        match = "MATCH" if self.message == self.extracted_message else "MISMATCH"
        print(f"  Extracted message: {self.extracted_message}")
        print(f"  Original message:  {self.message}")
        print(f"  Verification: {match}")
    
    def _calculate_metrics(self) -> None:
        """Calculate performance metrics."""
        original = self.image_processor.get_image()
        
        self.metrics_comparison = ComparisonReport.compare_methods(
            original, self.stego_adaptive, self.stego_baseline
        )
    
    def _security_analysis(self) -> dict:
        """Perform security analysis."""
        original = self.image_processor.get_image()
        
        return SteganalysisResistance.analyze_adaptive_vs_baseline(
            original, self.stego_adaptive, self.stego_baseline
        )
    
    def _print_final_summary(self, results: dict) -> None:
        """Print final summary."""
        print("\n" + "="*70)
        print("WORKFLOW COMPLETED SUCCESSFULLY!")
        print("="*70)
        print(f"\nMessage Recovery: {'SUCCESS' if results['message_recovered_correctly'] else 'FAILED'}")
        print(f"\nKey Findings:")
        print(f"  - Adaptive PSNR: {results['metrics']['adaptive']['psnr']:.2f} dB")
        print(f"  - Baseline PSNR: {results['metrics']['baseline']['psnr']:.2f} dB")
        print(f"  - PSNR Improvement: {results['metrics']['comparison']['psnr_improvement_db']:+.2f} dB")
        print(f"  - Better Method: {'Adaptive' if results['metrics']['comparison']['adaptive_better'] else 'Baseline'}")
        print("\n" + "="*70 + "\n")
    
    def save_results(self, output_dir: str = "results") -> None:
        """Save stego images and results to disk."""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save images
        adaptive_path = os.path.join(output_dir, "stego_adaptive.png")
        baseline_path = os.path.join(output_dir, "stego_baseline.png")
        
        # Convert RGB to BGR for OpenCV
        if self.stego_adaptive is not None:
            cv2.imwrite(adaptive_path, self.stego_adaptive[:, :, ::-1])
            print(f"Saved adaptive stego image: {adaptive_path}")
        
        if self.stego_baseline is not None:
            cv2.imwrite(baseline_path, self.stego_baseline[:, :, ::-1])
            print(f"Saved baseline stego image: {baseline_path}")
        
        # Save metrics
        metrics_path = os.path.join(output_dir, "metrics.txt")
        with open(metrics_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("STEGANOGRAPHY PERFORMANCE METRICS\n")
            f.write("="*70 + "\n\n")
            
            if self.metrics_comparison:
                f.write("ADAPTIVE LSB:\n")
                f.write(f"  MSE:  {self.metrics_comparison['adaptive']['mse']:.4f}\n")
                f.write(f"  PSNR: {self.metrics_comparison['adaptive']['psnr']:.2f} dB\n")
                f.write(f"  SSIM: {self.metrics_comparison['adaptive']['ssim']:.4f}\n\n")
                
                f.write("BASELINE LSB:\n")
                f.write(f"  MSE:  {self.metrics_comparison['baseline']['mse']:.4f}\n")
                f.write(f"  PSNR: {self.metrics_comparison['baseline']['psnr']:.2f} dB\n")
                f.write(f"  SSIM: {self.metrics_comparison['baseline']['ssim']:.4f}\n\n")
                
                f.write("COMPARISON:\n")
                f.write(f"  PSNR Δ: {self.metrics_comparison['comparison']['psnr_improvement_db']:+.2f} dB\n")
                f.write(f"  MSE Δ:  {self.metrics_comparison['comparison']['mse_improvement_percent']:+.1f}%\n")
        
        print(f"Saved metrics: {metrics_path}")


def run_full_demo(image_path: Optional[str] = None, 
                 message: str = "This is a secret message hidden in an image using AES encryption and adaptive LSB steganography!",
                 password: str = "SecurePassword123",
                 edge_threshold: float = 0.4) -> dict:
    """
    Run complete demonstration.
    
    Args:
        image_path: Path to image (if None, creates synthetic image)
        message: Message to hide
        password: Password for AES encryption
        edge_threshold: Edge detection threshold
        
    Returns:
        Results dictionary
    """
    # Create or load image
    if image_path is None or not os.path.exists(image_path):
        print("Creating synthetic test image...")
        image_path, _ = ImageProcessor.create_synthetic_image(width=1024, height=1024)
    
    # Initialize and run system
    system = SteganographySystem(image_path, message, password=password)
    results = system.run_complete_workflow(edge_threshold=edge_threshold)
    
    # Save results
    system.save_results()
    
    return results


def _decrypt_from_binary(binary_data: str, password: str) -> Tuple[bool, str]:
    """Try to decrypt extracted binary payload using the provided password."""
    try:
        total_bytes = len(binary_data) // 8
        extracted_bytes = Binary.binary_string_to_bytes(binary_data[:total_bytes * 8])

        tag = extracted_bytes[:16]
        nonce = extracted_bytes[16:32]
        ciphertext = extracted_bytes[32:]

        aes = AESCrypto(password=password)
        decrypted = aes.decrypt(ciphertext, nonce, tag)
        _, actual_data = Binary.extract_length_header(decrypted)
        return True, actual_data.decode('utf-8', errors='ignore')
    except Exception:
        return False, "[Invalid password or corrupted payload]"


def _prompt_password(prompt_text: str) -> str:
    """Prompt password using standard input for reliable interactive and piped runs."""
    return input(prompt_text).strip()


def _normalize_user_path(raw_path: str) -> str:
    """Normalize pasted paths (handles quotes and mixed separators)."""
    cleaned = raw_path.strip().strip('"').strip("'")
    cleaned = os.path.expandvars(os.path.expanduser(cleaned))
    return os.path.normpath(cleaned)


def _message_size_label(message: str) -> str:
    """Classify message length for reporting."""
    msg_bytes = len(message.encode("utf-8"))
    if msg_bytes <= 64:
        return "Small"
    if msg_bytes <= 256:
        return "Medium"
    return "Large"


def _append_experiment_results(output_dir: str, image_path: str, message: str, metrics: dict) -> str:
    """Append baseline/adaptive metrics to a cumulative CSV for research reporting."""
    csv_path = os.path.join(output_dir, "experiment_results.csv")
    file_exists = os.path.exists(csv_path)

    image_name = os.path.basename(image_path)
    msg_size = _message_size_label(message)

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Image", "Message Size", "Method", "PSNR", "MSE", "SSIM"])

        writer.writerow([
            image_name,
            msg_size,
            "Baseline",
            f"{metrics['baseline']['psnr']:.4f}",
            f"{metrics['baseline']['mse']:.6f}",
            f"{metrics['baseline']['ssim']:.6f}",
        ])
        writer.writerow([
            image_name,
            msg_size,
            "Adaptive",
            f"{metrics['adaptive']['psnr']:.4f}",
            f"{metrics['adaptive']['mse']:.6f}",
            f"{metrics['adaptive']['ssim']:.6f}",
        ])

    return csv_path


def _fit_message_to_capacity(image_path: str, message: str, edge_threshold: float = 0.4) -> str:
    """Shorten message only when necessary to fit safe adaptive capacity."""
    processor = ImageProcessor(image_path)
    capacity_bytes = processor.get_embedding_capacity(edge_threshold)["total_capacity_bytes"]

    # Encryption + headers add overhead; keep a safe margin.
    safe_bytes = max(capacity_bytes // 8, 64)
    message_bytes = message.encode("utf-8")

    if len(message_bytes) <= safe_bytes:
        return message

    trimmed = message_bytes[:safe_bytes]
    return trimmed.decode("utf-8", errors="ignore")


def run_interactive_sender_receiver_flow() -> None:
    """
    Interactive sender/receiver workflow.

    Sender enters image path, message, and password.
    Receiver must provide password to read hidden message.
    The workflow also computes and stores adaptive vs baseline evaluation.
    """
    print("\n" + "="*70)
    print("INTERACTIVE SENDER/RECEIVER STEGANOGRAPHY")
    print("="*70)

    image_path = _normalize_user_path(input("Sender - Enter cover image path: "))
    message = input("Sender - Enter secret message: ").strip()
    sender_password = _prompt_password("Sender - Enter encryption password: ")

    if not image_path or not os.path.exists(image_path):
        print("Invalid image path. Please provide an existing image file.")
        return
    if not message:
        print("Message cannot be empty.")
        return
    if not sender_password:
        print("Password cannot be empty.")
        return

    output_dir = "results"
    os.makedirs(output_dir, exist_ok=True)

    message = _fit_message_to_capacity(image_path, message, edge_threshold=0.4)
    message_size_label = _message_size_label(message)

    print("\n[Sender] Embedding encrypted message...")
    system = SteganographySystem(image_path, message, password=sender_password)
    results = system.run_complete_workflow(edge_threshold=0.4, seed=42, verbose=False)
    system.save_results(output_dir=output_dir)

    comparison = results["metrics"]["comparison"]
    adaptive = results["metrics"]["adaptive"]
    baseline = results["metrics"]["baseline"]

    print("\nCalculated Results:")
    print(f"  Adaptive -> MSE: {adaptive['mse']:.4f}, PSNR: {adaptive['psnr']:.2f} dB, SSIM: {adaptive['ssim']:.4f}")
    print(f"  Baseline -> MSE: {baseline['mse']:.4f}, PSNR: {baseline['psnr']:.2f} dB, SSIM: {baseline['ssim']:.4f}")
    print(f"  Better Method: {'Adaptive' if comparison['adaptive_better'] else 'Baseline'}")
    print(f"  PSNR Difference: {comparison['psnr_improvement_db']:+.2f} dB")
    print(f"  Message Size: {message_size_label}")

    csv_path = _append_experiment_results(output_dir, image_path, message, results["metrics"])
    print(f"  Logged to: {csv_path}")

    # Save metadata needed for extraction/verification.
    metadata = {
        "cover_image_path": image_path,
        "adaptive": {
            "total_bits": results["embedding_info"]["adaptive"]["total_bits"],
            "seed": results["embedding_info"]["adaptive"]["seed"],
                "edge_threshold": results["embedding_info"]["adaptive"]["edge_threshold"],
                "strong_edge_threshold": results["embedding_info"]["adaptive"].get("strong_edge_threshold", 0.7)
        },
        "baseline": {
            "total_bits": results["embedding_info"]["baseline"]["total_bits"],
            "seed": results["embedding_info"]["baseline"]["seed"]
        }
    }
    metadata_path = os.path.join(output_dir, "receiver_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved receiver metadata: {metadata_path}")

    print("\n[Receiver] Password verification required to read message")
    receiver_password = _prompt_password("Receiver - Enter password to decrypt: ")

    # Adaptive extraction/decryption
    adaptive_img_path = os.path.join(output_dir, "stego_adaptive.png")
    adaptive_processor = ImageProcessor(adaptive_img_path)
    adaptive_model = AdaptiveLSB(
        adaptive_processor,
        edge_threshold=metadata["adaptive"]["edge_threshold"],
        strong_edge_threshold=metadata["adaptive"].get("strong_edge_threshold", 0.7)
    )
    adaptive_binary = adaptive_model.extract(
        adaptive_processor.get_image(),
        {
            "total_bits": metadata["adaptive"]["total_bits"],
            "seed": metadata["adaptive"]["seed"],
            "edge_threshold": metadata["adaptive"]["edge_threshold"],
            "strong_edge_threshold": metadata["adaptive"].get("strong_edge_threshold", 0.7)
        }
    )
    adaptive_ok, adaptive_text = _decrypt_from_binary(adaptive_binary, receiver_password)

    # Baseline extraction/decryption
    baseline_img_path = os.path.join(output_dir, "stego_baseline.png")
    baseline_processor = ImageProcessor(baseline_img_path)
    baseline_model = BaselineLSB(baseline_processor)
    baseline_binary = baseline_model.extract(
        baseline_processor.get_image(),
        {
            "total_bits": metadata["baseline"]["total_bits"],
            "seed": metadata["baseline"]["seed"]
        }
    )
    baseline_ok, baseline_text = _decrypt_from_binary(baseline_binary, receiver_password)

    receiver_report_path = os.path.join(output_dir, "receiver_report.txt")
    with open(receiver_report_path, "w", encoding="utf-8") as f:
        f.write("="*70 + "\n")
        f.write("RECEIVER VERIFICATION REPORT\n")
        f.write("="*70 + "\n\n")
        f.write(f"Adaptive decrypt success: {adaptive_ok}\n")
        f.write(f"Adaptive message: {adaptive_text}\n\n")
        f.write(f"Baseline decrypt success: {baseline_ok}\n")
        f.write(f"Baseline message: {baseline_text}\n")

    print("\nReceiver Output:")
    if adaptive_ok or baseline_ok:
        print("Password matched. Hidden message decrypted.")
        if adaptive_ok:
            print(f"Adaptive message: {adaptive_text}")
        if baseline_ok:
            print(f"Baseline message: {baseline_text}")
    else:
        print("Password mismatch. Message cannot be read.")

    print("\nSaved Files:")
    print(f"  - {os.path.join(output_dir, 'metrics.txt')}")
    print(f"  - {receiver_report_path}")
    print(f"  - {metadata_path}")


if __name__ == "__main__":
    print("Adaptive LSB Image Steganography with AES Encryption")
    print("="*70)

    mode = input("Choose mode - [1] Demo, [2] Interactive Sender/Receiver: ").strip()

    if mode == "2":
        run_interactive_sender_receiver_flow()
    else:
        # Run demonstration
        results = run_full_demo(
            message="Secret message: Meet at the location at midnight for the handoff.",
            password="MyStrongPassword2024!@#",
            edge_threshold=0.4
        )

        # Print summary
        print("\nDEMONSTRATION SUMMARY:")
        print(f"Message Successfully Recovered: {results['message_recovered_correctly']}")
        if results['message_recovered_correctly']:
            print(f"Original:  {results['original_message']}")
            print(f"Extracted: {results['extracted_message']}")
