#!/usr/bin/env python3
"""
测试百度新闻爬虫图片生成和传播
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'app')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.services.crawler_service import crawler_service

def test_baidu_news_images():
    """测试百度新闻爬虫图片生成"""
    print("=== 测试百度新闻爬虫图片生成 ===")
    
    # 测试关键字
    keyword = "人工智能"
    
    # 1. 直接调用百度新闻爬虫
    print("\n1. 直接调用百度新闻爬虫:")
    from dist.baidusearch import news_cli
    raw_results = news_cli.search_baidu_news(keyword, 1)
    if raw_results:
        print(f"返回 {len(raw_results)} 条结果")
        for i, result in enumerate(raw_results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('标题')}")
            print(f"封面: {result.get('封面')}")
            print(f"封面值长度: {len(result.get('封面', '')) if result.get('封面') else 0}")
            print(f"封面是否为空: {result.get('封面') is None or result.get('封面') == ''}")
    
    # 2. 通过爬虫服务调用
    print("\n2. 通过爬虫服务调用:")
    service_results = crawler_service.search_baidu_news(keyword, 1)
    if service_results:
        print(f"返回 {len(service_results)} 条结果")
        for i, result in enumerate(service_results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('title')}")
            print(f"图片: {result.get('image')}")
            print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
            print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")
    
    # 3. 测试run_crawler方法
    print("\n3. 测试run_crawler方法:")
    run_results = crawler_service.run_crawler("baidunews", keyword=keyword, page=1)
    if run_results:
        print(f"返回 {len(run_results)} 条结果")
        for i, result in enumerate(run_results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('title')}")
            print(f"图片: {result.get('image')}")
            print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
            print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")
    
    # 4. 测试模块路径调用
    print("\n4. 测试模块路径调用:")
    module_results = crawler_service.run_crawler("news_cli", keyword=keyword, page=1)
    if module_results:
        print(f"返回 {len(module_results)} 条结果")
        for i, result in enumerate(module_results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('title')}")
            print(f"图片: {result.get('image')}")
            print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
            print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")

if __name__ == "__main__":
    test_baidu_news_images()