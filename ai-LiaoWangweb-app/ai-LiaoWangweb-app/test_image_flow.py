#!/usr/bin/env python3
"""
测试图片字段完整流程
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath('.'))

from app.services import crawler_service

def test_image_flow():
    """测试图片字段完整流程"""
    print("=== 测试图片字段完整流程 ===")
    
    # 测试关键词
    keyword = "人工智能"
    
    # 1. 测试直接调用百度新闻爬虫
    print("\n1. 直接调用百度新闻爬虫:")
    from dist.baidusearch import news_cli
    raw_results = news_cli.search_baidu_news(keyword, 1)
    
    if raw_results:
        print(f"返回结果数量: {len(raw_results)}")
        for i, result in enumerate(raw_results, 1):
            print(f"\n第{i}条结果:")
            print(f"标题: {result.get('标题')}")
            print(f"封面: {result.get('封面')}")
            print(f"封面值长度: {len(result.get('封面', '')) if result.get('封面') else 0}")
            print(f"封面是否为空: {result.get('封面') is None or result.get('封面') == ''}")
    else:
        print("没有返回结果")
    
    # 2. 测试通过爬虫服务调用
    print("\n2. 通过爬虫服务调用:")
    service_results = crawler_service.search_baidu_news(keyword, 1)
    
    if service_results:
        print(f"返回结果数量: {len(service_results)}")
        for i, result in enumerate(service_results, 1):
            print(f"\n第{i}条结果:")
            print(f"标题: {result.get('title')}")
            print(f"图片: {result.get('image')}")
            print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
            print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")
    else:
        print("没有返回结果")
    
    # 3. 测试通过run_crawler方法调用
    print("\n3. 通过run_crawler方法调用:")
    run_results = crawler_service.run_crawler("baidunews", keyword=keyword, page=1)
    
    if run_results:
        print(f"返回结果数量: {len(run_results)}")
        for i, result in enumerate(run_results, 1):
            print(f"\n第{i}条结果:")
            print(f"标题: {result.get('title')}")
            print(f"图片: {result.get('image')}")
            print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
            print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")
    else:
        print("没有返回结果")

if __name__ == "__main__":
    test_image_flow()