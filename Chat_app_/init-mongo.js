// Script de inicialização do MongoDB
// Este script é executado quando o container MongoDB é criado pela primeira vez

// Conecta ao banco de dados chat_db
db = db.getSiblingDB('chat_db');

// Cria um usuário específico para a aplicação
db.createUser({
  user: 'chat_user',
  pwd: 'chat_password',
  roles: [
    {
      role: 'readWrite',
      db: 'chat_db'
    }
  ]
});

// Cria a coleção de mensagens com validação de schema
db.createCollection('messages', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['username', 'content', 'timestamp'],
      properties: {
        username: {
          bsonType: 'string',
          minLength: 1,
          maxLength: 50,
          description: 'Nome do usuário - obrigatório e deve ser uma string entre 1 e 50 caracteres'
        },
        content: {
          bsonType: 'string',
          minLength: 1,
          maxLength: 500,
          description: 'Conteúdo da mensagem - obrigatório e deve ser uma string entre 1 e 500 caracteres'
        },
        timestamp: {
          bsonType: 'date',
          description: 'Timestamp da mensagem - obrigatório e deve ser uma data'
        }
      }
    }
  }
});

// Cria índices para melhor performance
db.messages.createIndex({ timestamp: -1 }); // Índice para ordenação por data (mais recentes primeiro)
db.messages.createIndex({ username: 1 }); // Índice para busca por usuário

// Insere algumas mensagens de exemplo (opcional)
db.messages.insertMany([
  {
    username: 'Sistema',
    content: 'Bem-vindos ao chat! 🎉',
    timestamp: new Date()
  },
  {
    username: 'Admin',
    content: 'Chat inicializado com sucesso usando Docker e MongoDB!',
    timestamp: new Date()
  }
]);

print('✅ Banco de dados chat_db inicializado com sucesso!');
print('📊 Coleções criadas: messages');
print('👤 Usuário criado: chat_user');
print('🔍 Índices criados para otimização de consultas');
print('💬 Mensagens de exemplo inseridas');