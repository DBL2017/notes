---
title: "文件和目录"
date: 2021-08-18T22:55:48+08:00
categories: [读书笔记,Unix环境编程]
tags: [文件和目录, Unix]
description:
draft: false
---
本文主要包含阅读《Unix环境高级编程》之后的一些总结，以及一些代码片段。代码片段包含功能有清空文件夹
<!--more-->

## 清空文件夹

* 主要用到一下几个接口：
  * `opendir`：用于打开文件夹，参数是目录的绝对地址，返回DIR指针，所在头文件`dirent.h`
  * `readdir`：读取目录中的每一项，参数是`opendir`返回的DIR指针，返回值是dirent结构体。所在头文件`dirent.h`
  * `lstat`：获取当前文件的状态属性，参数是文件的绝对路径，返回值文件状态结构体stat，所在头文件`sys/stat.h`。
  * `rmdir`：删除一个空的文件夹，参数是文件夹的绝对路径，成功返回0，所在头文件`sys/stat.h`。
  * `remove`：删除一个文件，参数同样是文件的绝对路径，成功返回0，所在头文件`stdio.h`。

    ~~~C
    /*************************************************************************
    > File Name: empty_dir.c
    > Author: blduan
    > Mail: 1578770584@qq.com
    > Created Time: Wed 18 Aug 2021 10:19:33 PM CST
    > Description: 给定一个目录，清空该目录下所有文件以及文件夹
    ************************************************************************/
    #include <dirent.h>  //opendir, readdir
    #include <stdio.h>   //remove
    #include <string.h>
    #include <sys/stat.h>  //rmdir
    #include <unistd.h>    //chdir

    void empty_dir(char* pathname) {
        DIR* dp;
        struct dirent* entry;
        struct stat statbuf;
        char temp[1024] = {0};
        if (pathname != NULL && strlen(pathname) > 0) {
            if ((dp = opendir(pathname)) != NULL) {
                while ((entry = readdir(dp)) != NULL) {
                    if (strcmp(entry->d_name, ".") != 0 &&
                        strcmp(entry->d_name, "..") != 0) {
                        memset(temp, 0, sizeof(temp));
                        snprintf(temp, sizeof(temp), "%s/%s", pathname,
                                entry->d_name);
                        printf("temp: %s\n", temp);
                        lstat(temp, &statbuf);
                        if (S_ISDIR(statbuf.st_mode)) {
                            printf("%s is a directory\n", entry->d_name);
                            empty_dir(temp);
                            rmdir(temp);
                        } else {
                            printf("%s is a file\n", entry->d_name);
                            remove(temp);
                        }
                    }
                }
            } else {
                printf("opendir %s failed\n", pathname);
            }
        }
    }

    int main(int argc, char* argv[]) {
        if (argc == 2) {
            empty_dir(argv[1]);
        } else {
            printf("params nums error\n");
        }
        return 0;
    }
    ~~~
