#!/usr/bin/env python3
"""
手动运行百度新闻采集任务以测试图片存储
"""

from app import app, db
from app.models import CollectionTask, CollectionResult, CrawlerSource
from app.services.crawler_service import crawler_service
from datetime import datetime

def run_baidu_news_collection():
    """运行百度新闻采集任务"""
    with app.app_context():
        try:
            # 检查是否存在百度新闻爬虫源（使用正确的名称）
            baidu_news_source = CrawlerSource.query.filter_by(name='百度新闻搜索').first()
            
            if not baidu_news_source:
                print("错误：未找到百度新闻搜索爬虫源")
                return None
            
            print(f"找到百度新闻搜索爬虫源，ID: {baidu_news_source.id}")
            
            # 创建采集任务
            keyword = "人工智能"
            new_task = CollectionTask(
                keyword=keyword,
                crawler_source_id=baidu_news_source.id,
                status='running'
            )
            db.session.add(new_task)
            db.session.commit()
            print(f"创建了采集任务，ID: {new_task.id}，关键字: {keyword}")
            
            # 执行爬虫
            results = crawler_service.search_baidu_news(keyword, page=1, count=5)
            print(f"爬虫返回了 {len(results)} 条结果")
            
            # 打印爬虫结果（包含图片URL）
            for i, result in enumerate(results, 1):
                print(f"\n第{i}条爬虫结果:")
                print(f"标题: {result.get('title')}")
                print(f"图片URL: {result.get('image')}")
            
            # 保存采集结果
            result_count = 0
            for result in results:
                if 'title' in result and 'url' in result:
                    # 解析发布时间
                    publish_time = datetime.now()
                    if 'time' in result and result['time']:
                        try:
                            publish_time = datetime.strptime(result['time'], '%Y-%m-%d')
                        except ValueError:
                            publish_time = datetime.now()
                    
                    new_result = CollectionResult(
                        task_id=new_task.id,
                        title=result['title'],
                        url=result['url'],
                        content=result.get('content', ''),
                        publish_time=publish_time,
                        source=result.get('source', baidu_news_source.name),
                        image=result.get('image')  # 保存图片URL
                    )
                    db.session.add(new_result)
                    result_count += 1
            
            # 更新任务状态
            new_task.status = 'completed'
            new_task.result_count = result_count
            new_task.completed_at = datetime.now()
            db.session.commit()
            print(f"\n任务完成，保存了 {result_count} 条结果")
            
            # 验证数据库中是否存储了图片URL
            saved_results = CollectionResult.query.filter_by(task_id=new_task.id).all()
            print(f"\n从数据库中读取了 {len(saved_results)} 条结果:")
            for i, saved_result in enumerate(saved_results, 1):
                print(f"\n第{i}条数据库结果:")
                print(f"标题: {saved_result.title}")
                print(f"图片URL: {saved_result.image}")
                print(f"是否有图片URL: {'是' if saved_result.image else '否'}")
            
            return new_task.id
            
        except Exception as e:
            db.session.rollback()
            print(f"执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

if __name__ == "__main__":
    print("开始运行百度新闻采集任务...")
    task_id = run_baidu_news_collection()
    if task_id:
        print(f"\n任务执行完成，任务ID: {task_id}")
    else:
        print("\n任务执行失败")