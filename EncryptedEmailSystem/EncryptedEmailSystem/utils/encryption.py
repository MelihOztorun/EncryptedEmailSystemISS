from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
import base64

# --- RSA Key Generation ---
def generate_rsa_keys():
    """Generate RSA private/public keys"""
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    return private_key, public_key

# --- AES+RSA Encryption ---
def encrypt_message(message: str, recipient_public_key: str):
    """Encrypt message with AES and encrypt AES key with recipient's RSA public key"""
    # Generate AES session key
    session_key = get_random_bytes(32)  # AES-256

    # Encrypt message with AES
    cipher_aes = AES.new(session_key, AES.MODE_EAX)
    ciphertext, tag = cipher_aes.encrypt_and_digest(message.encode())

    # Encrypt AES session key with recipient's RSA public key
    recipient_key = RSA.import_key(recipient_public_key)
    cipher_rsa = PKCS1_OAEP.new(recipient_key)
    encrypted_session_key = cipher_rsa.encrypt(session_key)

    # Return all parts as base64 strings
    return {
        'encrypted_session_key': base64.b64encode(encrypted_session_key).decode(),
        'nonce': base64.b64encode(cipher_aes.nonce).decode(),
        'ciphertext': base64.b64encode(ciphertext).decode(),
        'tag': base64.b64encode(tag).decode()
    }

# --- AES+RSA Decryption ---
def decrypt_message(encrypted_data: dict, recipient_private_key: str):
    """Decrypt AES session key with RSA, then decrypt message"""
    encrypted_session_key = base64.b64decode(encrypted_data['encrypted_session_key'])
    nonce = base64.b64decode(encrypted_data['nonce'])
    ciphertext = base64.b64decode(encrypted_data['ciphertext'])
    tag = base64.b64decode(encrypted_data['tag'])

    # Decrypt AES key with RSA private key
    private_key = RSA.import_key(recipient_private_key)
    cipher_rsa = PKCS1_OAEP.new(private_key)
    session_key = cipher_rsa.decrypt(encrypted_session_key)

    # Decrypt message with AES
    cipher_aes = AES.new(session_key, AES.MODE_EAX, nonce=nonce)
    decrypted_message = cipher_aes.decrypt_and_verify(ciphertext, tag)
    return decrypted_message.decode()
