---
title: Win11上nvim配置文件目录路径设置
date: 2024-06-06T16:06:32+08:00
categories:
  - 工具使用
tags:
  - NVIM
series: 
series_weight: 0
topics: [Neovim, Windows, XDG_CONFIG_HOME, 配置文件, 环境变量]
description: windows下配置neovim，包括默认配置路径init.lua或init.vim，以及插件安装位置等。
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
Windows下neovim的相关配置。

默认情况下nvim的配置文件位置在`~/AppData/Local/nvim/init.lua`，如果设置了`XDG_CONFIG_HOME`，则配置文件位置在`$XDG_CONFIG_HOME/nvim/init.lua`。
<!--more-->

## 环境变量

配置文件位置，添加环境变量：`XDG_CONFIG_HOME=D:\NVIM`。

插件安装位置，添加环境变量：`XDG_DATA_HOME=D:\NVIM`。