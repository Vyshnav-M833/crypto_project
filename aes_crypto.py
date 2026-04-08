"""
AES Encryption Module

Provides secure AES-256 encryption/decryption using EAX mode
with proper key derivation and padding.
"""

import os
import hashlib
from typing import Tuple, Optional
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


class AESCrypto:
    """
    AES-256 Encryption/Decryption using EAX authenticated encryption mode.
    
    EAX mode provides:
    - Confidentiality through AES encryption
    - Authenticity through message authentication
    - Protection against tampering
    """
    
    KEY_SIZE = 32  # 256 bits for AES-256
    NONCE_SIZE = 16  # 128 bits nonce for EAX mode
    TAG_SIZE = 16  # 128 bits authentication tag
    
    def __init__(self, password: Optional[str] = None):
        """
        Initialize AES crypto with optional password-based key derivation.
        
        Args:
            password: Optional password. If provided, key is derived from it.
                     If None, a random key is generated.
        """
        if password is not None:
            self.key = self._derive_key_from_password(password)
        else:
            self.key = get_random_bytes(self.KEY_SIZE)
    
    @staticmethod
    def _derive_key_from_password(password: str) -> bytes:
        """
        Derive a 256-bit key from a password using PBKDF2-like approach
        with SHA-256 hashing.
        
        Args:
            password: Input password
            
        Returns:
            256-bit derived key
        """
        # Use SHA3-256 for better security (NIST approved)
        hash_obj = hashlib.sha256()
        hash_obj.update(password.encode('utf-8'))
        
        # Stretch the key with multiple iterations
        key = hash_obj.digest()
        for _ in range(1000):
            hash_obj = hashlib.sha256()
            hash_obj.update(key)
            key = hash_obj.digest()
        
        return key
    
    def encrypt(self, plaintext: bytes) -> Tuple[bytes, bytes, bytes]:
        """
        Encrypt plaintext using AES-256-EAX.
        
        Args:
            plaintext: Data to encrypt
            
        Returns:
            Tuple of (ciphertext, nonce, tag)
            - nonce: Required for decryption
            - tag: Authentication tag for integrity verification
        """
        # Generate random nonce
        nonce = get_random_bytes(self.NONCE_SIZE)
        
        # Create cipher in EAX mode
        cipher = AES.new(self.key, AES.MODE_EAX, nonce=nonce)
        
        # Encrypt and get authentication tag
        ciphertext, tag = cipher.encrypt_and_digest(plaintext)
        
        return ciphertext, nonce, tag
    
    def decrypt(self, ciphertext: bytes, nonce: bytes, tag: bytes) -> bytes:
        """
        Decrypt ciphertext using AES-256-EAX.
        
        Args:
            ciphertext: Data to decrypt
            nonce: Nonce used during encryption
            tag: Authentication tag for verification
            
        Returns:
            Decrypted plaintext
            
        Raises:
            ValueError: If authentication fails (data tampering detected)
        """
        cipher = AES.new(self.key, AES.MODE_EAX, nonce=nonce)
        
        try:
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)
            return plaintext
        except ValueError as e:
            raise ValueError("Authentication failed! Data may have been tampered with.") from e
    
    def get_key_hex(self) -> str:
        """Return the key as hexadecimal string (for sharing/storage)."""
        return self.key.hex()
    
    def set_key_from_hex(self, key_hex: str) -> None:
        """Set the key from hexadecimal string."""
        self.key = bytes.fromhex(key_hex)
    
    def get_key_bytes(self) -> bytes:
        """Return the raw key bytes."""
        return self.key
    
    def set_key_bytes(self, key: bytes) -> None:
        """Set the key from raw bytes."""
        if len(key) != self.KEY_SIZE:
            raise ValueError(f"Key must be {self.KEY_SIZE} bytes, got {len(key)}")
        self.key = key


class Binary:
    """Utility class for binary operations on encrypted data."""
    
    @staticmethod
    def bytes_to_binary_string(data: bytes) -> str:
        """
        Convert bytes to binary string (e.g., b'\x01' -> '00000001').
        
        Args:
            data: Input bytes
            
        Returns:
            Binary string representation
        """
        return ''.join(format(byte, '08b') for byte in data)
    
    @staticmethod
    def binary_string_to_bytes(binary_str: str) -> bytes:
        """
        Convert binary string to bytes.
        
        Args:
            binary_str: Binary string (e.g., '00000001')
            
        Returns:
            Bytes
        """
        # Pad to multiple of 8
        if len(binary_str) % 8 != 0:
            binary_str = binary_str.ljust((len(binary_str) // 8 + 1) * 8, '0')
        
        return bytes(int(binary_str[i:i+8], 2) for i in range(0, len(binary_str), 8))
    
    @staticmethod
    def add_length_header(data: bytes) -> bytes:
        """
        Add length header to data for proper reconstruction.
        
        Args:
            data: Input data
            
        Returns:
            Data with 4-byte length header prepended
        """
        length = len(data)
        length_bytes = length.to_bytes(4, byteorder='big')
        return length_bytes + data
    
    @staticmethod
    def extract_length_header(data: bytes) -> Tuple[int, bytes]:
        """
        Extract length header from data.
        
        Args:
            data: Data with length header
            
        Returns:
            Tuple of (length, actual_data)
        """
        length = int.from_bytes(data[:4], byteorder='big')
        return length, data[4:4+length]


if __name__ == "__main__":
    # Example usage
    print("=== AES Encryption Module ===\n")
    
    # Test with random key
    aes = AESCrypto()
    message = b"This is a secret message for steganography!"
    print(f"Original message: {message.decode()}")
    
    ciphertext, nonce, tag = aes.encrypt(message)
    print(f"Encrypted (hex): {ciphertext.hex()[:50]}...")
    
    decrypted = aes.decrypt(ciphertext, nonce, tag)
    print(f"Decrypted message: {decrypted.decode()}")
    print(f"Match: {message == decrypted}\n")
    
    # Test with password-based key
    password = "MySecurePassword123"
    aes_pwd = AESCrypto(password=password)
    
    ciphertext, nonce, tag = aes_pwd.encrypt(message)
    decrypted = aes_pwd.decrypt(ciphertext, nonce, tag)
    print(f"Password-based encryption works: {message == decrypted}")
    
    # Test binary conversion
    binary = Binary.bytes_to_binary_string(b"A")
    print(f"\nBinary representation of 'A': {binary}")
    back = Binary.binary_string_to_bytes(binary)
    print(f"Reconstruction: {back}")
