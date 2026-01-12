#!/usr/bin/env python3
"""
百度新闻爬虫详细测试脚本
"""

import requests
from bs4 import BeautifulSoup

def test_baidu_news():
    """测试百度新闻爬虫"""
    try:
        # 百度新闻搜索URL
        url = "https://news.baidu.com/ns"
        
        # 构建请求参数
        params = {
            'word': '人工智能',
            'pn': 0,  # 第一页
            'tn': 'news',
            'from': 'news',
            'cl': 2,
            'ct': 1,
            'fr': 'browse'
        }
        
        # 构建请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # 发送请求
        print("发送请求...")
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        
        print(f"状态码: {response.status_code}")
        print(f"响应长度: {len(response.text)}")
        
        if response.status_code == 200:
            # 保存HTML到文件
            with open('test_baidu_news.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("HTML已保存到 test_baidu_news.html")
            
            # 解析HTML
            print("开始解析...")
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 检查HTML结构
            print("检查HTML结构...")
            print(f"标题: {soup.title.string if soup.title else '无标题'}")
            
            # 查找不同可能的新闻结果容器
            print("\n查找新闻结果:")
            
            # 尝试不同的选择器
            selectors = [
                ('div.result', 'class="result"的div'),
                ('div.c-container', 'class="c-container"的div'),
                ('div.news-item', 'class="news-item"的div'),
                ('h3', '所有h3标签')
            ]
            
            for selector, desc in selectors:
                items = soup.select(selector)
                print(f"{desc}: {len(items)} 个")
                if items:
                    print(f"第一个项目: {items[0].prettify()[:500]}...")
            
            # 检查是否有反爬虫提示
            if "您的请求过于频繁" in response.text or "请输入验证码" in response.text:
                print("⚠️  检测到反爬虫提示!")
            
        else:
            print(f"请求失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_baidu_news()