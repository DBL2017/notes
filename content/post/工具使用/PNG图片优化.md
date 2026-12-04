---
title: "PNG图片优化"
date: 2026-11-06T09:33:08+08:00
categories: [工具使用]
tags: [图像处理, ImageMagick, ico, png, Favicon, WebP, 图片压缩]
series: []
series_weight: 0
topics: [ImageMagick, ico, png, Favicon, WebP, 图片压缩]
description: 本文介绍使用 ImageMagick 的 `convert` 命令将 PNG 转换为包含 16 至 256 多尺寸的 ICO 图标文件，并用 `identify -verbose` 配合 `grep` 查看 ICO 内部各图像尺寸的验证方法。同时解决网页PNG体积过大明显影响加载速度的问题，比较缩小尺寸、无损优化、有损压缩等可行方案，并分析WebP及AVIF转换利弊与影响，考虑截图难裁剪色彩复杂并尽量保留高画质，因此选择图片转换为WebP格式用于网站。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---

本文介绍将PNG制作成多尺寸ICO图标，并使用识别工具核验文件内部图像尺寸信息。同时解决网页PNG体积过大明显影响加载速度的问题，比较缩小尺寸、无损优化、有损压缩等可行方案，并分析WebP及AVIF转换利弊与影响，考虑截图难裁剪色彩复杂并尽量保留高画质，因此选择图片转换为WebP格式用于网站。
<!--more-->

## 图标转换ico

### 方法一：使用 ImageMagick

安装 ImageMagick：

```bash
sudo apt install imagemagick   # Debian/Ubuntu
```

转换命令：

```bash
# 生成包含多种尺寸的 favicon.ico
convert -background none -density 300 favicon.png \
 -define icon:auto-resize=16,32,48,64,128,256 favicon.ico
```

## 查看ico文件

使用 `identify -verbose` 命令检查 ICO 文件内部包含的图像尺寸。

```bash
identify -verbose favicon.ico | grep "geometry:"
```

**输出示例（多尺寸 ICO）：**

```sh
$ identify -verbose favicon.ico | grep "geometry:"
Page geometry: 16x16+0+0
Page geometry: 32x32+0+0
Page geometry: 48x48+0+0
Page geometry: 64x64+0+0
Page geometry: 128x128+0+0
Page geometry: 256x256+0+0
geometry: 16x16
geometry: 32x32
geometry: 48x48
geometry: 64x64
geometry: 256x256
```

## 压缩png

### 背景

当前博客加载的是png格式的原图，加载速度很慢，解决思路是在尽可能不影响体验的情况下，压缩png文件达到快速加载的目的

### AI给出的解决方案

- **先按网页实际显示尺寸缩小图片**：比如页面只显示 400×300，就没必要加载 3000×2000 的原图，通常这是最有效的一步。
- **保留 PNG 并无损优化**：可用 `oxipng -o 4 --strip safe image.png`，画质不变，但体积缩减可能有限。
- **可接受轻微画质损失时**：用 `pngquant --quality=65-80 --strip --output optimized.png -- image.png`，适合色彩较少的图。
- **照片或大图优先转 WebP/AVIF**：例如 `cwebp -q 80 image.png -o image.webp`；通常比 PNG 小很多。透明背景也可以保留。

结合现实情况，博客文章中的图片都是直接截图，根据页面选择继续裁剪不现实，其次保留PNG并进行无损优化效果不明显，最后截图可能会有多种色彩，接受画质损失也不行，因此采用转WebP/AVIF方案。

### 转WebP/AVIF

1. 安装工具：`sudo apt install webp`。
2. 转换示例如下：

```sh
$ cwebp -q 80 主页示例.png -o 主页示例.webp
Saving file '主页示例.webp'
File:      主页示例.png
Dimension: 1846 x 963
Output:    71060 bytes Y-U-V-All-PSNR 47.08 48.40 48.90   47.54 dB
(0.32 bpp)
block count:  intra4:       1287  (18.19%)
intra16:      5789  (81.81%)
skipped:      5720  (80.84%)
bytes used:  header:            434  (0.6%)
mode-partition:   7726  (10.9%)
Residuals bytes  |segment 1|segment 2|segment 3|segment 4|  total
macroblocks:  |       1%|       5%|      13%|      81%|    7076
quantizer:  |      27 |      27 |      23 |      18 |
filter level:  |       8 |       5 |       4 |       4 |
$ ll
total 492K
-rwxrwxrwx 1 xxx xxx 206K Jun 28  2025 主页示例.png
-rwxrwxrwx 1 xxx xxx  70K Dec  2 10:57 主页示例.webp
-rwxrwxrwx 1 xxx xxx 211K Jun 28  2025 文章内容示例图.png
```

可以看到优化效果可以达到66%。

### 部署

部署分为 GitHub Actions 和本地部署两种方式。Hugo 的 Markdown 图片渲染钩子会在生成 HTML 时把本地 PNG 引用改为 WebP；随后两种流程都会调用 `build/convert_png_to_webp.sh`，将构建目录中的 PNG 转成质量为 80 的 WebP，并删除成功转换的 PNG。已存在的同名 WebP 会在重新生成前替换；扩展名为 PNG 但实际不是 PNG 的文件，只有存在有效同名 WebP 时才会复用并删除。仓库中的原始图片不会被修改。

本地部署需要安装 `cwebp` 和 `file`（Debian/Ubuntu 可执行 `sudo apt install webp file`）。GitHub Actions 会自动安装这两个工具。

部署方案是：

1. Hugo 渲染 Markdown 图片时，将 PNG 的 `src` 和放大链接改为 WebP。
2. 使用 shell 命令将构建目录中的 PNG 转为 WebP，转换失败则停止部署。

## 问题排查

### 图片转换失败问题

#### 问题描述

```text
notes/themes/maupassant/static/img$ cwebp -q 80 qrcode_for_publisher.png -o qrcode_for_publisher.webp
Error! Could not process file qrcode_for_publisher.png
Error! Cannot read input picture file 'qrcode_for_publisher.png'
```

#### 原因分析

原因已定位：当前工作区里的 `qrcode_for_publisher.png` 实际是 **BMP 文件**，只是扩展名写成了 `.png`。文件确实存在，大小约 4.7 MB；`file` 识别到它是 `PC bitmap`（1885×624、32 位），所以 `cwebp` 无法按 PNG 解码。仅改扩展名不能转换格式。部署时如果存在有效的同名 WebP，shell 转换流程会复用该 WebP；否则会报错并停止部署。

#### 解决方案

先将它真正转换成 PNG，再编码为 WebP：

```bash
sudo apt install imagemagick
magick BMP:qrcode_for_publisher.png PNG:qrcode_for_publisher_fixed.png
cwebp -lossless qrcode_for_publisher_fixed.png -o qrcode_for_publisher.webp
```
