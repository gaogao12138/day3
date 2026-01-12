#!/usr/bin/env python3
"""
百度搜索爬虫命令行工具
"""

import requests
import re
from bs4 import BeautifulSoup

def search_baidu(keyword, page=1):
    """
    执行百度搜索
    
    Args:
        keyword: 搜索关键字
        page: 页码
        
    Returns:
        搜索结果的HTML内容
    """
    try:
        # 百度搜索URL
        url = "https://www.baidu.com/s"
        
        # 构建参数
        params = {
            "wd": keyword,
            "pn": (page - 1) * 10,
            "ie": "utf-8"
        }
        
        # 构建请求头
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
            "Connection": "keep-alive"
        }
        
        # 发送请求
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        
        return response.text
    except Exception as e:
        print(f"搜索失败: {e}")
        return None

def parse_result(html):
    """
    解析百度搜索结果
    
    Args:
        html: 搜索结果的HTML内容
        
    Returns:
        解析后的结果列表
    """
    results = []
    
    try:
        # 创建BeautifulSoup对象
        soup = BeautifulSoup(html, "html.parser")
        
        # 查找搜索结果 - 尝试多种可能的类名
        result_items = soup.find_all("div", class_=re.compile(r"result|c-container"))
        
        # 如果没有找到，尝试其他常见的结果容器
        if not result_items:
            result_items = soup.find_all("div", class_=re.compile(r"tpl-.*-result"))
        
        print(f"找到 {len(result_items)} 个搜索结果")
        
        for item in result_items:
            # 跳过导航和帮助等非内容结果
            item_text = item.get_text(strip=True)
            if any(skip in item_text for skip in ["上一页", "下一页", "帮助", "设置", "反馈"]):
                continue
            
            # 标题和链接 - 尝试多种可能的选择器
            title = "无标题"
            link = ""
            
            # 尝试1: 标准百度搜索结果标题
            title_elem = item.select_one("h3.c-title")
            if title_elem:
                title = title_elem.text.strip() if title_elem else "无标题"
                if title_elem.select_one("a"):
                    link = title_elem.select_one("a")["href"]
            else:
                # 尝试2: 其他可能的标题位置
                title_elem = item.select_one("h3")
                if title_elem:
                    title = title_elem.text.strip() if title_elem else "无标题"
                    if title_elem.select_one("a"):
                        link = title_elem.select_one("a")["href"]
                else:
                    # 尝试3: 直接查找a标签
                    a_elem = item.select_one("a")
                    if a_elem:
                        title = a_elem.text.strip() if a_elem else "无标题"
                        link = a_elem["href"] if "href" in a_elem.attrs else ""
            
            # 过滤掉空标题或只有特殊字符的标题
            if not title or title.strip() in ["", "...", ""]:
                continue
            
            # 摘要 - 尝试多种可能的选择器
            abstract = "无摘要"
            abstract_elem = item.select_one("div.c-abstract")
            if abstract_elem:
                abstract = abstract_elem.text.strip()
            else:
                # 尝试其他可能的摘要位置
                abstract_elem = item.select_one("div[class*='abstract']")
                if abstract_elem:
                    abstract = abstract_elem.text.strip()
                else:
                    abstract_elem = item.select_one("p")
                    if abstract_elem:
                        abstract = abstract_elem.text.strip()
            
            # 来源 - 尝试多种可能的选择器
            source = "未知来源"
            source_elem = item.select_one("div.c-span-last")
            if source_elem:
                source = source_elem.text.strip()
            else:
                # 尝试其他可能的来源位置
                source_elem = item.select_one("span.m")
                if source_elem:
                    source = source_elem.text.strip()
                else:
                    source_elem = item.select_one("span[class*='source']")
                    if source_elem:
                        source = source_elem.text.strip()
            
            # 封面图片
            cover = None
            # 尝试从结果中提取图片
            img_elem = item.select_one("img")
            if img_elem:
                if img_elem.get("src"):
                    cover = img_elem.get("src")
                elif img_elem.get("data-src"):
                    cover = img_elem.get("data-src")
            
            # 只添加有意义的结果
            if title != "无标题" and len(title) > 2:
                results.append({
                    "标题": title,
                    "链接": link,
                    "摘要": abstract,
                    "来源": source,
                    "封面": cover
                })
                print(f"✓ 解析到结果: {title[:30]}...")
        
        print(f"最终解析结果数量: {len(results)}")
        return results
    except Exception as e:
        print(f"解析失败: {e}")
        import traceback
        traceback.print_exc()
        return []

if __name__ == "__main__":
    # 测试搜索功能
    keyword = "成都理工大学"
    print(f"搜索: {keyword}")
    
    html = search_baidu(keyword)
    if html:
        results = parse_result(html)
        print(f"找到 {len(results)} 条结果")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['标题']}")
            print(f"   链接: {result['链接']}")
            print(f"   摘要: {result['摘要']}")
            print(f"   来源: {result['来源']}")
            print(f"   封面: {result['封面']}")