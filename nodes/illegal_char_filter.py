import re
from typing import Dict, Tuple

class IllegalCharFilter:
    """
    过滤（或替换）Windows / macOS / Linux 中不能出现在文件/文件夹名中的字符。
    """

    # 通用非法字符（Windows + *nix）
    ILLEGAL_CHARS = re.compile(r'[<>:\"/\\|?*\x00-\x1f]')

    @classmethod
    def INPUT_TYPES(cls) -> Dict:
        return {
            "required": {
                "str": ("STRING", {"multiline": False, "default": ""}),
                "replacement": ("STRING", {"multiline": False, "default": "_"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "filter"
    CATEGORY = "image-download"
    OUTPUT_NODE = False

    def filter(self, str: str, replacement: str) -> Tuple[str]:
        # 如果 replacement 为空字符串，则直接删除非法字符
        if replacement == "":
            cleaned = self.ILLEGAL_CHARS.sub("", str)
        else:
            cleaned = self.ILLEGAL_CHARS.sub(replacement, str)
        return (cleaned,)

# ComfyUI 节点注册
NODE_CLASS_MAPPINGS = {
    "IllegalCharFilter": IllegalCharFilter,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "IllegalCharFilter": "非法字符过滤",
}