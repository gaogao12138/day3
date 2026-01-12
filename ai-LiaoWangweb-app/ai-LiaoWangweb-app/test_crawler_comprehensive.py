#!/usr/bin/env python3
"""
Test script to verify crawler functionality
"""

from app.services.crawler_service import crawler_service

def test_baidu_news():
    """Test Baidu News crawler with different keywords"""
    print("=== Testing Baidu News Crawler ===")
    
    # Test with different keywords
    keywords = ["人工智能", "成都理工大学", "天气"]
    
    for keyword in keywords:
        print(f"\nTesting with keyword: {keyword}")
        results = crawler_service.run_crawler("dist.baidusearch.news_cli", keyword=keyword, page=1, count=3)
        
        print(f"Results found: {len(results)}")
        for i, result in enumerate(results, 1):
            print(f"{i}. Title: {result.get('title', '无标题')}")
            print(f"   Source: {result.get('source', '无来源')}")
            print(f"   Time: {result.get('time', '无时间')}")
            print(f"   Image: {result.get('image', '无图片')}")
            print(f"   URL: {result.get('url', '无链接')}")

def test_baidu_search():
    """Test Baidu Search crawler"""
    print("\n=== Testing Baidu Search Crawler ===")
    
    keyword = "成都理工大学"
    print(f"Testing with keyword: {keyword}")
    results = crawler_service.run_crawler("dist.baidusearch.search_cli", keyword=keyword, page=1, count=5)
    
    print(f"Results found: {len(results)}")
    for i, result in enumerate(results, 1):
        print(f"{i}. Title: {result.get('title', '无标题')}")
        print(f"   Source: {result.get('source', '无来源')}")
        print(f"   Image: {result.get('image', '无图片')}")
        print(f"   URL: {result.get('url', '无链接')}")

if __name__ == "__main__":
    test_baidu_news()
    test_baidu_search()