---
title: 使用PahoMQTT进行MQTT认证加密连接
date: 2024-03-04T11:42:00+08:00
categories:
  - 开源三方
tags:
  - MQTT
  - 认证
  - 加解密
  - Paho
series: 
series_weight: 0
description: 
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
---
认证是确认身份的合法与可信。

加密是确保消息传输或存储过程中的机密性和安全性。

本文通过使用Paho.mqtt.c库实现MQTT+TLS消息加密功能，在对自签名密钥支持认证与加密。
<!--more-->

## 认证与加密

### 认证

**认证是用于确认一个实体的的身份是否合法和可信的过程**。

在网络通信过程中，认证通常用于确认用户、设备或系统的设部分，以确保只有授权的实体能够访问特定的资源或执行特定的操作。

**认证通常依赖于身份验证机制，如用户名和密码、数字证书、生物识别技术等**。

认证的目的是确保身份的真实性和完整性，防止未经授权的访问和欺骗。

### 加密

**加密是将命名数据转化为密文的过程，用以确保数据在传输或存储过程中的机密性和安全性**。

加密算法分为对称加密和非对称加密两种类型。

对称加密使用相同的密钥进行加密和解密。

非对称加密使用公钥和私钥分别进行加密和解密。

## PahoMQTT SSL配置说明

Paho MQTT C Client Library提供的数据结构`MQTTClient_SSLOptions`支持三种方式TLS连接，分别是
1. 单项认证+加密：即仅配置`trustStore`与`enableServerCertAuth`参数用于**客户端验证服务端证书**并通过**服务端证书进行数据加密**。
2. 双向认证+加密：需要配置`trustStore, enableServerCertAuth, keyStore, privateKey`参数用于**客户端与服务端进行双向验证证书并各自通过对端的证书加密**。
3. 不认证+加密：无需配置参数，客户端不验证服务端证书，**仅使用服务端证书对数据进行加密**。

认证方式有多种，比如用户名密码、数字证书、生物识别等，**在第3种“不认证+加密”的情况下，通常使用的是用户名密码来辅助认证**。

```c
typedef struct
{
    /** The file in PEM format containing the public digital certificates trusted by the client. */
    // 被客户端信任的证书，可以是自签名证书或者CA证书，用于验证服务端证书
    const char* trustStore;

    /** The file in PEM format containing the public certificate chain of the client. It may also include
     * the client's private key.
     */
    // 客户端的证书链，用于双向认证时发送给服务端
    const char* keyStore;

    /** If not included in the sslKeyStore, this setting points to the file in PEM format containing
     * the client's private key.
     */
    // 客户端私钥，双向认证加密时用于解密服务端加密的数据（使用客户端证书加密）
    const char* privateKey;

    /** The password to load the client's privateKey if encrypted. */
    // 客户端私钥密码，当客户端私钥加密时使用
    const char* privateKeyPassword;

    /**
     * The list of cipher suites that the client will present to the server during the SSL handshake. For a
     * full explanation of the cipher list format, please see the OpenSSL on-line documentation:
     * http://www.openssl.org/docs/apps/ciphers.html#CIPHER_LIST_FORMAT
     * If this setting is ommitted, its default value will be "ALL", that is, all the cipher suites -excluding
     * those offering no encryption- will be considered.
     * This setting can be used to set an SSL anonymous connection ("aNULL" string value, for instance).
     */
    // 客户端将在 SSL 握手过程中呈现给服务器的密码套件列表
    const char* enabledCipherSuites;

    /** True/False option to enable verification of the server certificate **/
    // 是否验证客户端证书，表明是否要进行认证，还是只加密不认证
    int enableServerCertAuth;

    /** The SSL/TLS version to use. Specify one of MQTT_SSL_VERSION_DEFAULT (0),
     * MQTT_SSL_VERSION_TLS_1_0 (1), MQTT_SSL_VERSION_TLS_1_1 (2) or MQTT_SSL_VERSION_TLS_1_2 (3).
     * Only used if struct_version is >= 1.
     */
    // TLS版本
    int sslVersion;

    /**
     * Whether to carry out post-connect checks, including that a certificate
     * matches the given host name.
     * Exists only if struct_version >= 2
     */
    // 是否验证服务器证书中的hostname与建立连接的是否匹配
    int verify;

    /**
     * From the OpenSSL documentation:
     * If CApath is not NULL, it points to a directory containing CA certificates in PEM format.
     * Exists only if struct_version >= 2
     */
    // 客户端信任的证书目录
    const char* CApath;

    /**
     * Callback function for OpenSSL error handler ERR_print_errors_cb
     * Exists only if struct_version >= 3
     */
    // SSL出错回调
    int (*ssl_error_cb)(const char* str, size_t len, void* u);

    /**
     * Application-specific contex for OpenSSL error handler ERR_print_errors_cb
     * Exists only if struct_version >= 3
     */
    // 回调中的自定义参数
    void* ssl_error_context;

} MQTTAsync_SSLOptions;
```

