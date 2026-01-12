import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # OpenAI配置
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY') or 'your-openai-api-key'
    OPENAI_MODEL = 'gpt-3.5-turbo'
    
    # WebSocket/SSE配置
    WS_MAX_CONNECTIONS = 100
    SSE_MAX_CLIENTS = 100