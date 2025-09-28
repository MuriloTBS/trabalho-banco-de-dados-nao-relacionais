
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json

# Correção: Usar importações relativas para módulos dentro do mesmo pacote (chat_app)
from database import db_client # Era 'from database import db_client, get_database'
from ws_manager import ws_manager
from models import MessageOut
from routes import messages # Importa o módulo 'messages' dentro da subpasta 'routes'

app = FastAPI(
    title="Real-time Chat App",
    description="A simple real-time chat application using FastAPI, MongoDB, and WebSockets.",
    version="1.0.0"
)

# Monta arquivos estáticos (para o frontend HTML)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Inclui as rotas REST para mensagens
app.include_router(messages.router, prefix="/api", tags=["messages"])

@app.on_event("startup")
async def startup_db_client():
    """
    Conecta ao MongoDB ao iniciar a aplicação.
    """
    await db_client.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    """
    Fecha a conexão com o MongoDB ao encerrar a aplicação.
    """
    await db_client.close()

@app.get("/", response_class=HTMLResponse)
async def get_chat_page():
    """
    Serve a página HTML principal do chat.
    """
    # Caminho para o arquivo HTML
    html_file_path = Path("static/index.html")
    if not html_file_path.exists():
        return HTMLResponse("<h1>index.html not found in static folder!</h1>", status_code=500)
    with open(html_file_path, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    """
    Endpoint WebSocket para comunicação em tempo real.
    Gerencia a conexão e o broadcasting de novas mensagens.
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Não há lógica ativa de recebimento de mensagens do cliente via WS neste projeto
            # porque as mensagens são criadas via POST /api/messages/
            # e então transmitidas via broadcast.
            # Este loop apenas mantém a conexão aberta.
            _ = await websocket.receive_text() # Recebe, mas ignora o conteúdo
            pass

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        print(f"Client #{client_id} disconnected.")
    except Exception as e:
        print(f"Erro no WebSocket para o cliente #{client_id}: {e}")
        ws_manager.disconnect(websocket)

@app.post("/broadcast_message/")
async def broadcast_message_via_http(message: MessageOut):
    """
    Endpoint HTTP para testar o broadcast de mensagens.
    Em um cenário real, este seria acionado *após* uma mensagem ser salva no DB
    (por exemplo, dentro do método create_message em routes/messages.py),
    para notificar todos os clientes via WebSocket.
    """
    await ws_manager.broadcast(message.dict(by_alias=True))
    return {"status": "broadcasted", "message_id": str(message.id)}