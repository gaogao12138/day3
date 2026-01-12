import os
import json
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
app.config.from_object('app.config.Config')

CORS(app, resources={r"/*": {"origins": "*"}})

db = SQLAlchemy(app)

from app.models import User, CrawlerSource, CollectionTask, CollectionResult, AIModel, TokenUsage, DeepCollection
from app.routes import main_bp, ai_bp, crawler_bp, collection_bp, deep_collection_bp

app.register_blueprint(main_bp, url_prefix='/')
app.register_blueprint(ai_bp, url_prefix='/ai')
app.register_blueprint(crawler_bp, url_prefix='/crawler')
app.register_blueprint(collection_bp, url_prefix='/collection')
app.register_blueprint(deep_collection_bp, url_prefix='/deep')

with app.app_context():
    db.create_all()

    # 检查是否存在管理员用户，不存在则创建
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(username='admin')
        admin_user.set_password('admin')
        db.session.add(admin_user)
        db.session.commit()
    
    # 检查是否存在百度搜索爬虫源，不存在则创建
    baidu_crawler = CrawlerSource.query.filter_by(name='百度搜索').first()
    if not baidu_crawler:
        baidu_config = {
            "search": {
                "base_url": "https://www.baidu.com/s",
                "timeout": 15,
                "max_retries": 3
            },
            "headers": {
                "Host": "www.baidu.com",
                "Cache-Control": "max-age=0",
                "Sec-Ch-Ua": "\"Not:A-Brand\";v=\"99\", \"Chromium\";v=\"112\"",
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": "\"Windows\"",
                "Upgrade-Insecure-Requests": "1",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-User": "?1",
                "Sec-Fetch-Dest": "document",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "zh-CN,zh;q=0.9",
                "Connection": "close",
                "Referer": "https://www.baidu.com/"
            },
            "delay": {
                "before_request": [0.5, 1.5],
                "before_retry": [1, 2]
            },
            "default_source": "www.baidu.com"
        }
        
        baidu_crawler = CrawlerSource(
            name='百度搜索',
            description='百度搜索引擎爬虫',
            module_path='dist.baidusearch.search_cli',
            config=json.dumps(baidu_config),
            is_active=True
        )
        db.session.add(baidu_crawler)
        db.session.commit()
    
    # 检查是否存在百度新闻搜索爬虫源，不存在则创建
    baidu_news_crawler = CrawlerSource.query.filter_by(name='百度新闻搜索').first()
    if not baidu_news_crawler:
        baidu_news_config = {
            "search": {
                "base_url": "https://news.baidu.com/ns",
                "timeout": 15,
                "max_retries": 3
            },
            "headers": {
                "Host": "news.baidu.com",
                "Cache-Control": "max-age=0",
                "Sec-Ch-Ua": "\"Not:A-Brand\";v=\"99\", \"Chromium\";v=\"112\"",
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": "\"Windows\"",
                "Upgrade-Insecure-Requests": "1",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-User": "?1",
                "Sec-Fetch-Dest": "document",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "zh-CN,zh;q=0.9",
                "Connection": "close",
                "Referer": "https://news.baidu.com/"
            },
            "delay": {
                "before_request": [0.5, 1.5],
                "before_retry": [1, 2]
            },
            "default_source": "news.baidu.com"
        }
        
        baidu_news_crawler = CrawlerSource(
            name='百度新闻搜索',
            description='百度新闻搜索引擎爬虫',
            module_path='dist.baidusearch.news_cli',
            config=json.dumps(baidu_news_config),
            is_active=True
        )
        db.session.add(baidu_news_crawler)
        db.session.commit()
    
    # 检查是否存在Bing搜索爬虫源，不存在则创建
    bing_crawler = CrawlerSource.query.filter_by(name='Bing搜索').first()
    if not bing_crawler:
        bing_config = {
            "search": {
                "base_url": "https://www.bing.com/search",
                "timeout": 15,
                "max_retries": 3
            },
            "headers": {
                "Host": "www.bing.com",
                "Cache-Control": "max-age=0",
                "Sec-Ch-Ua": "\"Not:A-Brand\";v=\"99\", \"Chromium\";v=\"112\"",
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": "\"Windows\"",
                "Upgrade-Insecure-Requests": "1",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-User": "?1",
                "Sec-Fetch-Dest": "document",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "zh-CN,zh;q=0.9",
                "Connection": "close",
                "Referer": "https://www.bing.com/"
            },
            "delay": {
                "before_request": [0.5, 1.5],
                "before_retry": [1, 2]
            },
            "default_source": "www.bing.com"
        }
        
        bing_crawler = CrawlerSource(
            name='Bing搜索',
            description='Bing搜索引擎爬虫',
            module_path='dist.bingsearch.search_cli',
            config=json.dumps(bing_config),
            is_active=True
        )
        db.session.add(bing_crawler)
        db.session.commit()
    
    # 检查是否存在GitHub趋势爬虫源，不存在则创建
    github_crawler = CrawlerSource.query.filter_by(name='GitHub趋势').first()
    if not github_crawler:
        github_config = {
            "search": {
                "base_url": "https://github.com/trending",
                "timeout": 15,
                "max_retries": 3
            },
            "headers": {
                "Host": "github.com",
                "Cache-Control": "max-age=0",
                "Sec-Ch-Ua": "\"Not:A-Brand\";v=\"99\", \"Chromium\";v=\"112\"",
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": "\"Windows\"",
                "Upgrade-Insecure-Requests": "1",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-User": "?1",
                "Sec-Fetch-Dest": "document",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "zh-CN,zh;q=0.9",
                "Connection": "close",
                "Referer": "https://github.com/"
            },
            "delay": {
                "before_request": [0.5, 1.5],
                "before_retry": [1, 2]
            },
            "default_source": "github.com"
        }
        
        github_crawler = CrawlerSource(
            name='GitHub趋势',
            description='GitHub趋势项目爬虫',
            module_path='dist.githubtrending.trending_cli',
            config=json.dumps(github_config),
            is_active=True
        )
        db.session.add(github_crawler)
        db.session.commit()
