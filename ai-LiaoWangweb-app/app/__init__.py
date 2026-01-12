import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.from_object('app.config.Config')

db = SQLAlchemy(app)

from app.routes import main_bp, ai_bp

app.register_blueprint(main_bp, url_prefix='/')
app.register_blueprint(ai_bp, url_prefix='/ai')

with app.app_context():
    db.create_all()