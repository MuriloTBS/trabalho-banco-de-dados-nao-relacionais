
from fastapi import WebSocket
from typing import List, Dict
import json

class WSManager:
    """
    Gerencia as conexões WebSocket ativas e o broadcasting de mensagens.
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """
        Adiciona uma nova conexão WebSocket à lista de conexões ativas.
        """
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """
        Remove uma conexão WebSocket da lista de conexões ativas.
        """
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        """
        Envia uma mensagem para uma conexão WebSocket específica.
        """
        await websocket.send_text(message)

    async def broadcast(self, message: Dict):
        """
        Envia uma mensagem (em formato JSON) para todas as conexões ativas.
        """
        message_json = json.dumps(message)
        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except RuntimeError:
                # Tratar casos onde a conexão pode ter sido fechada inesperadamente
                print(f"Erro ao enviar mensagem para WebSocket: {connection}. Removendo.")
                self.disconnect(connection)

# Instância global do gerenciador de WebSockets
ws_manager = WSManager()