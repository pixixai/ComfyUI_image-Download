import re
import torch
import requests
from bs4 import BeautifulSoup
import numpy as np
from PIL import Image
import io

class ZhankuWorkDownload:
    """
    站酷作品下载节点（单链接版）
    输入：单个作品链接
    输出：
        images  — List[IMAGE]  该作品下所有原图
        title   — 作品标题
        url     — 作品链接
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "work_link": ("STRING", {
                    "multiline": False,   # 单行
                    "default": "https://www.zcool.com.cn/work/xxxxxxxx.html"
                })
            },
        }

    RETURN_TYPES = ("IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("images", "title", "url")
    FUNCTION = "execute"
    CATEGORY = "image-download"

    # -------------------------------------------------
    def execute(self, work_link: str):
        link = work_link.strip()
        if not link:
            dummy = torch.zeros((64, 64, 3))
            return ([dummy], "None", "None")

        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        })

        try:
            resp = session.get(link, timeout=15)
            resp.raise_for_status()
        except Exception as e:
            print(f"[ZhankuDownload] 无法访问 {link} : {e}")
            dummy = torch.zeros((64, 64, 3))
            return ([dummy], "None", "None")

        soup = BeautifulSoup(resp.text, "html.parser")
        first_img = soup.find("img", class_=re.compile(r"photoImage"))
        title = first_img.get("alt", "Untitled") if first_img else "Untitled"

        imgs = soup.find_all("img", class_=re.compile(r"photoImage"))
        all_images = []

        for img in imgs:
            src = img.get("data-src") or img.get("src")
            if not src:
                continue
            src = src.split("?")[0]
            try:
                img_resp = session.get(src, timeout=15)
                img_resp.raise_for_status()
                pil_img = Image.open(io.BytesIO(img_resp.content)).convert("RGB")
                tensor = torch.from_numpy(np.array(pil_img).astype(np.float32) / 255.0)
                all_images.append(tensor)      # (H, W, C)
            except Exception as e:
                print(f"[ZhankuDownload] 下载失败 {src} : {e}")

        if not all_images:
            dummy = torch.zeros((64, 64, 3))
            return ([dummy], "None", link)

        return (all_images, title, link)


# -------------------- ComfyUI 注册 --------------------
NODE_CLASS_MAPPINGS = {
    "ZhankuWorkDownload": ZhankuWorkDownload,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "ZhankuWorkDownload": "站酷作品下载",
}