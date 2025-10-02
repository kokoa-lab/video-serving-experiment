from decouple import config

class Settings:
    DATABASE_URL: str = config("DATABASE_URL", default="mysql+mysqlconnector://user:password@localhost:3306/videoserver")
    SECRET_KEY: str = config("SECRET_KEY", default="your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_PATH: str = config("UPLOAD_PATH", default="./uploads")
    MAX_UPLOAD_SIZE: int = config("MAX_UPLOAD_SIZE", default=1073741824, cast=int)  # 1GB

settings = Settings()