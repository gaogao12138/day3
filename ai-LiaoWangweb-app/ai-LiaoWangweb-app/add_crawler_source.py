#!/usr/bin/env python3
"""
Add crawler source script
"""

from app import create_app, db
from app.models import CrawlerSource

# Create app instance
app = create_app()

with app.app_context():
    # Check if crawler source already exists
    existing = CrawlerSource.query.filter_by(name='百度搜索').first()
    
    if existing:
        print("百度搜索爬虫源已存在")
    else:
        # Create new crawler source
        new_source = CrawlerSource(
            name='百度搜索',
            description='使用百度搜索引擎获取数据',
            module_path='baidusearch',
            is_active=True
        )
        
        db.session.add(new_source)
        db.session.commit()
        print("百度搜索爬虫源添加成功")
    
    # List all crawler sources
    sources = CrawlerSource.query.all()
    print("\n当前爬虫源列表:")
    for source in sources:
        print(f"ID: {source.id}, 名称: {source.name}, 模块路径: {source.module_path}, 状态: {'启用' if source.is_active else '禁用'}")