# string_list_select.py
import json
from typing import List, Tuple


class StringListSelect:
    """
    字符串列表选择节点
    输入属性：str（可连接）
    配置属性：text_box、index
    输出属性：value、index、total
    合并顺序：text_box 在前，str 在后
    """

    @classmethod
    def INPUT_TYPES(cls) -> dict:
        return {
            "required": {
                "str": ("STRING", {"multiline": False, "default": "", "forceInput": True})
            },
            "optional": {
                "text_box": ("STRING", {"multiline": True, "default": ""}),
                "index": ("INT", {"default": 0, "min": 0, "max": 9999, "step": 1, "display": "number"})
            }
        }

    RETURN_TYPES = ("STRING", "INT", "INT")
    RETURN_NAMES = ("value", "index", "total")
    FUNCTION = "select"
    CATEGORY = "image-download"

    # ---------- 主处理函数 ----------
    def select(self, str: str, text_box: str = "", index: int = 0) -> Tuple[str, int, int]:
        items: List[str] = []

        # 1. 先解析 text_box（配置属性）
        if text_box.strip():
            items.extend(self._parse(text_box.strip()))

        # 2. 再解析 str（输入属性）
        if str.strip():
            items.extend(self._parse(str.strip()))

        # 去掉空行
        items = [item for item in items if item]

        total = len(items)
        if total == 0:
            return ("", 0, 0)

        idx = min(index, total - 1)
        return (items[idx], idx, total)

    # ---------- 解析工具 ----------
    def _parse(self, raw: str) -> List[str]:
        raw = raw.strip()
        if raw.startswith("[") and raw.endswith("]"):
            try:
                loaded = json.loads(raw)
                if isinstance(loaded, list):
                    return [str(v) for v in loaded]
            except Exception:
                pass  # 解析失败时按普通文本处理

        return [line.strip() for line in raw.splitlines() if line.strip()]


# ---------- 节点注册 ----------
NODE_CLASS_MAPPINGS = {
    "StringListSelect": StringListSelect
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "StringListSelect": "字符串列表选择"
}