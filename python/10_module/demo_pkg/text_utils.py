"""文本处理工具模块：模块之间可以互相配合（nested.py 就会导入它）。"""


def slugify(text):
    """把 Hello Python World 变成 hello-python-world"""
    return "-".join(text.lower().split())


def shout(text):
    return text.upper() + "!"