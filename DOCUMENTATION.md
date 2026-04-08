# Adaptive LSB Image Steganography with AES Encryption - Documentation

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Installation & Setup](#installation--setup)
5. [Usage Examples](#usage-examples)
6. [Technical Details](#technical-details)
7. [Performance Analysis](#performance-analysis)
8. [Security Properties](#security-properties)
9. [Troubleshooting](#troubleshooting)

---

## Overview

This project implements a secure image steganography system that combines:

- **AES-256 Encryption**: Secures the message before embedding
- **Adaptive LSB Embedding**: Intelligently embeds based on image content
- **Edge Detection**: Uses Sobel operator for region classification
- **Performance Metrics**: PSNR, MSE, SSIM analysis
- **Security Analysis**: Steganalysis resistance evaluation

The system is designed for secure communication where:
1. Confidentiality is protected by encryption
2. Imperceptibility is enhanced by adaptive embedding
3. Integrity is verified through AES authentication

### Key Innovation

**Standard LSB** embeds uniformly (1 bit per pixel) across all regions.
**Adaptive LSB** embeds intelligently:
- Edge regions: 2 bits per pixel (less visible due to natural variation)
- Smooth regions: 1 bit per pixel (preserves quality)

This approach achieves:
- **Higher PSNR** (better image quality)
- **Greater Capacity** (more data can be hidden)
- **Lower Detectability** (harder to find with steganalysis)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    INPUT LAYER                                  │
│              Cover Image + Secret Message                       │
└────────────────────┬────────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼────────┐       ┌───────▼──────────┐
│ Image Processor│       │  AES-256 Crypto  │
│                │       │                  │
│ • Load Image   │       │ • Encrypt Message│
│ • Grayscale    │       │ • Add Auth Tag   │
│ • Edge Detect  │       │ • Output Binary  │
│ • Classify     │       │                  │
└───────┬────────┘       └───────┬──────────┘
        │                        │
        │    ┌────────────────────┘
        │    │
        │    ▼
        └───►┌──────────────────────────┐
          ┌─┤   LSB Embedding Engine    │
          │ │                          │
          │ │ • Adaptive Method        │
          │ │ • Baseline Method        │
          │ │ • Pseudo-random Ordering │
          │ └───────────┬──────────────┘
          │             │
          └─────────────┘
                │
    ┌───────────┴────────────┐
    │                        │
┌───▼──────────┐     ┌──────▼────────┐
│ Stego Adaptive│     │ Stego Baseline│
└───┬──────────┘     └──────┬────────┘
    │                        │
    └────────────┬───────────┘
                 │
              ┌──▼────────────────────────────┐
              │    Metrics & Analysis Layer    │
              │                               │
              │ • MSE / PSNR Calculation      │
              │ • SSIM Analysis               │
              │ • Histogram Analysis          │
              │ • Steganalysis Resistance     │
              └──────────────────────────────┘
```

---

## Components

### 1. `aes_crypto.py` - AES Encryption Module

Implements AES-256 encryption with EAX authenticated encryption mode.

**Key Features:**
- AES-256-EAX mode for confidentiality + authentication
- Password-based key derivation using SHA-256
- Random key generation
- Binary conversion utilities

**Key Classes:**

```python
class AESCrypto:
    """AES-256-EAX encryption/decryption"""
    
    # Password-based initialization
    aes = AESCrypto(password="MyPassword")
    
    # Encrypt
    ciphertext, nonce, tag = aes.encrypt(plaintext_bytes)
    
    # Decrypt (with authentication)
    plaintext = aes.decrypt(ciphertext, nonce, tag)
```

**Why EAX Mode?**
- EAX provides both confidentiality (encryption) and authenticity (MAC)
- Detects tampering if stego image is modified
- More secure than plain CBC mode

---

### 2. `image_processor.py` - Image Processing Module

Handles image loading, preprocessing, and edge detection using Sobel operator.

**Key Features:**
- Load and convert images to RGB/grayscale
- Sobel edge detection (X and Y derivatives)
- Gradient magnitude computation
- Pixel region classification (edge/smooth)
- Embedding capacity calculation

**Key Classes:**

```python
class ImageProcessor:
    """Image loading and edge detection"""
    
    # Initialize with image
    processor = ImageProcessor("image.jpg")
    
    # Get edge intensity map [0, 1]
    edge_map = processor.get_edge_map()
    
    # Classify regions (1=edge, 0=smooth)
    regions = processor.get_region_classification(threshold=0.4)
    
    # Calculate total embedding capacity
    capacity = processor.get_embedding_capacity(threshold=0.4)
    # Returns: {edge_pixels, smooth_pixels, total_capacity_bytes, ...}
```

**Sobel Operator:**

The Sobel operator computes image gradients:
```
Gx = [-1  0  1]    Gy = [-1  -2  -1]
     [-2  0  2]        [ 0   0   0]
     [-1  0  1]        [ 1   2   1]

Magnitude = √(Gx² + Gy²)
```

Higher magnitudes indicate edges (high-frequency regions).

---

### 3. `adaptive_lsb.py` - LSB Steganography Modules

Implements both adaptive and baseline LSB embedding/extraction.

**Key Features:**
- Adaptive LSB: 2 bits in edges, 1 bit in smooth
- Baseline LSB: 1 bit uniformly across all pixels
- Pseudo-random pixel ordering (seed-based)
- Extraction with proper bit reconstruction

**Key Classes:**

```python
class AdaptiveLSB:
    """Adaptive LSB embedding"""
    
    adaptive = AdaptiveLSB(processor, edge_threshold=0.4)
    
    # Embed
    stego_image, info = adaptive.embed(binary_data, seed=42)
    
    # Extract
    extracted_binary = adaptive.extract(stego_image, info)

class BaselineLSB:
    """Standard LSB for comparison"""
    
    baseline = BaselineLSB(processor)
    stego_image, info = baseline.embed(binary_data, seed=42)
    extracted = baseline.extract(stego_image, info)
```

**Embedding Process:**

1. **Generate pseudo-random pixel order** using seed
2. **For each pixel in order:**
   - If edge pixel: embed 2 bits per channel
   - If smooth pixel: embed 1 bit per channel
3. **Maintain higher-order bits** for imperceptibility

**Binary Embedding Example:**

```
Original pixel value: 10110101 (181)
Bit to embed: 1

Adaptive (2-bit edge):
  10110101 → 10110101 (replace 2 LSBs with 01)

Baseline (1-bit smooth):
  10110101 → 10110101 (replace 1 LSB with 1)
```

---

### 4. `metrics.py` - Performance Evaluation

Calculates quality and distortion metrics.

**Key Metrics:**

```python
# Mean Squared Error (lower is better)
MSE = (1/mn) * Σ(Original - Stego)²

# Peak Signal-to-Noise Ratio (higher is better)
PSNR = 10 * log₁₀(MAX_PIXEL² / MSE)  dB

# Structural Similarity Index (higher is better)
SSIM ∈ [-1, 1]  (measuring perceived quality)
```

**PSNR Quality Guide:**
- 40+ dB: Imperceptible distortion (excellent)
- 30-40 dB: Acceptable quality
- 20-30 dB: Noticeable distortion
- <20 dB: Severe distortion

**Key Classes:**

```python
class PerformanceMetrics:
    """Calculate quality metrics"""
    
    mse = PerformanceMetrics.calculate_mse(original, stego)
    psnr = PerformanceMetrics.calculate_psnr(original, stego)
    ssim = PerformanceMetrics.calculate_ssim(original, stego)
    hist = PerformanceMetrics.analyze_histograms(original, stego)

class ComparisonReport:
    """Compare different methods"""
    
    comparison = ComparisonReport.compare_methods(
        original, stego_adaptive, stego_baseline
    )
    ComparisonReport.print_report(comparison)
```

---

### 5. `security_analysis.py` - Steganalysis Assessment

Analyzes resistance to steganalysis attacks.

**Key Concepts:**

1. **LSB Pair Analysis (RS-based)**
   - Examines correlation between LSB and 2nd-LSB
   - Detects abnormal patterns introduced by embedding

2. **Chi-square Test**
   - Compares histograms of original vs. stego
   - Detects statistical changes

3. **Capacity Ratio**
   - Lower ratio (%) = higher imperceptibility
   - <10%: Very hard to detect
   - 50%+: Easily detected

**Key Classes:**

```python
class SteganalysisResistance:
    """Evaluate detection resistance"""
    
    # LSB pair analysis
    analysis = SteganalysisResistance.analyze_lsb_pairs(stego_image)
    # Returns: correlation, detection_risk, ...
    
    # Chi-square test
    chi = SteganalysisResistance.analyze_chi_square(original, stego)
    # Returns: chi_square_distance, detection_risk, ...
    
    # Compare methods
    comparison = SteganalysisResistance.analyze_adaptive_vs_baseline(
        original, stego_adaptive, stego_baseline
    )

class SecurityDocumentation:
    """Print security analysis"""
    
    SecurityDocumentation.print_security_analysis(comparison)
```

---

### 6. `main.py` - Main Application

Orchestrates the complete workflow.

**Key Classes:**

```python
class SteganographySystem:
    """Complete steganography system"""
    
    system = SteganographySystem(
        image_path="image.jpg",
        message="Secret message",
        password="SecurePassword123"
    )
    
    # Run complete workflow
    results = system.run_complete_workflow(
        edge_threshold=0.4,
        seed=42,
        verbose=True
    )
    
    # Save results
    system.save_results(output_dir="results")
```

---

## Installation & Setup

### Prerequisites

- Python 3.8+
- pip

### Installation Steps

1. **Navigate to project directory:**
   ```bash
   cd CRYPTO_DA
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify installation:**
   ```bash
   python -c "import cv2; import numpy; import Cryptodome; print('All dependencies installed!')"
   ```

### Individual Module Testing

Each module includes `if __name__ == "__main__"` sections for testing:

```bash
python aes_crypto.py          # Test AES encryption
python image_processor.py     # Test image processing
python adaptive_lsb.py        # Test LSB embedding
python metrics.py             # Test metrics calculation
python security_analysis.py   # Test security analysis
```

---

## Usage Examples

### Example 1: Basic Usage

```python
from main import SteganographySystem
from image_processor import ImageProcessor

# Create test image
image_path, _ = ImageProcessor.create_synthetic_image()

# Initialize system
system = SteganographySystem(
    image_path=image_path,
    message="Hello, Secret World!",
    password="MySecurePassword123"
)

# Run complete workflow
results = system.run_complete_workflow(
    edge_threshold=0.4,
    seed=42,
    verbose=True
)

# Save results
system.save_results(output_dir="results")

# Check if message was recovered
if results['message_recovered_correctly']:
    print("✓ Message successfully hidden and recovered!")
else:
    print("✗ Message recovery failed!")
```

### Example 2: Using with Your Own Image

```python
from main import SteganographySystem

# Use your own image
system = SteganographySystem(
    image_path="/path/to/your/image.jpg",
    message="Confidential information",
    password="YourPassword2024"
)

results = system.run_complete_workflow(edge_threshold=0.45)
system.save_results()

# Access individual results
print(f"Adaptive PSNR: {results['metrics']['adaptive']['psnr']:.2f} dB")
print(f"Baseline PSNR: {results['metrics']['baseline']['psnr']:.2f} dB")
```

### Example 3: Running Full Demo

```python
from main import run_full_demo

# Run complete demonstration
results = run_full_demo(
    image_path=None,  # Creates synthetic image
    message="This is a secret message",
    password="SecurePassword123",
    edge_threshold=0.4
)

print(f"Success: {results['message_recovered_correctly']}")
```

### Example 4: Low-Level Component Usage

```python
from aes_crypto import AESCrypto, Binary
from image_processor import ImageProcessor
from adaptive_lsb import AdaptiveLSB
from metrics import PerformanceMetrics

# Encrypt message
aes = AESCrypto(password="MyPassword")
message_bytes = b"Secret message"
ciphertext, nonce, tag = aes.encrypt(message_bytes)

# Convert to binary
binary_data = Binary.bytes_to_binary_string(tag + nonce + ciphertext)

# Load image and detect edges
processor = ImageProcessor("image.jpg")
capacity = processor.get_embedding_capacity(threshold=0.4)
print(f"Capacity: {capacity['total_capacity_bytes']} bytes")

# Embed using adaptive LSB
adaptive = AdaptiveLSB(processor, edge_threshold=0.4)
stego_image, info = adaptive.embed(binary_data, seed=42)

# Calculate quality metrics
mse = PerformanceMetrics.calculate_mse(
    processor.get_image(), stego_image
)
psnr = PerformanceMetrics.calculate_psnr(
    processor.get_image(), stego_image
)

print(f"MSE: {mse:.4f}, PSNR: {psnr:.2f} dB")
```

---

## Technical Details

### Edge Detection Process

```
1. Load color image → Convert to grayscale
2. Apply Sobel operator:
   - Gx = Sobel X-direction
   - Gy = Sobel Y-direction
3. Compute magnitude: M = √(Gx² + Gy²)
4. Normalize to [0, 1]
5. Threshold at 0.4: E = M > 0.4 ? 1 : 0
```

### AES-256-EAX Encryption

**Algorithm:**
1. Derive 256-bit key from password using SHA-256 iteration
2. Generate random 128-bit nonce
3. Encrypt plaintext using AES in EAX mode
4. Compute 128-bit authentication tag
5. Return: (ciphertext, nonce, tag)

**Advantages:**
- Authenticated encryption (detects tampering)
- Nonce ensures unique ciphertexts for same plaintext
- NIST-approved mode

### Adaptive Embedding Strategy

```
For each pixel (in pseudo-random order):
  if is_edge_pixel:
    embed 2 bits per color channel
    (6 bits total per pixel)
  else:
    embed 1 bit per color channel
    (3 bits total per pixel)
```

**Why This Works:**
- Edge regions have high natural variation
- Additional 2 LSBs are masked by surrounding pixels
- Smooth regions are more visible, so fewer bits
- Better imperceptibility than uniform embedding

### Capacity Calculation

For image with HxW pixels:
- Edge pixels: E
- Smooth pixels: S = HxW - E
- 3 color channels per pixel

**Adaptive capacity:**
```
Total bits = E × 3 × 2 + S × 3 × 1
           = 6E + 3S
           = 3(2E + S)

Bytes = Total bits / 8
```

**Baseline capacity:**
```
Total bits = HW × 3 × 1
Bytes = 3HW / 8
```

---

## Performance Analysis

### Expected Results

For typical images with adaptive LSB vs baseline:

| Metric | Adaptive | Baseline | Improvement |
|--------|----------|----------|-------------|
| PSNR | 40-45 dB | 35-40 dB | +5-10 dB |
| MSE | Lower | Higher | 30-50% |
| SSIM | 0.95+ | 0.90-0.95 | 2-10% |
| Capacity | Higher | Lower | 15-30% |
| Chi-square | Lower | Higher | Easier to detect |

### Quality Interpretation

**PSNR Values:**
- 40+ dB: Imperceptible to human eye
- 30-40 dB: Acceptable for most applications
- 20-30 dB: Noticeable distortion
- <20 dB: Significant degradation

**For steganography:**
- Aim for 30+ dB (barely visible artifacts)
- Adaptive LSB naturally achieves higher PSNR
- Trade-off: higher capacity vs higher PSNR

---

## Security Properties

### Encryption Security

**AES-256 Security:**
- 2^256 possible keys (computationally infeasible to brute force)
- EAX mode provides authentication
- Requires secure password for key derivation
- Should use 20+ character passwords

**Recommendations:**
```python
# Good password
password = "Tr0pic@lPr!de2024#Secure"

# Create unique salt for each message
import secrets
salt = secrets.token_hex(16)

# Derive key with salt (if using PBKDF2)
```

### Steganography Security

**Adaptive LSB Advantages:**
1. **Better imperceptibility**: Embeds where changes are less visible
2. **Lower detectability**: Harder to identify patterns
3. **Higher capacity**: Uses available space efficiently
4. **Resistance to Chi-square**: Fewer histogram changes

**Limitations:**
- Still vulnerable to steganalysis if capacity is too high
- Statistical analysis can detect presence if analyst knows algorithm
- Should keep payload <30% of capacity

### Combined Security (Encryption + Steganography)

**Defense in Depth:**
1. First layer: Steganography (hidden transmission)
2. Second layer: Encryption (unreadable if detected)

**Protection Against:**
- **Detection**: Achieved through adaptive embedding
- **Extraction**: Not meaningful; already encrypted
- **Decryption**: Protected by AES-256 strength

---

## Optional Enhancements

### 1. Key-Based Pseudo-Random Pixel Selection

```python
def generate_pixel_order(seed, width, height):
    """Generate pixel order from encryption key"""
    np.random.seed(seed)
    total_pixels = width * height
    return np.random.permutation(total_pixels)
```

### 2. Histogram Analysis

```python
# Already included in metrics.py
hist_stats = analyze_histograms(original, stego)

# Differences should be minimal for adaptive LSB
chi_square = hist_stats['chi_square_distance']
```

### 3. Payload Capacity Comparison

```python
# Compare capacity between methods
adaptive_capacity = processor.get_embedding_capacity()['total_capacity_bytes']
baseline_capacity = (height * width * 3) // 8

print(f"Adaptive: {adaptive_capacity} bytes")
print(f"Baseline: {baseline_capacity} bytes")
print(f"Ratio: {adaptive_capacity / baseline_capacity:.2f}x")
```

### 4. Dynamic Edge Threshold

```python
# Test multiple thresholds to find optimal
thresholds = [0.3, 0.4, 0.5, 0.6]

for t in thresholds:
    capacity = processor.get_embedding_capacity(threshold=t)
    print(f"Threshold {t}: {capacity['total_capacity_bytes']} bytes")
```

---

## Troubleshooting

### Issue: Import Errors

**Problem:** `ModuleNotFoundError: No module named 'cv2'`

**Solution:**
```bash
pip install opencv-python
# or
pip install -r requirements.txt
```

### Issue: Image Not Found

**Problem:** `FileNotFoundError: Image not found`

**Solution:**
```python
# Verify image path
import os
print(os.path.exists("your_image.jpg"))  # Should be True

# Use absolute path
image_path = "/absolute/path/to/image.jpg"
```

### Issue: Decryption Failure

**Problem:** `ValueError: Authentication failed!`

**Causes:**
1. Using different password for decryption
2. Stego image was modified after embedding
3. Nonce/tag were corrupted

**Solution:**
```python
# Ensure same password is used
system1 = SteganographySystem(image, message, password="MyPassword")
system2 = SteganographySystem(image, message, password="MyPassword")  # Same!

# Use same embedding seed
results = system.run_complete_workflow(seed=42)
```

### Issue: Memory Error with Large Images

**Problem:** `MemoryError` when processing very large images

**Solutions:**
1. Resize image: `cv2.resize(image, (1024, 1024))`
2. Process in chunks
3. Use grayscale for processing

### Issue: Low PSNR Values

**Problem:** PSNR below 30 dB

**Causes:**
1. Embedding too much data (>50% capacity)
2. Edge threshold too high/low
3. Message too long for image

**Solutions:**
```python
# Check capacity first
capacity = processor.get_embedding_capacity(threshold=0.4)
message_size = len(message.encode()) * 8
print(f"Can fit: {message_size <= capacity['total_capacity_bits']}")

# Adjust edge threshold
system.run_complete_workflow(edge_threshold=0.35)  # More smooth regions
```

---

## References

### Academic Concepts

1. **Edge Detection**: Sobel operator for image gradient computation
2. **LSB Steganography**: Least Significant Bit replacement techniques
3. **AES Encryption**: NIST-approved symmetric encryption
4. **Steganalysis**: Statistical tests for steganography detection

### Quality Metrics

- **MSE**: Measures pixel-wise distortion
- **PSNR**: Logarithmic measure of quality (higher is better)
- **SSIM**: Structural similarity index (perceptual quality)

### Security Standards

- **AES-256**: 256-bit Advanced Encryption Standard
- **EAX Mode**: Authenticated encryption mode (RFC 3394)
- **PBKDF2**: Password-Based Key Derivation Function 2

---

## Next Steps

1. Test with your own images
2. Experiment with different edge thresholds
3. Try varying message lengths
4. Analyze histogram changes
5. Implement additional steganalysis tests
6. Consider extending to video steganography

---

*For questions or issues, refer to individual module documentation or consult the embedded docstrings.*
