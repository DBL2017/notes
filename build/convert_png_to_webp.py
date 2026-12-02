#!/usr/bin/env python3
"""在部署前处理 Hugo 构建产物。

有效 PNG 会被编码为 WebP；验证新文件后，再从构建产物中删除原 PNG，
并更新生成文本文件中的本地图片引用。部署流程传入的是构建目录，
因此仓库中的源图片不会被改写。

如果 `.png` 文件实际不是 PNG（例如扩展名错误的 BMP），只有同名 WebP
文件头有效时才会复用该 WebP 并删除构建产物中的原文件。其他无效图像会
中止部署，避免静默发布失效引用。
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

# 根据文件签名判断真实格式，而不只依赖扩展名；源文件可能被错误命名，
# 若没有可用的 WebP 就删除原文件，会导致站点图片失效。
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
WEBP_SIGNATURE = b"RIFF"
# 只处理已知文本格式，避免扫描或改写图片、字体等二进制文件。
TEXT_SUFFIXES = {
    ".css",
    ".htm",
    ".html",
    ".js",
    ".json",
    ".md",
    ".svg",
    ".txt",
    ".webmanifest",
    ".xml",
}
# RSS XML 中嵌入的 HTML 会把引号编码为实体。使用 VERBOSE 模式时，
# `#` 会开启正则注释，因此 `&#34;` 中的井号必须写成 `\#`。
URL_ATTRIBUTE_PATTERN = re.compile(
    r"""(?P<prefix>\b(?:src|href|srcset|poster|background|content)\s*=\s*)
        (?P<quote>"|'|&\#34;|&quot;)(?P<value>.*?)(?P=quote)""",
    re.IGNORECASE | re.DOTALL | re.VERBOSE,
)
# CSS 图片引用不是 HTML 属性，因此需要单独处理 `url(...)`。
CSS_URL_PATTERN = re.compile(
    r"""(?P<prefix>\burl\(\s*)(?P<quote>["']?)(?P<value>[^)"']*?)
        (?P=quote)(?P<suffix>\s*\))""",
    re.IGNORECASE | re.VERBOSE,
)
# srcset 中可能有多个以逗号和空白分隔的图片 URL。
URL_TOKEN_PATTERN = re.compile(r"[^,\s]+")


def rewrite_png_url(url):
    """将本地 PNG URL 改为 WebP，同时保留查询参数和片段标识。"""
    leading_whitespace = url[: len(url) - len(url.lstrip())]
    trailing_whitespace = url[len(url.rstrip()) :]
    url = url.strip()
    parsed = urlsplit(url)
    # 远程 URL 和 data URL 不属于当前构建目录，不应改写。
    if parsed.scheme or parsed.netloc or not parsed.path.lower().endswith(".png"):
        return leading_whitespace + url + trailing_whitespace

    webp_path = parsed.path[:-4] + ".webp"
    rewritten = urlunsplit(
        (parsed.scheme, parsed.netloc, webp_path, parsed.query, parsed.fragment)
    )
    return leading_whitespace + rewritten + trailing_whitespace


def rewrite_references(content):
    """改写标记属性和 CSS 中的本地图片 URL，不改动普通正文。"""
    def replace_attribute(match):
        # srcset 可包含多个 URL，其他属性通常只有一个；逐个处理 URL token，
        # 以同时覆盖这两种格式。
        value = URL_TOKEN_PATTERN.sub(
            lambda token: rewrite_png_url(token.group(0)),
            match.group("value"),
        )
        return (
            match.group("prefix")
            + match.group("quote")
            + value
            + match.group("quote")
        )

    def replace_css_url(match):
        return (
            match.group("prefix")
            + match.group("quote")
            + rewrite_png_url(match.group("value"))
            + match.group("quote")
            + match.group("suffix")
        )

    content = URL_ATTRIBUTE_PATTERN.sub(replace_attribute, content)
    return CSS_URL_PATTERN.sub(replace_css_url, content)