### 仅加密不认证

```c
int rc = 0;
MQTTAsync client;
MQTTAsync_connectOptions conn_opts = MQTTAsync_connectOptions_initializer;
MQTTAsync_SSLOptions ssl_opts = MQTTAsync_SSLOptions_initializer;

char* host = "ssl://127.0.0.1:8883";
char* client_id = "aaa";
MQTTAsync_create(&client, host, client_id, MQTTCLIENT_PERSISTENCE_NONE, NULL);

// 不认证服务端，仅建立SSL连接，使用服务端证书进行加密
ssl_opts.enableServerCertAuth = 0;

conn_opts.ssl = &ssl_opts;
if ((rc = MQTTAsync_connect(client, &conn_opts)) != MQTTCLIENT_SUCCESS)
{
    printf("Failed to connect, return code %d\n", rc);
    }
```

### 单项认证+加密

```c
int rc = 0;
MQTTAsync client;
MQTTAsync_connectOptions conn_opts = MQTTAsync_connectOptions_initializer;
MQTTAsync_SSLOptions ssl_opts = MQTTAsync_SSLOptions_initializer;

char* host = "ssl://127.0.0.1:8883";
char* client_id = "aaa";
MQTTAsync_create(&client, host, client_id, MQTTCLIENT_PERSISTENCE_NONE, NULL);

// 服务端认证，认证通过之后使用服务端证书进行单向加密
ssl_opts.enableServerCertAuth = 1;
ssl_opts.trustStore = "/tmp/ca.pem";

conn_opts.ssl = &ssl_opts;
if ((rc = MQTTAsync_connect(client, &conn_opts)) != MQTTCLIENT_SUCCESS)
{
    printf("Failed to connect, return code %d\n", rc);
    }
```

### 双向认证+加密

```c
int rc = 0;
MQTTAsync client;
MQTTAsync_connectOptions conn_opts = MQTTAsync_connectOptions_initializer;
MQTTAsync_SSLOptions ssl_opts = MQTTAsync_SSLOptions_initializer;

char* host = "ssl://127.0.0.1:8883";
char* client_id = "aaa";
MQTTAsync_create(&client, host, client_id, MQTTCLIENT_PERSISTENCE_NONE, NULL);

// 服务端认证
ssl_opts.enableServerCertAuth = 1;
ssl_opts.trustStore = "/tmp/ca.pem";
// 配置客户端证书与私钥，客户端认证
ssl_opts.privateKey = "/tmp/client.key";
ssl_opts.keyStore = "/tmp/client.crt";
ssl_opts.sslVersion = MQTT_SSL_VERSION_DEFAULT;
// 认证通过之后分别使用服务端与客户端证书进行双向加密通信

conn_opts.ssl = &ssl_opts;
if ((rc = MQTTAsync_connect(client, &conn_opts)) != MQTTCLIENT_SUCCESS)
{
    printf("Failed to connect, return code %d\n", rc);
}
```

## 引用

[Paho Asynchronous MQTT C Client Library: Subscription example (eclipse.dev)](https://eclipse.dev/paho/files/mqttdoc/MQTTAsync/html/subscribe.html)