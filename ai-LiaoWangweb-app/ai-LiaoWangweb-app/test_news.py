#!/usr/bin/env python3
"""
测试百度新闻搜索功能
"""

from app.services.crawler_service import crawler_service

def test_baidu_news():
    """测试百度新闻搜索"""
    print("测试百度新闻搜索功能...")
    
    # 测试搜索
    keyword = "人工智能"
    results = crawler_service.search_baidu_news(keyword)
    
    print(f"搜索关键字: {keyword}")
    print(f"搜索结果数量: {len(results)}")
    
    # 打印前3条结果
    print("\n前3条结果:")
    for i, result in enumerate(results[:3], 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('title', '无标题')}")
        print(f"链接: {result.get('url', '无链接')}")
        print(f"内容: {result.get('content', '无内容')}")
        print(f"来源: {result.get('source', '无来源')}")
        print(f"时间: {result.get('time', '无时间')}")
        print(f"图片: {result.get('image', '无图片')}")

if __name__ == "__main__":
    test_baidu_news()