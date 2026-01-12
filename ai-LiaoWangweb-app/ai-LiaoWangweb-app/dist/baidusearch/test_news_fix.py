#!/usr/bin/env python3
"""
测试百度新闻爬虫功能
"""

import sys
import os

# 添加项目根目录到sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.services.crawler_service import crawler_service

def test_baidu_news_crawler():
    """测试百度新闻爬虫"""
    print("测试百度新闻爬虫...")
    
    # 测试搜索
    keyword = "人工智能"
    results = crawler_service.search_baidu_news(keyword, page=1)
    
    print(f"搜索 '{keyword}' 结果数量: {len(results)}")
    
    # 打印结果
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title')}")
        print(f"链接: {result.get('url')}")
        print(f"内容: {result.get('content')}")
        print(f"来源: {result.get('source')}")
        print(f"时间: {result.get('time')}")
        print(f"图片: {result.get('image')}")

def test_crawler_service():
    """测试爬虫服务"""
    print("测试爬虫服务...")
    
    # 获取可用爬虫
    available_crawlers = crawler_service.get_available_crawlers()
    print(f"可用爬虫: {available_crawlers}")
    
    # 测试run_crawler方法
    print("\n测试run_crawler方法...")
    
    # 测试百度新闻爬虫
    news_results = crawler_service.run_crawler("baidunews", keyword="人工智能", page=1)
    print(f"百度新闻爬虫结果数量: {len(news_results)}")
    
    # 测试百度搜索爬虫
    search_results = crawler_service.run_crawler("baidusearch", keyword="人工智能", page=1)
    print(f"百度搜索爬虫结果数量: {len(search_results)}")

if __name__ == "__main__":
    test_baidu_news_crawler()
    print("\n" + "="*50 + "\n")
    test_crawler_service()