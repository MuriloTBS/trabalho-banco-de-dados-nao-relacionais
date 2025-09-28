# chat_app/models

from pydantic import BaseModel, Field, ValidationError, root_validator
from datetime import datetime
from typing import Optional, List, Dict, Any
from bson import ObjectId

# Para lidar com ObjectId do MongoDB no Pydantic
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, info=None):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        json_schema = handler(core_schema)
        json_schema.update(type="string")
        return json_schema

class MessageIn(BaseModel):
    """
    Modelo de entrada para uma nova mensagem.
    Usado para validação ao receber dados de um cliente.
    """
    username: str = Field(..., min_length=1, max_length=50)
    content: str = Field(..., min_length=1, max_length=500)

    @root_validator(pre=True)
    def validate_content_not_empty(cls, values):
        """Garante que a mensagem não seja salva se o conteúdo estiver vazio."""
        if 'content' in values and not values['content'].strip():
            raise ValueError('Message content cannot be empty.')
        return values

class MessageOut(BaseModel):
    """
    Modelo de saída para uma mensagem.
    Inclui o ID gerado pelo MongoDB e o timestamp.
    """
    id: PyObjectId = Field(alias="_id")
    username: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

    @classmethod
    def from_mongo(cls, data: Dict[str, Any]) -> "MessageOut":
        """
        Converte um dicionário do MongoDB (com ObjectId) para um objeto MessageOut.
        """
        if not data:
            return None
        # data['_id'] = str(data['_id']) # Já tratado pelo json_encoders e PyObjectId
        return cls(**data)

def serialize_message(message_data: Dict) -> Dict:
    """
    Função auxiliar para serializar um documento do MongoDB para o formato esperado.
    Converte ObjectId para string.
    """
    if not message_data:
        return None
    # Convert ObjectId to string
    if "_id" in message_data:
        message_data["_id"] = str(message_data["_id"])
    # Convert datetime to ISO format
    if "timestamp" in message_data and hasattr(message_data["timestamp"], "isoformat"):
        message_data["timestamp"] = message_data["timestamp"].isoformat()
    return message_data
