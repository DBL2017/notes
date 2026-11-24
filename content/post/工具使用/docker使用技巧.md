---
title: docker使用技巧
date: 2026-11-17T20:09:39+08:00
categories:
  - 工具使用
tags:
  - Docker
  - Docker CLI
  - 容器管理
  - 镜像管理
topics: [Docker, Ubuntu, Docker, 容器管理, 镜像导入导出]
series: []
series_weight: 0
description: 本文介绍在 Ubuntu 上安装 Docker，并汇总镜像与容器的导入导出、创建、查看、进入、停止及资源调整命令；同时说明 `save/load` 用于镜像，`export/import` 用于容器文件系统归档，二者不可混用
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
stickyHomePage: false
---
本文介绍在 Ubuntu 上安装 Docker，并汇总镜像与容器的导入导出、创建、查看、进入、停止及资源调整命令；同时说明 `save/load` 用于镜像，`export/import` 用于容器文件系统归档，二者不可混用
<!--more-->
## docker安装

Ubuntu系统中安装Docker命令如下所示：

```sh
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo ${UBUNTU_CODENAME:-$VERSION_CODENAME}) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

## docker常用命令

1. 导出镜像：`docker save -o image.tar my-image:latest`
2. 导入镜像：`docker load -i image_file`
3. 从镜像创建容器：`docker run -itd --name [container_name] -v [host_dir:container_dir] [image] /bin/bash`，示例：`docker run -itd --name ubuntu-18.04_bn800v1 -v /home:/home ubuntu-18.04-x86_64:bn800v1 /bin/bash`
4. 查看容器：`docker ps -a`
5. 进入容器：`docker exec -u blduan -w /home/blduan/work_directory/hn/be400v1/Iplatform -it ubuntu14.04_be400v1 /bin/bash`
6. 添加用户：`adduser blduan` 需要和宿主机保持相同，才可以共用主目录
7. 停止容器：`docker stop [container_name]`
8. 修改容器占用的内存大小：`docker update --memory 8g --memory-swap 8g ubuntu14.04_be400v1`
9. 查看容器配置：`docker inspect ubuntu14.04_be400v1`

## 注意

`docker save/load`和`docker export/import`不能混用，否则会导致容器文件系统混乱。

`docker save/load` 用于**打包和恢复镜像**；`docker export/import` 用于**从文件系统归档创建新镜像**。

```sh
docker save -o image.tar my-image:latest
docker load -i image.tar

docker export my-container -o rootfs.tar
docker import rootfs.tar my-image:latest
```
