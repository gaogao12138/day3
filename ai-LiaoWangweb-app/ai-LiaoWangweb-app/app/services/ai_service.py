import os
from openai import OpenAI
from app import db
from app.models import AIModel, TokenUsage

class AIService:
    def __init__(self, model_id=None):
        self.model_id = model_id
        self.model = None
        self.client = None
        self.model_name = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化AI客户端"""
        if self.model_id:
            self.model = AIModel.query.get(self.model_id)
        else:
            # Get the first active model as default
            self.model = AIModel.query.filter_by(is_active=True).first()
        
        if self.model and self._validate_model_config(self.model):
            try:
                self.client = OpenAI(api_key=self.model.api_key, base_url=self.model.api_url)
                self.model_name = self.model.model_name
                print(f"AI客户端初始化成功: {self.model_name}")
            except Exception as e:
                print(f"AI客户端初始化失败: {str(e)}")
                self.client = None
                self.model_name = None
        else:
            self.client = None
            self.model_name = None
    
    def _validate_model_config(self, model):
        """验证模型配置是否有效"""
        if not model:
            return False
        if not model.api_key:
            print("模型配置无效: 缺少API密钥")
            return False
        if not model.api_url:
            print("模型配置无效: 缺少API URL")
            return False
        if not model.model_name:
            print("模型配置无效: 缺少模型名称")
            return False
        return True
    
    def generate_response(self, prompt, model_id=None):
        """生成AI响应"""
        # 验证输入
        if not prompt:
            raise Exception("Prompt is required")
        
        # 选择模型
        if model_id:
            model = AIModel.query.get(model_id)
            if not model:
                raise Exception("Model not found")
            if not self._validate_model_config(model):
                raise Exception("Model configuration is invalid")
            
            client = OpenAI(api_key=model.api_key, base_url=model.api_url)
            model_name = model.model_name
            system_prompt = model.system_prompt or "你是一个AI智能政企瞭望舆情数据采集与分析系统的助手，负责提供专业的数据分析和处理建议。"
        elif self.client and self.model:
            client = self.client
            model_name = self.model_name
            system_prompt = self.model.system_prompt or "你是一个AI智能政企瞭望舆情数据采集与分析系统的助手，负责提供专业的数据分析和处理建议。"
        else:
            raise Exception("No active AI model configured")
        
        # 调用AI模型
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            
            # 记录令牌使用
            if model_id:
                self._record_token_usage(model_id, response.usage)
            elif self.model:
                self._record_token_usage(self.model.id, response.usage)
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"AI生成响应失败: {str(e)}")
            raise Exception(f"AI generation failed: {str(e)}")
    
    def _record_token_usage(self, model_id, usage):
        """记录令牌使用情况"""
        try:
            token_usage = TokenUsage(
                model_id=model_id,
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens
            )
            db.session.add(token_usage)
            db.session.commit()
            print(f"令牌使用记录成功: 模型 {model_id}, 总令牌 {usage.total_tokens}")
        except Exception as e:
            print(f"记录令牌使用失败: {str(e)}")
            db.session.rollback()
    
    def get_status(self):
        """获取AI服务状态"""
        status_info = {
            "total_models": AIModel.query.count(),
            "active_models": AIModel.query.filter_by(is_active=True).count()
        }
        
        if self.client and self.model:
            # 测试模型连接
            try:
                # 发送简单测试请求
                test_response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": "你是一个测试助手"},
                        {"role": "user", "content": "测试连接"}
                    ],
                    max_tokens=10
                )
                status_info.update({
                    "status": "online",
                    "model": self.model_name,
                    "model_id": self.model.id,
                    "api_url": self.model.api_url,
                    "api_key_configured": True,
                    "connection_test": "success"
                })
            except Exception as e:
                status_info.update({
                    "status": "error",
                    "model": self.model_name,
                    "model_id": self.model.id,
                    "api_url": self.model.api_url,
                    "api_key_configured": True,
                    "connection_test": f"failed: {str(e)}"
                })
        else:
            status_info.update({
                "status": "offline" if status_info["active_models"] == 0 else "partially online",
                "connection_test": "no active model"
            })
        
        return status_info
    
    def get_available_models(self):
        """获取可用模型列表"""
        models = AIModel.query.all()
        model_list = []
        
        for model in models:
            # 验证模型配置
            is_config_valid = self._validate_model_config(model)
            
            # 测试模型连接
            connection_status = "unknown"
            if is_config_valid:
                try:
                    test_client = OpenAI(api_key=model.api_key, base_url=model.api_url)
                    test_response = test_client.chat.completions.create(
                        model=model.model_name,
                        messages=[
                            {"role": "system", "content": "测试助手"},
                            {"role": "user", "content": "测试"}
                        ],
                        max_tokens=10
                    )
                    connection_status = "connected"
                except Exception as e:
                    connection_status = f"error: {str(e)[:50]}"
            
            model_list.append({
                "id": model.id,
                "name": model.name,
                "model_name": model.model_name,
                "api_url": model.api_url,
                "is_active": model.is_active,
                "config_valid": is_config_valid,
                "connection_status": connection_status,
                "created_at": model.created_at.isoformat() if model.created_at else None,
                "updated_at": model.updated_at.isoformat() if model.updated_at else None
            })
        
        return model_list
    
    def test_model_connection(self, model_id):
        """测试模型连接"""
        model = AIModel.query.get(model_id)
        if not model:
            return {"status": "error", "message": "Model not found"}
        
        if not self._validate_model_config(model):
            return {"status": "error", "message": "Invalid model configuration"}
        
        try:
            client = OpenAI(api_key=model.api_key, base_url=model.api_url)
            response = client.chat.completions.create(
                model=model.model_name,
                messages=[
                    {"role": "system", "content": "测试助手"},
                    {"role": "user", "content": "测试连接"}
                ],
                max_tokens=10
            )
            return {"status": "success", "message": "Connection successful", "response": response.choices[0].message.content[:50]}
        except Exception as e:
            return {"status": "error", "message": f"Connection failed: {str(e)}"}