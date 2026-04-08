# Adaptive LSB Image Steganography with AES Encryption

A secure image steganography system that combines cryptographic encryption with adaptive Least Significant Bit (LSB) embedding techniques for secure data hiding.

## Features

- **AES Encryption**: Secure encryption using AES-256 in EAX mode
- **Edge Detection**: Sobel operator for identifying high-frequency regions
- **Adaptive LSB Embedding**: 
  - 2 bits per pixel channel in edge regions
  - 1 bit per pixel channel in smooth regions
- **Baseline LSB**: Standard 1-bit uniform embedding for comparison
- **Performance Metrics**: MSE and PSNR analysis
- **Security Analysis**: Steganalysis resistance and imperceptibility

## Project Structure

```
CRYPTO_DA/
├── aes_crypto.py           # AES encryption/decryption module
├── image_processor.py      # Image loading, edge detection, preprocessing
├── adaptive_lsb.py         # Adaptive LSB embedding/extraction
├── baseline_lsb.py         # Standard LSB implementation
├── metrics.py              # Performance evaluation (MSE, PSNR)
├── main.py                 # Main application with examples
├── security_analysis.py    # Steganalysis resistance analysis
└── requirements.txt        # Python dependencies
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from main import run_full_demo

# Run the complete steganography system
run_full_demo(image_path='path/to/image.jpg', message='Secret message')
```

## Security Considerations

1. **Encryption First**: Messages are encrypted before embedding, ensuring confidentiality
2. **Adaptive Embedding**: Reduces detectability by preserving edge information
3. **Key Management**: Separate encryption key and embedding parameters
4. **Steganalysis Resistance**: Higher imperceptibility through edge-aware selection

## Performance Comparison

- **Standard LSB**: Uniform 1-bit embedding, lower PSNR
- **Adaptive LSB**: Intelligent 1-2 bit embedding, higher PSNR and capacity

## Author

AI Implementation for Secure Communication
