import os
from openai import OpenAI
from app import db
from app.models import AIModel, TokenUsage

class AIService:
    def __init__(self, model_id=None):
        if model_id:
            self.model = AIModel.query.get(model_id)
            if self.model:
                self.client = OpenAI(api_key=self.model.api_key, base_url=self.model.api_url)
                self.model_name = self.model.model_name
            else:
                self.client = None
                self.model_name = None
        else:
            # Get the first active model as default
            self.model = AIModel.query.filter_by(is_active=True).first()
            if self.model:
                self.client = OpenAI(api_key=self.model.api_key, base_url=self.model.api_url)
                self.model_name = self.model.model_name
            else:
                self.client = None
                self.model_name = None
    
    def generate_response(self, prompt, model_id=None):
        if model_id:
            model = AIModel.query.get(model_id)
            if not model:
                raise Exception("Model not found")
            client = OpenAI(api_key=model.api_key, base_url=model.api_url)
            model_name = model.model_name
            system_prompt = model.system_prompt or "你是一个AI智能政企瞭望舆情数据采集与分析系统的助手，负责提供专业的数据分析和处理建议。"
        elif self.client and self.model:
            client = self.client
            model_name = self.model_name
            system_prompt = self.model.system_prompt or "你是一个AI智能政企瞭望舆情数据采集与分析系统的助手，负责提供专业的数据分析和处理建议。"
        else:
            raise Exception("No active AI model configured")
        
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
        
        # Record token usage if model is specified
        if model_id:
            token_usage = TokenUsage(
                model_id=model_id,
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.total_tokens
            )
            db.session.add(token_usage)
            db.session.commit()
        
        return response.choices[0].message.content
    
    def get_status(self):
        if self.client and self.model:
            return {
                "status": "online",
                "model": self.model_name,
                "model_id": self.model.id,
                "api_url": self.model.api_url,
                "api_key_configured": bool(self.model.api_key)
            }
        else:
            active_models = AIModel.query.filter_by(is_active=True).count()
            return {
                "status": "offline" if active_models == 0 else "partially online",
                "active_models": active_models,
                "total_models": AIModel.query.count()
            }
    
    def get_available_models(self):
        models = AIModel.query.all()
        return [
            {
                "id": model.id,
                "name": model.name,
                "model_name": model.model_name,
                "api_url": model.api_url,
                "is_active": model.is_active
            }
            for model in models
        ]