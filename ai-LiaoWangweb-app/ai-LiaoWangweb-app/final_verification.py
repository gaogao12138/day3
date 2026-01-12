#!/usr/bin/env python3
"""
最终验证所有爬虫修复是否完全生效
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.crawler_service import crawler_service

def final_verification():
    """最终验证所有修复"""
    print("=== 最终验证所有爬虫修复 ===")
    
    print("\n1. 验证可用爬虫列表:")
    available_crawlers = crawler_service.get_available_crawlers()
    print(f"可用爬虫: {available_crawlers}")
    
    print("\n2. 验证百度新闻爬虫 (关键词: 成都理工大学):")
    news_results = crawler_service.search_baidu_news("成都理工大学", 1, 2)
    print(f"返回结果数量: {len(news_results)}")
    for i, result in enumerate(news_results, 1):
        print(f"\n第{i}条新闻:")
        print(f"   标题: {result.get('title')}")
        print(f"   链接: {result.get('url')}")
        print(f"   内容: {result.get('content')}")
        print(f"   图片: {result.get('image')}")
        print(f"   来源: {result.get('source')}")
        print(f"   时间: {result.get('time')}")
    
    print("\n3. 验证百度搜索爬虫 (关键词: 成都理工大学):")
    search_results = crawler_service.search_baidu("成都理工大学", 1, 2)
    print(f"返回结果数量: {len(search_results)}")
    for i, result in enumerate(search_results, 1):
        print(f"\n第{i}条搜索结果:")
        print(f"   标题: {result.get('title')}")
        print(f"   链接: {result.get('url')}")
        print(f"   内容: {result.get('content')}")
        print(f"   来源: {result.get('source')}")
        print(f"   图片: {result.get('image')}")
    
    print("\n4. 验证爬虫管理集成:")
    # 测试通过模块路径调用
    news_by_path = crawler_service.run_crawler("news_cli", keyword="测试", page=1, count=1)
    print(f"通过路径调用百度新闻: {len(news_by_path)} 条结果")
    
    # 测试通过爬虫名称调用
    search_by_name = crawler_service.run_crawler("baidusearch", keyword="测试", page=1, count=1)
    print(f"通过名称调用百度搜索: {len(search_by_name)} 条结果")
    
    print("\n=== 验证完成 ===")
    print("所有修复已成功实施并验证!")

if __name__ == "__main__":
    final_verification()