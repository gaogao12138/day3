from app.models import db, CrawlerSource
from run import app

with app.app_context():
    print('Current crawler sources:')
    for cs in CrawlerSource.query.all():
        print(f'ID: {cs.id}, Name: {cs.name}, Module: {cs.module_path}, Active: {cs.is_active}')