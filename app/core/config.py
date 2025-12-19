from dotenv import load_dotenv
import os
from pathlib import Path

load_dotenv(dotenv_path=Path('.') / '.env')

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./dev.db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev_jwt_secret")
    JWT_ALG: str = os.getenv("JWT_ALG", "HS256")
    ACCESS_TOKEN_EXPIRES: int = int(os.getenv("ACCESS_TOKEN_EXPIRES_SECONDS", "900"))
    REFRESH_TOKEN_EXPIRES: int = int(os.getenv("REFRESH_TOKEN_EXPIRES_SECONDS", str(14*24*3600)))
    FERNET_KEY: str = os.getenv("FERNET_KEY", "")

settings = Settings()
