import requests
from bs4 import BeautifulSoup
from typing import List, Tuple
import re

class ZCoolScraperNode:
    """
    站酷用户主页作品链接抓取节点
    根据用户输入的站酷主页链接，抓取所有作品链接
    """
    
    def __init__(self):
        pass
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "zcool_url": ("STRING", {
                    "multiline": True,
                    "default": "https://www.zcool.com.cn/u/14773876",
                    "placeholder": "请输入站酷用户主页URL"
                }),
            },
        }
    
    RETURN_TYPES = ("STRING", "STRING", "INT")
    RETURN_NAMES = ("username", "urls", "total_count")
    FUNCTION = "scrape_works"
    CATEGORY = "image-download"
    
    def scrape_works(self, zcool_url: str) -> Tuple[str, str, int]:
        """
        抓取站酷用户所有作品链接
        
        Args:
            zcool_url: 站酷用户主页URL
            
        Returns:
            tuple: (用户名, 所有作品链接的JSON字符串, 链接总数)
        """
        try:
            # 清理URL输入
            zcool_url = zcool_url.strip()
            if not zcool_url.startswith("http"):
                zcool_url = "https://" + zcool_url
            
            # 设置请求头模拟浏览器
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            works_urls = []
            page = 1
            
            while True:
                # 构建分页URL
                if page == 1:
                    page_url = zcool_url
                else:
                    page_url = f"{zcool_url.rstrip('/')}?p={page}#tab_anchor"
                
                response = requests.get(page_url, headers=headers)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 抓取用户名（只在第一页抓取）
                username = self._extract_username(soup)
                
                # 抓取当前页的作品链接
                page_links = self._extract_work_links(soup)
                
                if not page_links:
                    break
                    
                works_urls.extend(page_links)
                
                # 检查是否有下一页
                if not self._has_next_page(soup, page):
                    break
                    
                page += 1
            
            # 将链接列表转换为JSON字符串
            import json
            urls_json = json.dumps(works_urls, ensure_ascii=False, indent=2)
            
            return (username, urls_json, len(works_urls))
            
        except Exception as e:
            print(f"抓取失败: {str(e)}")
            return ("抓取失败", json.dumps([]), 0)
    
    def _extract_username(self, soup: BeautifulSoup) -> str:
        """从页面提取用户名"""
        # 尝试从多个可能的位置提取用户名
        selectors = [
            ".userContent .userInfo .infoData span[size='24']",
            ".userName",
            "[class*='userName']",
            ".author-name"
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(strip=True)
        
        # 从HTML中直接查找
        text_content = soup.get_text()
        match = re.search(r'摄影师[\w\u4e00-\u9fff]+', text_content)
        if match:
            return match.group()
        
        return "未知用户"
    
    def _extract_work_links(self, soup: BeautifulSoup) -> List[str]:
        """从页面提取作品链接"""
        work_links = []
        
        # 查找所有作品卡片
        work_cards = soup.select(".workList .cardBox, .contentCardBox, [data-is-view='true']")
        
        for card in work_cards:
            link = card.select_one("a[href*='work/']")
            if link and link.get('href'):
                href = link['href']
                # 确保链接完整
                if href.startswith('/'):
                    href = f"https://www.zcool.com.cn{href}"
                elif not href.startswith('http'):
                    href = f"https://www.zcool.com.cn{href}"
                
                work_links.append(href)
        
        return work_links
    
    def _has_next_page(self, soup: BeautifulSoup, current_page: int) -> bool:
        """检查是否有下一页"""
        # 查找分页导航
        pagination = soup.select_one(".pagination_wrap, .pageNext, [class*='page']")
        if not pagination:
            return False
        
        # 查找下一页按钮
        next_btn = pagination.select_one(".pageNext, [class*='next'], [title*='下一页']")
        if next_btn and 'disabled' not in str(next_btn):
            return True
        
        # 检查页码
        page_items = pagination.select(".pageItem, [class*='page']")
        for item in page_items:
            try:
                page_num = int(item.get_text(strip=True))
                if page_num == current_page + 1:
                    return True
            except ValueError:
                continue
        
        return False

# 注册节点
NODE_CLASS_MAPPINGS = {
    "ZCoolScraper": ZCoolScraperNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ZCoolScraper": "站酷用户主页作品链接抓取"
}