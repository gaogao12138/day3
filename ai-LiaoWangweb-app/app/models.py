from app import db
import bcrypt
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    
    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

class CrawlerSource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))
    module_path = db.Column(db.String(200), nullable=False)
    config = db.Column(db.Text)  # JSON string for configuration
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

class CollectionTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    keyword = db.Column(db.String(100), nullable=False)
    crawler_source_id = db.Column(db.Integer, db.ForeignKey('crawler_source.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, running, completed, failed
    result_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Relationship
    crawler_source = db.relationship('CrawlerSource', backref=db.backref('tasks', lazy=True))

class CollectionResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('collection_task.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    content = db.Column(db.Text)
    publish_time = db.Column(db.DateTime, nullable=True)
    collected_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    source = db.Column(db.String(100))  # 来源信息
    is_saved = db.Column(db.Boolean, default=False)  # 是否已保存
    image = db.Column(db.String(500))  # 图片URL
    
    # Relationship
    task = db.relationship('CollectionTask', backref=db.backref('results', lazy=True))

class AIModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    api_url = db.Column(db.String(500), nullable=False)
    api_key = db.Column(db.String(255), nullable=False)
    model_name = db.Column(db.String(100), nullable=False)
    system_prompt = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

class TokenUsage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    model_id = db.Column(db.Integer, db.ForeignKey('ai_model.id'), nullable=False)
    prompt_tokens = db.Column(db.Integer, nullable=False)
    completion_tokens = db.Column(db.Integer, nullable=False)
    total_tokens = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    
    # Relationship
    model = db.relationship('AIModel', backref=db.backref('token_usages', lazy=True))

class DeepCollection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.Integer, db.ForeignKey('collection_result.id'), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    title = db.Column(db.String(255))
    content = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, running, completed, failed
    error_message = db.Column(db.Text)
    is_success = db.Column(db.Boolean, default=False)
    collected_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, server_default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    
    # Relationship
    source = db.relationship('CollectionResult', backref=db.backref('deep_collections', lazy=True))