import os
from dotenv import load_dotenv

load_dotenv() # Carrega variáveis de ambiente do .env

class Settings:
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017/")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "chat_db")
    # Outras configurações podem ser adicionadas aqui, como chaves de API, etc.

settings = Settings()
