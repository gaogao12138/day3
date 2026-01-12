import os
from openai import OpenAI
from app.config import Config

class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL
    
    def generate_response(self, prompt):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个AI智能政企瞭望舆情数据采集与分析系统的助手，负责提供专业的数据分析和处理建议。"},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    
    def get_status(self):
        return {
            "status": "online",
            "model": self.model,
            "api_key_configured": bool(Config.OPENAI_API_KEY and Config.OPENAI_API_KEY != "your-openai-api-key")
        }