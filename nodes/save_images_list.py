import os
import re
from pathlib import Path
from PIL import Image
import torch
import numpy as np

# 仅过滤文件名/文件夹名非法字符的正则
ILLEGAL_CHARS = re.compile(r'[<>:\"/\\|?*\x00-\x1f]')

def sanitize(name: str) -> str:
    """把不能用于文件/文件夹名的字符替换为下划线"""
    return ILLEGAL_CHARS.sub('_', name).strip()

class SaveImagesList:
    """
    保存任意形式图像到指定文件夹（支持列表/单张/批次）
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "save_path": ("STRING", {
                    "multiline": True,
                    "default": "D:/ComfyUI-Outputs"
                }),
                "image_name": ("STRING", {"default": "img"}),
                "subfolder": ("STRING", {"default": ""}),
                "format": (["default", "png", "jpg", "webp"], {"default": "default"})
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("status",)
    FUNCTION = "execute"
    CATEGORY = "image-download"

    def execute(self, images, save_path, image_name, subfolder, format):
        save_path = save_path.strip()
        if not save_path:
            return ("保存路径为空",)

        tensor_list = self._flatten_images(images)
        if not tensor_list:
            return ("未检测到任何图像",)

        # 仅过滤子文件夹和文件名
        root = Path(save_path)
        subfolder = sanitize(subfolder.strip())
        if subfolder:
            root = root / subfolder
        root.mkdir(parents=True, exist_ok=True)

        base_name = sanitize(image_name.strip()) or "img"
        count = 0

        for idx, tensor in enumerate(tensor_list, 1):
            try:
                arr = (tensor.cpu().numpy() * 255).clip(0, 255).astype(np.uint8)
                pil_img = Image.fromarray(arr)

                ext = self._pick_ext(pil_img, format)
                file_name = f"{base_name}_{idx:03d}.{ext}"
                full_path = root / file_name

                save_kwargs = {}
                if ext == "jpg":
                    save_kwargs["quality"] = 95
                pil_img.save(full_path, **save_kwargs)
                count += 1
            except Exception as e:
                return (f"第 {idx} 张图保存失败：{e}",)

        return (f"成功保存 {count} 张图到 {root}",)

    def _flatten_images(self, images):
        if isinstance(images, (list, tuple)):
            return list(images)
        if isinstance(images, torch.Tensor):
            if images.ndim == 4:
                return [images[i] for i in range(images.shape[0])]
            elif images.ndim == 3:
                return [images]
        return []

    def _pick_ext(self, pil_img, fmt):
        return "png" if fmt == "default" else fmt


NODE_CLASS_MAPPINGS = {"SaveImagesList": SaveImagesList}
NODE_DISPLAY_NAME_MAPPINGS = {"SaveImagesList": "保存图像列表到文件夹"}