#!/usr/bin/env python3
"""
测试百度搜索HTML结构
"""

import requests

def test_baidu_html_structure():
    keyword = "成都理工大学"
    url = "https://www.baidu.com/s"
    params = {
        "wd": keyword,
        "pn": 0,
        "ie": "utf-8"
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
        "Connection": "keep-alive"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        
        html_content = response.text
        print(f"获取到HTML内容，长度: {len(html_content)} 字符")
        
        # 保存HTML到文件以便分析
        with open("baidu_search_test.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print("HTML内容已保存到 baidu_search_test.html")
        
    except Exception as e:
        print(f"获取HTML失败: {e}")

if __name__ == "__main__":
    test_baidu_html_structure()