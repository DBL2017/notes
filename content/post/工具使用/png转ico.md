---
title: "Png转ico"
date: 2026-11-06T09:33:08+08:00
categories: [工具使用]
tags: [图像处理, ImageMagick, ico, png, Favicon]
series: []
series_weight: 0
topics: [ImageMagick, ico, png, Favicon]
description: 本文介绍使用 ImageMagick 的 `convert` 命令将 PNG 转换为包含 16 至 256 多尺寸的 ICO 图标文件，并用 `identify -verbose` 配合 `grep` 查看 ICO 内部各图像尺寸的验证方法。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---

本文介绍使用 ImageMagick 的 `convert` 命令将 PNG 转换为包含 16 至 256 多尺寸的 ICO 图标文件，并用 `identify -verbose` 配合 `grep` 查看 ICO 内部各图像尺寸的验证方法。
<!--more-->

## 转换ico

### 方法一：使用 ImageMagick（推荐，Linux 命令行）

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
