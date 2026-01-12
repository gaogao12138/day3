#!/usr/bin/env python3
"""
百度搜索引擎命令行版
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import time
import random
import json
import argparse

def load_config():
    """
    加载配置文件
    
    Returns:
        配置字典
    """
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("配置文件 config.json 未找到，使用默认配置")
        return {
            "search": {
                "base_url": "https://www.baidu.com/s",
                "timeout": 15,
                "max_retries": 3
            },
            "headers": {
                "Host": "www.baidu.com",
                "Cache-Control": "max-age=0",
                "Sec-Ch-Ua": "\"Not:A-Brand\";v=\"99\", \"Chromium\";v=\"112\"",
                "Sec-Ch-Ua-Mobile": "?0",
                "Sec-Ch-Ua-Platform": "\"Windows\"",
                "Upgrade-Insecure-Requests": "1",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.5615.121 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-User": "?1",
                "Sec-Fetch-Dest": "document",
                "Accept-Encoding": "gzip, deflate",
                "Accept-Language": "zh-CN,zh;q=0.9",
                "Connection": "close",
                "Referer": "https://www.baidu.com/"
            },
            "delay": {
                "before_request": [0.5, 1.5],
                "before_retry": [1, 2]
            },
            "default_source": "www.baidu.com"
        }

# 加载配置
config = load_config()

def search_baidu(keyword, page=1):
    """
    搜索百度
    
    Args:
        keyword: 搜索关键字
        page: 页码，默认为1
        
    Returns:
        搜索结果的HTML内容
    """
    pn = (page - 1) * 10
    base_url = config.get("search", {}).get("base_url", "https://www.baidu.com/s")
    url = f"{base_url}?wd={urllib.parse.quote(keyword)}&pn={pn}"
    
    # 从配置中获取请求头
    headers = config.get("headers", {})
    
    # 从配置中获取超时和重试次数
    timeout = config.get("search", {}).get("timeout", 15)
    max_retries = config.get("search", {}).get("max_retries", 3)
    
    # 从配置中获取延迟设置
    before_request_delay = config.get("delay", {}).get("before_request", [0.5, 1.5])
    before_retry_delay = config.get("delay", {}).get("before_retry", [1, 2])
    
    # 添加请求重试机制
    for retry in range(max_retries):
        try:
            # 随机延迟，避免请求过于频繁
            time.sleep(random.uniform(*before_request_delay))
            
            response = requests.get(url, headers=headers, timeout=timeout)
            response.encoding = 'utf-8'
            return response.text
        except Exception as e:
            print(f"请求失败 (尝试 {retry+1}/{max_retries}): {e}")
            if retry < max_retries - 1:
                print("正在重试...")
                time.sleep(random.uniform(*before_retry_delay))
            else:
                print("达到最大重试次数，请求失败!")
                return None

def parse_result(html):
    """
    解析搜索结果
    
    Args:
        html: 搜索结果的HTML内容
        
    Returns:
        解析后的结果列表
    """
    if not html:
        return []
    
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    
    # 查找搜索结果
    for item in soup.select('.result'):
        # 标题和链接
        title_elem = item.select_one('h3.t')
        title = title_elem.text.strip() if title_elem else '无标题'
        link = ''
        if title_elem and title_elem.select_one('a'):
            link = title_elem.select_one('a')['href']
        
        # 摘要
        abstract = '无摘要'
        # 尝试从不同位置提取摘要
        abstract_elem = item.select_one('.c-abstract')
        if abstract_elem:
            abstract = abstract_elem.text.strip()
        else:
            # 尝试从其他位置提取摘要
            abstract_elem = item.select_one('.c-span-last')
            if abstract_elem:
                abstract = abstract_elem.text.strip()
            else:
                # 尝试从其他可能的位置提取摘要
                abstract_elem = item.select_one('.c-abstract-en')
                if abstract_elem:
                    abstract = abstract_elem.text.strip()
                else:
                    # 尝试从div标签中提取摘要
                    abstract_elem = item.select_one('div')
                    if abstract_elem:
                        text = abstract_elem.text.strip()
                        if text and len(text) > 20:
                            abstract = text[:150] + '...'
        
        # 清理摘要：去除空行，避免重复标题
        if abstract != '无摘要':
            # 去除空行
            abstract_lines = [line.strip() for line in abstract.split('\n') if line.strip()]
            abstract = ' '.join(abstract_lines)
            
            # 避免摘要重复标题
            if title and abstract.startswith(title):
                abstract = abstract[len(title):].strip()
        
        # 来源
        source = '无来源'
        # 尝试从不同位置提取来源
        source_elem = item.select_one('.c-gray')
        if source_elem:
            source = source_elem.text.strip()
        else:
            # 尝试从链接中提取来源
            link_elem = item.select_one('a')
            if link_elem and 'href' in link_elem.attrs:
                href = link_elem['href']
                # 尝试从链接中提取域名
                if 'http' in href:
                    parsed = urllib.parse.urlparse(href)
                    if parsed.netloc:
                        source = parsed.netloc
        
        # 确保来源有内容
        if source == '无来源':
            source = config.get("default_source", "www.baidu.com")
        
        # 封面
        cover = '无封面'
        img_elem = item.select_one('img')
        if img_elem and 'src' in img_elem.attrs:
            cover = img_elem['src']
        
        # AI总结摘要
        if abstract != '无摘要':
            abstract = ai_summarize(abstract)
            
            # 清理AI摘要结果：去除空行，避免重复标题
            # 去除空行
            abstract_lines = [line.strip() for line in abstract.split('\n') if line.strip()]
            abstract = ' '.join(abstract_lines)
            
            # 避免摘要重复标题
            if title and abstract.startswith(title):
                abstract = abstract[len(title):].strip()
        
        results.append({
            '标题': title,
            '链接': link,
            '摘要': abstract,
            '来源': source,
            '封面': cover
        })
    
    return results

def display_results(results):
    """
    显示搜索结果
    
    Args:
        results: 搜索结果列表
    """
    if not results:
        print("未找到相关结果!")
        return
    
    for i, result in enumerate(results, 1):
        print(f"结果 {i}:")
        print(f"标题：{result['标题']}")
        print(f"摘要：{result['摘要']}")
        print(f"来源：{result['来源']}")
        print(f"封面：{result['封面']}")
        print("-" * 60)

def ai_summarize(text):
    """
    AI摘要功能
    
    Args:
        text: 要摘要的文本
        
    Returns:
        摘要后的文本
    """
    # 这里使用简单的摘要算法作为示例
    # 实际项目中可以集成OpenAI API或其他AI服务
    sentences = text.split('。')
    if len(sentences) > 3:
        summary = '。'.join(sentences[:3]) + '。'
        return f"[AI摘要] {summary}"
    return text

def main():
    """
    主函数
    """
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='百度搜索引擎命令行版')
    parser.add_argument('-wd', '--keyword', type=str, help='搜索关键字')
    parser.add_argument('-page', '--page', type=int, default=1, help='页码，默认为1')
    parser.add_argument('-count', '--count', type=int, default=None, help='要显示的结果数量，默认为全部')
    
    args = parser.parse_args()
    
    # 如果通过命令行参数指定了关键字，直接执行搜索
    if args.keyword:
        print(f"正在搜索: {args.keyword} (第{args.page}页)...")
        print("=" * 60)
        
        html = search_baidu(args.keyword, args.page)
        if not html:
            print("搜索失败，请重试!")
            print("=" * 60)
            return
        
        results = parse_result(html)
        
        # 如果指定了结果数量，只显示指定数量的结果
        if args.count and args.count > 0:
            results = results[:args.count]
        
        display_results(results)
        
        print("=" * 60)
        return
    
    # 否则进入交互式模式
    print("=== 搜搜App ===")
    print("百度搜索引擎命令行版")
    print()
    
    while True:
        keyword = input("请输入搜索关键字 (输入 'exit' 退出): ")
        if keyword.lower() == 'exit':
            print("程序已退出!")
            break
        
        page = input("请输入页码 (默认第1页): ")
        page = int(page) if page.isdigit() else 1
        
        count = input("请输入要显示的结果数量 (默认全部): ")
        count = int(count) if count.isdigit() else None
        
        print(f"\n正在搜索: {keyword} (第{page}页)...")
        print("=" * 60)
        
        html = search_baidu(keyword, page)
        if not html:
            print("搜索失败，请重试!")
            print("=" * 60)
            print()
            continue
        
        results = parse_result(html)
        
        # 如果用户指定了结果数量，只显示指定数量的结果
        if count and count > 0:
            results = results[:count]
        
        display_results(results)
        
        print("=" * 60)
        print()

if __name__ == "__main__":
    main()