---
title: VMWare共享文件夹
date: 2026-11-07T14:43:00+08:00
categories:
  - 工具使用
tags:
  - 共享文件夹
  - HGFS
  - VMWare
topics: [共享文件夹, HGFS, VMWare, 共享文件, systemd, mount]
series: []
series_weight: 0
description:
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
经过之前在Windows上搭建samba server，然后在VMWare虚拟机中访问，存在一个很严重的问题是，当Windows的网络环境发生变化时，这个连接就比较容易断，同时通过systemd启动时也存在偶发没有连接上的问题。

针对上述问题，接下来采用VMWare原生支持的共享文件夹进行内容共享，同时该方式不用经过完整的网络协议栈，理论速率要比samba快不少。
<!--more-->

## VMWare配置

![虚拟机设置中配置共享文件夹](虚拟机设置中配置共享文件夹.png)

## 虚拟机配置

1. 先安装`open-vm-tools`，安装命令`sudo apt install open-vm-tools`，然后重启查看`/mnt`目录是否已经自动挂载上`/mnt/hgfs/D`。
2. 如果没有则需要手动挂载，挂载命令是

```sh
sudo mkdir /mnt/hgfs
sudo mount -t fuse.vmhgfs-fuse .host:/ /mnt/hgfs -o allow_other
```

### 配置为 systemd 开机自动挂载

先确保挂载目录存在：

```sh
sudo mkdir -p /mnt/hgfs
```

创建 `/etc/systemd/system/mnt-hgfs.mount`：

```ini
[Unit]
Description=VMware Shared Folders

[Mount]
What=.host:/
Where=/mnt/hgfs
Type=fuse.vmhgfs-fuse
Options=allow_other

[Install]
WantedBy=multi-user.target
```

重新加载 systemd 并启用 mount unit：

```sh
sudo systemctl daemon-reload
sudo systemctl start mnt-hgfs.mount
sudo systemctl enable mnt-hgfs.mount
```

这样会在开机时自动挂载。检查状态可使用：

```sh
systemctl status mnt-hgfs.mount
ls /mnt/hgfs/
D
```
