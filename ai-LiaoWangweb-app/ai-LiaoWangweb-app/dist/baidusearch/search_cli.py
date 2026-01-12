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
        
        # 构建请求头 - 基于真实浏览器请求头
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
            "Accept-Encoding": "identity",
            "Connection": "keep-alive",
            "Referer": "https://cn.bing.com/search?pc=MOZI&form=MOZLBR&q=%E7%99%BE%E5%BA%A6",
            "Cookie": "MUIDB=35559C2B732563C8366988BC72F7621A; SRCHUSR=DOB=20240607&T=1742571285000&DS=1; _RwBf=r=0&ilt=1802&ihpd=0&ispd=11&rc=200&rb=0&gb=&rg=200&pc=200&mtu=0&rbb=0&g=&cid=0&clo=0&v=11&l=2026-01-08T08:00:00.0000000Z&lft=2025-01-14T00:00:00.0000000-08:00&aof=0&ard=0001-01-01T00:00:00.0000000&rwdbt=0&rwflt=0&o=2&p=&c=&t=0&s=0001-01-01T00:00:00.0000000+00:00&ts=2026-01-09T04:18:30.2714602+00:00&rwred=0&wls=&wlb=&wle=&ccp=&cpt=&lka=0&lkt=0&aad=0&TH=&rwaul2=0; USRLOC=HS=1&ELOC=LAT=30.67070770263672|LON=104.14403533935547|N=%E6%88%90%E5%8D%8E%E5%8C%BA%EF%BC%8C%E5%9B%9B%E5%B7%9D%E7%9C%81|ELT=4|; SRCHHPGUSR=SRCHLANG=zh-Hans&BRW=M&BRH=S&CW=1313&CH=263&SCW=1313&SCH=3113&DPR=1.2&UTC=480&DM=0&EXLTT=31&HV=1767932311&WTS=63886723833&PRVCW=1313&PRVCH=1153&IG=7A8404C2D3234738B5843E73BBE067CD&CIBV=1.1814.0&THEME=0&WEBTHEME=0&AV=14&ADV=14&RB=0&MB=0&HVE=CfDJ8HAK7eZCYw5BifHFeUHnkJGhGALIPayYeq_eBwK5GTq1So5-zJTYgVTyMLJG0X1QOLII_56t7ieJsv8MyTjVhUTXmMHCXm7gz2bnTIq0CO6k9axrysVCiYwrzvzKx-OwERra3Wyosc2GMHCGONexu9nDnGmteLHXswH7zzJ1PDVujxbHiRqx6477BZgwlu2z_Q&DMREF=0&PREFCOL=0&B=0&P=CfDJ8BJecyNyfxpMtsfDoM3OqQvg7YaVuUBwmc5B281PdoezY38suHEaCOShIQRBP7o2GvP4Hbu8qSlh6lJpc9Fr0DUobbjxLh_gD4iFk0CAM7UJ5YvgrrMSHUr3-bBPpEV1Eg6n1AwT5KLAooLVQK0DT7Y10QxKyTe5lJcZfvkP0sP9XSh34uHr_kF2jRNBjjozOg0; _tarLang=default=zh-Hans; _TTSS_IN=hist=WyJ6aC1IYW5zIiwiZW4iLCJhdXRvLWRldGVjdCJd&isADRU=0; _TTSS_OUT=hist=WyJlbiIsInpoLUhhbnMiXQ==; imgv=lodlg=2&gts=20250622; _EDGE_CD=m=zh-cn; _HPVN=CS=eyJQbiI6eyJDbiI6MSwiU3QiOjAsIlFzIjowLCJQcm9kIjoiUCJ9LCJTYyI6eyJDbiI6MSwiU3QiOjAsIlFzIjowLCJQcm9kIjoiSCJ9LCJReiI6eyJDbiI6MSwiU3QiOjAsIlFzIjowLCJQcm9kIjoiVCJ9LCJBcCI6dHJ1ZSwiTXV0ZSI6dHJ1ZSwiTGFkIjoiMjAyNS0wNi0xNlQwMDowMDowMFoiLCJJb3RkIjowLCJHd2IiOjAsIlRucyI6MCwiRGZ0IjpudWxsLCJNdnMiOjAsIkZsdCI6MCwiSW1wIjoxLCJUb2JuIjowfQ==; SRCHD=AF=MOZLBR; SRCHUID=V=2&GUID=7888C6E7E76E4576A253277E04A9F442&dmnchg=1; MUID=35559C2B732563C8366988BC72F7621A; SNRHOP=I=&TS=; _EDGE_S=SID=3BCEB3714A6F60990D36A5AD4B2561D2; _SS=PC=MOZI&SID=3BCEB3714A6F60990D36A5AD4B2561D2&R=200&RB=0&GB=0&RG=200&RP=200; _Rwho=u=d&ts=2026-01-09",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1",
            "Priority": "u=0, i",
            "TE": "trailers"
        }
        
        # 发送请求，自动处理gzip压缩
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        
        # 确保正确解码 - 强制使用UTF-8编码
        response.encoding = 'utf-8'
        
        # 强制解码，处理可能的编码问题
        try:
            html_content = response.text
        except UnicodeDecodeError:
            # 尝试其他编码
            html_content = response.content.decode('utf-8', errors='ignore')
        
        # 调试：打印HTML前1000个字符，查看百度返回的页面
        print("获取到HTML内容，前1000字符:")
        print(html_content[:1000])
        print("..." if len(html_content) > 1000 else "")
        return html_content
    except Exception as e:
        print(f"搜索失败: {e}")
        import traceback
        traceback.print_exc()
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