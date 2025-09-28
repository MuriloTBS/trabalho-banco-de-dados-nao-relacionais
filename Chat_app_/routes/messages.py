
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime

from models import MessageOut, MessageIn, serialize_message
from ws_manager import ws_manager
from database import get_database

router = APIRouter()

@router.post("/messages/", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
async def create_message(
    message: MessageIn,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Cria uma nova mensagem e a salva no banco de dados.
    """
    # Adiciona o timestamp antes de salvar
    message_data = message.dict()
    message_data["timestamp"] = datetime.utcnow()

    result = await db["messages"].insert_one(message_data)
    created_message = await db["messages"].find_one({"_id": result.inserted_id})

    if created_message:
        message_out = MessageOut.from_mongo(created_message)
        # Broadcast the new message to all connected WebSocket clients
        await ws_manager.broadcast(serialize_message(message_out.dict(by_alias=True)))
        return message_out
    raise HTTPException(status_code=500, detail="Failed to create message")


@router.get("/messages/", response_model=List[MessageOut])
async def get_messages(
    limit: int = 20,
    before_id: Optional[str] = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Retorna uma lista de mensagens.
    Pode ser filtrado por 'before_id' para paginação (mensagens mais antigas que o ID fornecido).
    """
    query = {}
    if before_id:
        try:
            # Garante que before_id é um ObjectId válido
            query["_id"] = {"$lt": ObjectId(before_id)}
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid 'before_id' format. Must be a valid ObjectId."
            )

    messages_cursor = db["messages"].find(query).sort("timestamp", -1).limit(limit)
    messages = [MessageOut.from_mongo(message) async for message in messages_cursor]
    return messages