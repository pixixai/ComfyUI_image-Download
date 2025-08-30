import re
import math
import requests

class ZcoolFavoritesFetcher:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "favorites_urls": ("STRING", {
                    "multiline": True,
                    "default": "https://www.zcool.com.cn/collection/ZMjc3ODg2MjQ=?",
                }),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "INT")  # urls 改回字符串
    RETURN_NAMES = ("title", "urls", "total")  
    FUNCTION = "fetch_links"
    CATEGORY = "image-download"

    def fetch_links(self, favorites_urls):
        urls = favorites_urls.strip().split("\n")
        all_results = []

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.zcool.com.cn/",
            "Accept": "application/json, text/plain, */*"
        }

        for url in urls:
            url = url.strip()
            if not url:
                continue

            html = requests.get(url, headers=headers).text

            # 提取收藏夹ID
            id_match = re.search(r'"favoriteFolder":\{"id":(\d+),', html)
            if not id_match:
                return ("无法提取ID", "", 0)
            fav_id = id_match.group(1)

            # 提取收藏夹标题
            title_match = re.search(r'"favoriteFolder":\{"id":\d+,"name":"(.*?)"', html)
            title = title_match.group(1) if title_match else "未找到标题"

            # 分页抓取
            links = []
            total_pages = None
            ps = 25  # 每页条数

            # 先请求第一页
            api_url = f"https://www.zcool.com.cn/p1/collection/contents?id={fav_id}&type=28&p=1&ps={ps}"
            resp = requests.get(api_url, headers=headers)
            try:
                data = resp.json()
            except Exception:
                return (f"{title} - API返回非JSON: {resp.text[:200]}", "", 0)

            first_page_works = []
            total_count = None

            if isinstance(data.get("data"), dict) and "list" in data["data"]:
                first_page_works = data["data"]["list"]
                total_count = data["data"].get("total")
            elif "datas" in data and isinstance(data["datas"], list):
                first_page_works = data["datas"]
                total_count = data.get("total") or data.get("totalCount")

            # 添加第一页数据
            for work in first_page_works:
                if "pageUrl" in work:
                    links.append(work["pageUrl"])
                elif "idStr" in work:
                    links.append(f"https://www.zcool.com.cn/work/{work['idStr']}.html")

            # 计算总页数
            if total_count:
                total_pages = math.ceil(total_count / ps)
            else:
                total_pages = 9999  # 靠空数据提前结束

            # 抓取剩余页
            for page in range(2, total_pages + 1):
                api_url = f"https://www.zcool.com.cn/p1/collection/contents?id={fav_id}&type=28&p={page}&ps={ps}"
                resp = requests.get(api_url, headers=headers)
                try:
                    data = resp.json()
                except Exception:
                    break

                works = []
                if isinstance(data.get("data"), dict) and "list" in data["data"]:
                    works = data["data"]["list"]
                elif "datas" in data and isinstance(data["datas"], list):
                    works = data["datas"]

                if not works:
                    break

                for work in works:
                    if "pageUrl" in work:
                        links.append(work["pageUrl"])
                    elif "idStr" in work:
                        links.append(f"https://www.zcool.com.cn/work/{work['idStr']}.html")

            all_results.append({
                "title": title,
                "urls": links,
                "total": len(links)
            })

        if all_results:
            result = all_results[0]
            return (result["title"], "\n".join(result["urls"]), result["total"])
        else:
            return ("未找到数据", "", 0)


NODE_CLASS_MAPPINGS = {
    "ZcoolFavoritesFetcher": ZcoolFavoritesFetcher
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ZcoolFavoritesFetcher": "站酷收藏夹作品链接抓取"
}
