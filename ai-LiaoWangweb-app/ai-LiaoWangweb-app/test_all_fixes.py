#!/usr/bin/env python3
"""
测试所有爬虫修复是否生效
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.crawler_service import crawler_service

def test_baidu_news_crawler():
    """测试百度新闻爬虫"""
    print("=== 测试百度新闻爬虫 ===")
    
    # 测试1: 关键词"人工智能"
    print("\n1. 测试关键词: 人工智能")
    results = crawler_service.search_baidu_news("人工智能", 1, 3)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title')}")
        print(f"链接: {result.get('url')}")
        print(f"内容: {result.get('content')}")
        print(f"图片: {result.get('image')}")
        print(f"来源: {result.get('source')}")
        print(f"时间: {result.get('time')}")
    
    # 测试2: 关键词"成都理工大学"
    print("\n2. 测试关键词: 成都理工大学")
    results = crawler_service.search_baidu_news("成都理工大学", 1, 3)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title')}")
        print(f"链接: {result.get('url')}")
        print(f"内容: {result.get('content')}")
        print(f"图片: {result.get('image')}")
    
    # 测试3: 关键词"天气"
    print("\n3. 测试关键词: 天气")
    results = crawler_service.search_baidu_news("天气", 1, 3)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title')}")
        print(f"链接: {result.get('url')}")
        print(f"内容: {result.get('content')}")
        print(f"图片: {result.get('image')}")

def test_baidu_search_crawler():
    """测试百度搜索爬虫"""
    print("\n=== 测试百度搜索爬虫 ===")
    
    # 测试关键词"成都理工大学"
    print("\n测试关键词: 成都理工大学")
    results = crawler_service.search_baidu("成都理工大学", 1, 5)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title')}")
        print(f"链接: {result.get('url')}")
        print(f"内容: {result.get('content')}")
        print(f"来源: {result.get('source')}")
        print(f"图片: {result.get('image')}")

def test_crawler_management_integration():
    """测试爬虫管理集成"""
    print("\n=== 测试爬虫管理集成 ===")
    
    # 获取可用爬虫
    available_crawlers = crawler_service.get_available_crawlers()
    print(f"可用爬虫: {available_crawlers}")
    
    # 测试通过run_crawler方法调用
    print("\n测试通过run_crawler调用百度新闻:")
    results = crawler_service.run_crawler("baidunews", keyword="测试", page=1, count=2)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"第{i}条标题: {result.get('title')}")
    
    print("\n测试通过run_crawler调用百度搜索:")
    results = crawler_service.run_crawler("baidusearch", keyword="测试", page=1, count=2)
    print(f"返回结果数量: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"第{i}条标题: {result.get('title')}")

if __name__ == "__main__":
    print("开始测试爬虫修复...\n")
    
    # 测试百度新闻爬虫
    test_baidu_news_crawler()
    
    # 测试百度搜索爬虫
    test_baidu_search_crawler()
    
    # 测试爬虫管理集成
    test_crawler_management_integration()
    
    print("\n=== 测试完成 ===")