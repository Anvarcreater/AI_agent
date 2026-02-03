"""
Encryption service for secure API key storage.
"""
from cryptography.fernet import Fernet
from app.config import settings
import base64
import hashlib


class EncryptionService:
    """Service for encrypting and decrypting sensitive data."""
    
    def __init__(self):
        # Derive a key from the secret key
        key = hashlib.sha256(settings.encryption_key.encode()).digest()
        self.cipher = Fernet(base64.urlsafe_b64encode(key))
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt plaintext string.
        
        Args:
            plaintext: String to encrypt
            
        Returns:
            Encrypted string (base64 encoded)
        """
        encrypted = self.cipher.encrypt(plaintext.encode())
        return encrypted.decode()
    
    def decrypt(self, encrypted: str) -> str:
        """
        Decrypt encrypted string.
        
        Args:
            encrypted: Encrypted string (base64 encoded)
            
        Returns:
            Decrypted plaintext string
        """
        decrypted = self.cipher.decrypt(encrypted.encode())
        return decrypted.decode()


# Global encryption service instance
encryption_service = EncryptionService()
