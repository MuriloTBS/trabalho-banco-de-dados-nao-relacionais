from motor.motor_asyncio import AsyncIOMotorClient
from config import settings  # Importação relativa para o módulo config dentro do mesmo pacote

class MongoDB:
    """
    Gerencia a conexão e desconexão com o banco de dados MongoDB.
    """
    client: AsyncIOMotorClient = None
    database = None

    async def connect(self):
        """
        Estabelece a conexão com o MongoDB Atlas usando a URL das configurações.
        Inicializa o cliente e seleciona o banco de dados especificado.
        """
        self.client = AsyncIOMotorClient(settings.MONGO_URL)
        self.database = self.client[settings.MONGO_DB_NAME]
        print(f"Conectado ao MongoDB: {settings.MONGO_DB_NAME}")

    async def close(self):
        """
        Fecha a conexão ativa com o MongoDB Atlas, se existir.
        """
        if self.client:
            self.client.close()
            print("Conexão com MongoDB fechada.")

# Instância global do banco de dados para ser importada em outros módulos.
# Esta instância é responsável por gerenciar a conexão.
db_client = MongoDB()

async def get_database():
    """
    Dependência (FastAPI) para obter o objeto do banco de dados.
    Esta função será injetada nas rotas que precisam acessar o DB.
    """
    return db_client.database
