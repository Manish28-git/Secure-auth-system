import base64
import os
import pyotp
import qrcode
import io
from cryptography.fernet import Fernet
from app.core.config import settings



# 1) GENERATE TOTP SECRET

def generate_totp_secret() -> str:
    return pyotp.random_base32()  



# 2) LOAD FERNET ENCRYPTION KEY


if not settings.FERNET_KEY:
    raise RuntimeError("FERNET_KEY is missing in .env file. Generate one using Fernet.generate_key().")

fernet = Fernet(settings.FERNET_KEY.encode())



# 3) ENCRYPT / DECRYPT TOTP SECRET

def encrypt_secret(secret: str) -> str:
    return fernet.encrypt(secret.encode()).decode()


def decrypt_secret(token: str) -> str:
    return fernet.decrypt(token.encode()).decode()



# 4) GENERATE QR CODE (BASE64 PNG)

def generate_qr_code(otp_uri: str) -> str:
    """
    Takes the otpauth:// URI and returns a base64 PNG QR code.
    """
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(otp_uri)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()

    return b64
