---
title: "GIT-LOG"
date: 2022-09-27T10:06:33+08:00
categories: [Git]
tags: [Git, log]
description:
draft: false
toc: true
---

## 名称

git-log：显示提交历史

## 使用方法

`git log [<option>] [<revision range>] [[--] <path> ...]`

## 描述

显示提交历史

该命令采用适用于`git rev-list`的选项来控制显示内容和方式，采用适用于`git diff`的选项可以显示每次提交的变化内容。

## 参数说明

## 通用DIFF选项

| 选项 | 说明 |
|:----|:-----|
| --name-only | 显示变化的文件名 |
| --name-status | 显示变化的文件名和状态 |