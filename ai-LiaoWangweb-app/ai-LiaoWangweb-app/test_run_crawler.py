#!/usr/bin/env python3
"""
测试run_crawler方法的图片字段处理
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath('.'))

from app.services import crawler_service

def test_run_crawler_image():
    """测试run_crawler方法的图片字段处理"""
    print("=== 测试run_crawler方法的图片字段处理 ===")
    
    # 测试关键词
    keyword = "人工智能"
    
    # 测试不同的爬虫名称格式
    test_crawler_names = [
        "baidunews",
        "news_cli",
        "dist.baidusearch.news_cli"
    ]
    
    for crawler_name in test_crawler_names:
        print(f"\n测试爬虫名称: {crawler_name}")
        try:
            results = crawler_service.run_crawler(crawler_name, keyword=keyword, page=1)
            
            if results:
                print(f"返回结果数量: {len(results)}")
                for i, result in enumerate(results, 1):
                    print(f"\n第{i}条结果:")
                    print(f"标题: {result.get('title')}")
                    print(f"图片: {result.get('image')}")
                    print(f"图片值长度: {len(result.get('image', '')) if result.get('image') else 0}")
                    print(f"图片是否为空: {result.get('image') is None or result.get('image') == ''}")
            else:
                print("没有返回结果")
        except Exception as e:
            print(f"测试失败: {e}")
    
    # 测试run_crawler方法的返回值结构
    print("\n=== 测试run_crawler返回值结构 ===")
    results = crawler_service.run_crawler("baidunews", keyword=keyword, page=1)
    
    if results:
        print(f"返回结果数量: {len(results)}")
        print("第一条结果的完整结构:")
        import json
        print(json.dumps(results[0], ensure_ascii=False, indent=2))
    else:
        print("没有返回结果")

if __name__ == "__main__":
    test_run_crawler_image()