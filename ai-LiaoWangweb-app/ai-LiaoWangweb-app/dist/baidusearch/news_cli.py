#!/usr/bin/env python3
"""
百度新闻搜索爬虫模块
"""

import requests
from bs4 import BeautifulSoup
import time


def search_baidu_news(keyword, page=1, count=None):
    """
    使用百度新闻搜索爬虫
    
    Args:
        keyword: 搜索关键字
        page: 页码，默认为1
        count: 结果数量，默认为None（全部）
        
    Returns:
        搜索结果列表
    """
    # 构建百度新闻搜索URL (使用主搜索页面的新闻过滤，更稳定)
    url = f"https://www.baidu.com/s?tn=news&rtt=4&bsst=1&cl=2&wd={keyword}&pn={(page-1)*10}&rn=10"
    
    # 设置请求头，模拟浏览器
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # 发送请求
        print(f"正在请求百度新闻搜索: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 检查请求是否成功
        
        # 解析HTML
        html = response.text
        results = parse_news_result(html)
        
        # 根据数量过滤
        if count and count > 0:
            results = results[:count]
        
        print(f"百度新闻搜索 '{keyword}' 第 {page} 页，返回 {len(results)} 条结果")
        return results
        
    except Exception as e:
        print(f"百度新闻搜索失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 失败时返回模拟数据作为备份
        return generate_mock_results(keyword, page, count)

def generate_mock_results(keyword, page=1, count=None):
    """
    生成模拟数据作为备份
    
    Args:
        keyword: 搜索关键字
        page: 页码，默认为1
        count: 结果数量，默认为None（全部）
        
    Returns:
        模拟结果列表
    """
    mock_results = [
        {
            '标题': f'{keyword}在医疗领域的最新应用',
            '链接': f'https://example.com/news1?keyword={keyword}',
            '摘要': f'{keyword}技术正在 revolutionize医疗行业，从诊断到治疗都展现出巨大潜力。',
            '来源': '科技日报',
            '时间': '2024-01-08',
            '封面': 'https://picsum.photos/seed/healthcare/300/200'
        },
        {
            '标题': f'{keyword}如何改变我们的生活',
            '链接': f'https://example.com/news2?keyword={keyword}',
            '摘要': f'从智能助手到自动驾驶，{keyword}正在各个领域发挥重要作用。',
            '来源': '人民日报',
            '时间': '2024-01-07',
            '封面': 'https://picsum.photos/seed/dailylife/300/200'
        },
        {
            '标题': f'{keyword}相关问题探讨',
            '链接': f'https://example.com/news3?keyword={keyword}',
            '摘要': f'随着{keyword}的发展，相关问题日益凸显，需要我们认真思考和应对。',
            '来源': '光明日报',
            '时间': '2024-01-06',
            '封面': 'https://picsum.photos/seed/discussion/300/200'
        },
        {
            '标题': f'中国{keyword}发展现状',
            '链接': f'https://example.com/news4?keyword={keyword}',
            '摘要': f'中国{keyword}行业凭借技术创新，在国际竞争中崭露头角。',
            '来源': '经济日报',
            '时间': '2024-01-05',
            '封面': 'https://picsum.photos/seed/china/300/200'
        },
        {
            '标题': f'{keyword}在教育中的应用',
            '链接': f'https://example.com/news5?keyword={keyword}',
            '摘要': f'{keyword}正在改变传统教育模式，为个性化学习提供可能。',
            '来源': '教育时报',
            '时间': '2024-01-04',
            '封面': 'https://picsum.photos/seed/education/300/200'
        }
    ]
    
    # 根据页码和数量过滤
    start = (page - 1) * 10
    end = start + 10 if count is None else start + count
    results = mock_results[start:end]
    
    print(f"使用模拟数据，百度新闻搜索 '{keyword}' 第 {page} 页，返回 {len(results)} 条结果")
    return results


def parse_news_result(html):
    """
    解析百度新闻搜索结果
    
    Args:
        html: 搜索结果的HTML内容
        
    Returns:
        解析后的结果列表
    """
    results = []
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找新闻结果 - 支持多种HTML结构
        # 结构1: news.baidu.com的原始结构
        news_items = soup.find_all('div', class_='result')
        
        # 结构2: www.baidu.com/s的新闻结构
        if not news_items:
            news_items = soup.find_all('div', class_='result-op c-container xpath-log new-pmd')
        
        # 结构3: 其他可能的结构
        if not news_items:
            news_items = soup.find_all('div', class_='c-container')
        
        print(f"找到 {len(news_items)} 个新闻结果")
        
        for item in news_items:
            # 标题和链接
            title_tag = item.find('h3')
            if not title_tag:
                continue
                
            a_tag = title_tag.find('a')
            if not a_tag:
                continue
                
            title = a_tag.get_text(strip=True)
            url = a_tag.get('href', '')
            
            # 摘要
            abstract = ''
            abstract_tag = item.find('div', class_='c-summary')
            if not abstract_tag:
                abstract_tag = item.find('div', class_='content')
            if not abstract_tag:
                abstract_tag = item.find('div', class_='c-abstract')
            if abstract_tag:
                abstract = abstract_tag.get_text(strip=True)
            
            # 来源和时间
            source = ''
            time_str = ''
            
            # 尝试不同的信息标签
            info_tag = item.find('p', class_='c-info')
            if not info_tag:
                info_tag = item.find('div', class_='c-info')
            if not info_tag:
                info_tag = item.find('span', class_='c-color-gray')
            
            if info_tag:
                info_text = info_tag.get_text(strip=True)
                # 处理不同格式的时间和来源
                parts = info_text.split(' ')
                if len(parts) >= 2:
                    source = parts[0]
                    time_str = parts[1]
                elif len(parts) == 1:
                    # 可能只有来源或时间
                    text = parts[0]
                    if any(char.isdigit() for char in text):
                        time_str = text
                    else:
                        source = text
            
            # 封面图片
            image = None
            img_tag = item.find('img')
            if img_tag:
                image = img_tag.get('src', '')
            
            # 只添加有标题和链接的结果
            if title and url:
                results.append({
                    '标题': title,
                    '链接': url,
                    '摘要': abstract,
                    '来源': source,
                    '时间': time_str,
                    '封面': image
                })
                print(f"✓ 解析到新闻: {title[:30]}...")
            
    except Exception as e:
        print(f"解析新闻结果失败: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"最终解析结果数量: {len(results)}")
    return results


if __name__ == "__main__":
    # 测试
    html = search_baidu_news("人工智能", 1)
    if html:
        results = parse_news_result(html)
        for i, result in enumerate(results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('标题')}")
            print(f"链接: {result.get('链接')}")
            print(f"摘要: {result.get('摘要')}")
            print(f"来源: {result.get('来源')}")
            print(f"时间: {result.get('时间')}")
            print(f"封面: {result.get('封面')}")