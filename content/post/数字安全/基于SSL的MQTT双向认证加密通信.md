---
title: 基于SSL的MQTT双向认证加密通信
date: 2023-05-20T10:00:29+08:00
categories:
  - 数字安全
tags:
  - MQTT
  - mosquitto
  - MQTTX
  - SSL
  - TLS
  - SSL/TLS
  - 证书
  - 双向通信验证
series: 
series_weight: 0
topics: [MQTT, TLS, 双向认证, Mosquitto, 数字证书]
description: 
draft: false
toc: true
mathjax: false
hiddenFromHomePage: false
---

在Ubuntu22.04系统上，基于mosquitto version 2.0.11，搭建mqtt+ssl/tls broker。

测试工具有[MQTTX：跨平台 MQTT 5.0 桌面客户端工具](https://mqttx.app/zh)以及mqtt_sub和mqtt_pub。

<!--more-->

## 安装及配置

### mosquitto和mosquitto_sub的安装

```sh
sudo apt install mosquitto mosquitto_clients
# 启动管理

## 查看状态
sudo systemctl status mosquitto.service
## 启动mosquitto
sudo systemctl start mosquitto.service
## 关闭mosquitto
sudo systemctl stop mosquitto.service
## 重启mosquitto
sudo systemctl restart mosquitto.service

## 禁止开机启动mosquitto
sudo systemctl disable mosquitto.service
## 启用开机启动mosquitto
sudo systemctl enable mosquitto.service

```

### mosquitto配置

可以使用`man mosquitto.conf`查看配置参数信息，官网文档[Documentation | Eclipse Mosquitto](https://mosquitto.org/documentation/)。

mosquitto支持配置多种不同方式的监听方式，下面配置了基于MQTT+账密和MQTT+TLS两种方式。

下面是已经配置好的mosquit的目录结构：
```ascii
mosquitto/
├── aclfile.example
├── ca_certificates
│   ├── full.crt
│   └── README
├── certs
│   ├── README
│   ├── server.crt
│   └── server.key
├── conf.d
│   ├── README
│   ├── tcp.conf
│   └── tls.conf
├── mosquitto.conf
├── password_file
├── pskfile.example
└── pwfile.example
```

从目录结构和README中可以看出，所有用户自定义配置文件都放置在`/etc/mosquitto/conf.d`目录中。
```bash
$ cat /etc/mosquitto/conf.d/README 
Any files placed in this directory that have a .conf ending will be loaded as
config files by the broker. Use this to make your local config.
```

### TLS配置

查看针对TLS的配置文件`/etc/mosquitto/conf.d/tls.conf`的内容如下：
```bash
$ cat /etc/mosquitto/conf.d/tls.conf 
listener 8883
allow_anonymous true

cafile /etc/mosquitto/ca_certificates/full.crt
certfile /etc/mosquitto/certs/server.crt
keyfile /etc/mosquitto/certs/server.key

require_certificate true
tls_version tlsv1.2
use_identity_as_username false
use_subject_as_username false
```

此处使用的证书是由 [OpenSSL生成RSA证书链](OpenSSL生成RSA证书链.md)文档中生成。

其中的参数意义如下：

| 参数                     | 含义                                                                                                                                                                                                                                   |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| listener                 | Listen for incoming network connection on the specified port. A second optional argument allows the listener to be bound to a specific ip address/hostname.                                                                            |
| allow_anonymous          | Boolean value that determines whether clients that connect without providing a username are allowed to connect. 此处设置为true的原因是已经使用双向证书进行验证                                                                         |
| cafile                   | cafile is used to define the path to a file containing the PEM encoded CA certificates that are trusted when checking incoming client certificates.用以校验客户端证书                                                                  |
| certfile                 | Path to the PEM encoded server certificate.                                                                                                                                                                                            |
| keyfile                  | Path to the PEM encoded server key.                                                                                                                                                                                                    |
| require_certificate      | By setting require_certificate to true, a client connecting to this listener must provide a valid certificate in order for the network connection to proceed. 决定是否需要客户端证书，以书双向认证                                     |
| tls_version              | Configure the minimum version of the TLS protocol to be used for this listener. Possible values are tlsv1.3, tlsv1.2 and tlsv1.1.                                                                                                      |
| use_subject_as_usename   | If require_certificate is true, you may set use_subject_as_username to true to use the complete subject value from the client certificate as a username. If this is true, the password_file option will not be used for this listener. |
| use_identity_as_username | Set use_identity_as_username to have the psk identity sent by the client used as its username.                                                                                                                                         |

配置完成后重启mosquitto即可。

### MQTT+账密

密码配置官网文档[Authentication methods | Eclipse Mosquitto](https://mosquitto.org/documentation/authentication-methods/)

配置密码命令如下：
```bash
# 创建密码文件，并添加用户。如果密码文件已存在，则覆盖。
mosquitto_passwd -c <password file> <username>
# 在密码文件中添加用户
mosquitto_passwd <password file> <username>
# 从密码文件中删除用户
mosquitto_passwd -D <password file> <username>
# 添加或更新密码
mosquitto_passwd <password file> <username> <password>
```

将密码文件配置给mosquitto broker，其配置方式如下：
```bash
$ cat tcp.conf 
listener 1883
password_file /etc/mosquitto/password_file
```

配置完成之后重启即可生效。

## MQTTX连接配置

### MQTT+TLS连接

![](MQTTX+TLS连接配置.png)

### MQTT连接

![](MQTT连接.png)

## mosquitto客户端使用

` mosquitto_pub -h localhost -p 1883 -u admin -P public -t test -m "Hello,world1"`

`mosquitto_sub -h localhost -p 8883 --cafile ~/ca/client/full.crt --key ~/ca/client/client.key --cert ~/ca/client/client.crt -t "test" -i "client" -d`

mosquitto_sub的参数说明如下：

| mosquitto_sub参数 | 说明                                                    |
| ----------------- | ------------------------------------------------------- |
| --cafile          | 根证书                                                  |
| --key             | 客户端私钥                                              |
| --cert            | 客户端证书                                              |
| --insecure        | 不检查服务端证书的CN和host是否匹配，和上面的MQTTX的一致 |
| --tls-version     | tls版本，可选值tlsv1.1 tlsv1.2 tlsv1.3                  |
| -h                | host                                                    |
| -p                | port                                                    |
| -t                | topic                                                   |
| -i                | client id                                               |
| -d                | debug                                                   |
| -V                | 指定MQTT版本，可选mqttv5 mqttv31 mqtt311                |
| --help            | 用法说明                                                |