---
title: "FTP服务器搭建和配置"
date: 2022-10-30T15:06:04+08:00
categories: [Tools]
tags: [FTP, vsftpd]
description:
draft: false
toc: false
---

FTP全称File Transfer Protocol，文件传输协议，用于基于网络的客户端和服务器之间的文件传输，类似于邮件传输协议SMTP和长文本传输协议HTTP。

常见的FTP Server有ProFTPD，vsftpd等，下面主要使用vsftpd。

<!--more-->

## vsftpd简介

vsftpd是GPL许可的FTP服务器软件，适用于类Unix系统。

vsftpd是安全、高性能且稳定的。

下面是使用vsftpd的一些站点：

ftp.redhat.com
* ftp.suse.com
* ftp.debian.org
* ftp.freebsd.org
* ftp.gnu.org
* ftp.gnome.org
* ftp.kde.org
* ftp.kernel.org

## vsftpd安装配置

[vsftpd配置文档](https://security.appspot.com/vsftpd/vsftpd_conf.html)

## vsftpd测试

