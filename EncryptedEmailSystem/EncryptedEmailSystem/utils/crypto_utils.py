from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64
import hashlib

def password_to_key(password_text):
    """Kullanıcının girdiği metin şifresini 16 byte AES anahtarına dönüştürür"""
    # SHA-256 kullanıp ilk 16 byte'ı alıyoruz (Basit ve etkili)
    return hashlib.sha256(password_text.encode()).digest()[:16]

def hash_key(key_bytes):
    """Anahtarın doğruluğunu kontrol etmek için hash"""
    return hashlib.sha256(key_bytes).hexdigest()

def encrypt_message(message, key):
    """Mesajı verilen anahtarla şifreler"""
    try:
        cipher = AES.new(key, AES.MODE_CBC)
        ct_bytes = cipher.encrypt(pad(message.encode('utf-8'), AES.block_size))
        # IV + Şifreli Veri'yi birleştirip Base64 yapıyoruz
        return base64.b64encode(cipher.iv + ct_bytes).decode('utf-8')
    except Exception as e:
        print(f"Encryption error: {e}")
        return None

def decrypt_message(encrypted_message, key):
    """Şifreli mesajı çözer"""
    try:
        data = base64.b64decode(encrypted_message)
        iv = data[:16] # İlk 16 byte IV
        ct = data[16:] # Geri kalanı şifreli veri
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(ct), AES.block_size)
        return decrypted.decode('utf-8')
    except (ValueError, KeyError) as e:
        return None