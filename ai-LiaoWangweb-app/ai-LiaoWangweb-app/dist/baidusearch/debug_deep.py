#!/usr/bin/env python3
"""
百度新闻爬虫深度调试脚本
"""

import requests
from bs4 import BeautifulSoup
import time

def deep_debug():
    """深度调试百度新闻爬虫"""
    try:
        # 构建更完整的请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0'
        }
        
        # 使用会话保持
        session = requests.Session()
        
        # 1. 先访问百度首页
        print("1. 访问百度首页...")
        response1 = session.get("https://www.baidu.com", headers=headers, timeout=10)
        print(f"   状态码: {response1.status_code}")
        print(f"   Cookie: {session.cookies.get_dict()}")
        
        time.sleep(2)
        
        # 2. 访问百度新闻首页
        print("\n2. 访问百度新闻首页...")
        response2 = session.get("https://news.baidu.com", headers=headers, timeout=10)
        print(f"   状态码: {response2.status_code}")
        
        time.sleep(2)
        
        # 3. 直接使用百度搜索新闻
        print("\n3. 使用百度搜索新闻...")
        keyword = "人工智能"
        search_url = f"https://www.baidu.com/s?wd={keyword}&tn=news"
        response3 = session.get(search_url, headers=headers, timeout=15)
        response3.encoding = 'utf-8'
        
        print(f"   状态码: {response3.status_code}")
        print(f"   响应长度: {len(response3.text)}")
        print(f"   标题: {BeautifulSoup(response3.text, 'html.parser').title.string if BeautifulSoup(response3.text, 'html.parser').title else '无标题'}")
        
        # 保存HTML
        with open('debug_baidu_news.html', 'w', encoding='utf-8') as f:
            f.write(response3.text)
        print("   HTML已保存到 debug_baidu_news.html")
        
        # 检查是否有反爬虫提示
        if "百度安全验证" in response3.text:
            print("   ⚠️  检测到百度安全验证!")
        elif "验证码" in response3.text:
            print("   ⚠️  检测到验证码!")
        elif "您的请求过于频繁" in response3.text:
            print("   ⚠️  检测到请求过于频繁!")
        else:
            print("   ✅  未检测到反爬虫提示")
        
        # 尝试解析
        print("\n4. 尝试解析结果...")
        soup = BeautifulSoup(response3.text, 'html.parser')
        
        # 查找所有可能的结果容器
        containers = [
            ('div.result', 'result'),
            ('div.result-op', 'result-op'),
            ('div.c-container', 'c-container'),
            ('div.new-pmd', 'new-pmd'),
            ('h3', 'h3'),
            ('a', 'a')
        ]
        
        for selector, name in containers:
            items = soup.select(selector)
            print(f"   {name}: {len(items)} 个")
            if items and len(items) < 10:
                for i, item in enumerate(items[:3]):
                    print(f"     第{i+1}个: {item.text[:50]}...")
        
    except Exception as e:
        print(f"\n调试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    deep_debug()