def is_webp_file(path):
    """检查 RIFF 容器标识和 WEBP 类型标识，而不只检查文件扩展名。"""
    if not path.is_file():
        return False
    with path.open("rb") as webp_file:
        header = webp_file.read(12)
    return (
        len(header) == 12
        and header[:4] == WEBP_SIGNATURE
        and header[8:12] == b"WEBP"
    )


def convert_png_files(directory, cwebp):
    """转换 PNG，并在生成物通过校验后删除构建目录中的原文件。

    扩展名错误的非 PNG 文件只有在存在同名且文件头有效的 WebP 时才会删除；
    其他无法转换的输入会中止构建。返回值依次为新转换文件数和复用的 WebP 数。
    """
    converted = 0
    reused = 0
    png_files = sorted(
        path
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() == ".png"
    )

    for png_path in png_files:
        webp_path = png_path.with_suffix(".webp")
        with png_path.open("rb") as png_file:
            signature = png_file.read(len(PNG_SIGNATURE))

        if signature != PNG_SIGNATURE:
            if is_webp_file(webp_path):
                # 对已转换但扩展名错误的源文件（例如 qrcode_for_publisher.png），
                # 保留已有的 WebP 文件。
                print(
                    f"Removing non-PNG source with existing WebP: {png_path}",
                    file=sys.stderr,
                )
                png_path.unlink()
                reused += 1
                continue
            raise SystemExit(
                f"Cannot convert {png_path}: invalid PNG signature and "
                f"no matching WebP exists"
            )

        if webp_path.exists():
            if not webp_path.is_file():
                raise SystemExit(f"WebP output path is not a file: {webp_path}")
            # PNG 是有效源文件时，先删除旧的同名 WebP，确保生成结果是最新的。
            webp_path.unlink()

        # 使用站点选定的 80 质量参数，在文件大小和视觉细节之间取得平衡。
        result = subprocess.run(
            [cwebp, "-q", "80", str(png_path), "-o", str(webp_path)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            if webp_path.exists():
                webp_path.unlink()
            details = (result.stderr or result.stdout).strip()
            raise SystemExit(f"cwebp failed for {png_path}: {details}")
        if not webp_path.is_file() or webp_path.stat().st_size == 0:
            raise SystemExit(f"cwebp did not create a valid output: {webp_path}")
        if not is_webp_file(webp_path):
            raise SystemExit(f"cwebp produced an invalid WebP file: {webp_path}")

        # 只有新 WebP 通过校验后，才删除构建目录中的原 PNG。
        png_path.unlink()
        converted += 1

    return converted, reused


def rewrite_directory_references(directory):
    """只改写构建目录中受支持且使用 UTF-8 编码的文本文件。"""
    updated_files = 0
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue

        original = path.read_bytes()
        try:
            content = original.decode("utf-8")
        except UnicodeDecodeError as error:
            raise SystemExit(f"Cannot decode text file as UTF-8: {path}") from error

        updated = rewrite_references(content)
        if updated != content:
            path.write_bytes(updated.encode("utf-8"))
            updated_files += 1

    return updated_files


def main():
    """校验构建目录和 cwebp 工具，然后执行转换与引用更新。"""
    parser = argparse.ArgumentParser(
        description="Convert generated PNG images to WebP and rewrite local references."
    )
    parser.add_argument(
        "--directory",
        required=True,
        type=Path,
        help="Generated site directory to process",
    )
    args = parser.parse_args()
    directory = args.directory.resolve()
    if not directory.is_dir():
        raise SystemExit(f"Site directory does not exist: {directory}")

    cwebp = shutil.which("cwebp")
    if cwebp is None:
        raise SystemExit("cwebp not found in PATH; install the webp package")

    converted, reused = convert_png_files(directory, cwebp)
    updated_files = rewrite_directory_references(directory)
    print(
        f"Converted {converted} PNG files to WebP and removed their sources; "
        f"reused {reused} existing WebP files; updated references in "
        f"{updated_files} files."
    )


if __name__ == "__main__":
    main()
