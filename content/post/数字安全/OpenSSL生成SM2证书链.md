---
title: OpenSSL生成SM2证书链
date: 2024-04-12T14:26:50+08:00
categories:
  - 数字安全
tags:
  - openssl
  - SM2
  - SM3
  - SM4
  - 国密
  - TLS
  - 证书
  - 认证
  - CA
series: 
series_weight: 0
description: 使用openssl工具并采用国密SM2算法生成证书链，包括根证书CA、二级CA、三级CA、服务端证书server.crt以及客户端证书client.crt。
draft: true
toc: true
mathjax: false
hiddenFromHomePage: false
---
本文使用openssl工具生成国密算法SM2的三级CA证书，组成证书链，并使用证书链签名客户端证书和服务端证书。

可以通过证书链对生成的客户端和服务端证书进行校验。
<!--more-->

## OpenSSL配置

openssl.cnf配置文件节选内容如下：

```C
####################################################################
[ ca ]
default_ca      = CA_default            # The default ca section

####################################################################
[ CA_default ]
# 默认CA配置

dir             = /home/blduan/CA               # Where everything is kept 存放CA相关信息的总目录
certs           = $dir/certs                    # Where the issued certs are kept 颁发证书存放目录
crl_dir         = $dir/crl                      # Where the issued crl are kept 证书吊销列表目录
database        = $dir/index.txt                # database index file. 所有用户颁发证书的索引数据库，证书编号
#unique_subject = no                            # Set to 'no' to allow creation of several certs with same subject.
new_certs_dir   = $dir/newcerts             # default place for new certs. 新颁发证书存储目录
certificate     = $dir/rootca.pem               # The CA certificate CA的自签名证书
serial          = $dir/serial                   # The current serial number 每个证书的编号 序列号存放的将要颁发的证书的编号  需要赋予初始值
crlnumber       = $dir/crlnumber                # the current crl number 证书吊销列表的编号
                                        # must be commented out to leave a V1 CRL
crl             = $dir/crl.pem                      # The current CRL 证书吊销列表文件
private_key     = $dir/private/rootkey.pem  # The private key CA私钥
RANDFILE        = $dir/private/.rand        # private random number file

x509_extensions = usr_cert                      # The extensions to add to the cert

# Comment out the following two lines for the "traditional"
# (and highly broken) format.
name_opt        = ca_default                    # Subject Name options
cert_opt        = ca_default                    # Certificate field options

# Extension copying option: use with caution.
# copy_extensions = copy

# Extensions to add to a CRL. Note: Netscape communicator chokes on V2 CRLs
# so this is commented out by default to leave a V1 CRL.
# crlnumber must also be commented out to leave a V1 CRL.
# crl_extensions        = crl_ext

default_days    = 365                   # how long to certify for
default_crl_days= 30                    # how long before next CRL
default_md      = default                   # use public key default MD
preserve        = no                        # keep passed DN ordering

# A few difference way of specifying how similar the request should look
# For type CA, the listed attributes must be the same, and the optional
# and supplied fields are just that :-)
policy          = policy_anything

# For the CA policy 证书的匹配策略
[ policy_match ]
countryName                     = match     # 国家
stateOrProvinceName     = match     # 省份
organizationName        = match     # 组织
organizationalUnitName  = optional  # 部门
commonName                      = supplied  # 通用名
emailAddress                = optional  # 邮箱可选

# For the 'anything' policy
# At this point in time, you must list all acceptable 'object'
# types.
[ policy_anything ]
countryName                     = optional
stateOrProvinceName         = optional
localityName                = optional
organizationName            = optional
organizationalUnitName  = optional
commonName                      = supplied
emailAddress            = optional
```

## RootCA

```bash
~$ mkdir -p ~/CA/{cert,crl,newcerts,private} ~/SecondCA ~/ThirdCA ~/Server ~/Client
~/CA$ touch index.txt
~/CA$ echo 01 > serial
# 生成根证书SM2私钥
~/CA$ openssl ecparam -genkey -name SM2 -param_enc explicit -outform pem -out private/rootkey.pem
~/CA$ tree
.
├── cert
├── crl
├── index.txt
├── newcerts
├── private
│   └── rootkey.pem
└── serial

4 directories, 3 files
# 使用SM2私钥生成根证书
~/CA$ openssl req -sha512 -new -x509 -key private/rootkey.pem -out rootca.pem -days 3560
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:SH
Locality Name (eg, city) []:XA
Organization Name (eg, company) [Internet Widgits Pty Ltd]:demo
Organizational Unit Name (eg, section) []:demo
Common Name (e.g. server FQDN or YOUR name) []:rootca
Email Address []:rootca@test.com
# 将pem证书转为crt
~/CA$ openssl x509 -in rootca.pem -out rootca.crt
~/CA$ tree
.
├── cert
├── crl
├── index.txt
├── newcerts
├── private
│   └── rootkey.pem
├── rootca.crt
├── rootca.csr
├── rootca.pem
└── serial

4 directories, 6 files
# rootkey.pem是私钥，rootca.pem、rootca.crt是根CA证书
~/CA$ openssl x509 -in rootca.crt -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            6e:af:ea:86:d9:da:de:9c:7f:ea:79:76:e4:2e:1b:ee:14:37:7e:fa
        Signature Algorithm: ecdsa-with-SHA512
        Issuer: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = rootca, emailAddress = rootca@test.com
        Validity
            Not Before: Apr 12 10:01:14 2024 GMT
            Not After : Jan 10 10:01:14 2034 GMT
        Subject: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = rootca, emailAddress = rootca@test.com
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:b5:95:d7:38:76:fc:50:26:bb:ed:c3:22:a1:85:
                    78:fc:08:ba:b8:4e:28:75:a2:8c:c2:bb:b4:bc:6e:
                    56:0c:a7:f5:30:9d:bd:10:68:84:5c:4c:db:13:c1:
                    46:d3:13:a9:70:54:6f:2a:e8:f6:a9:1c:70:2d:d9:
                    1b:22:5a:c4:9e
                Field Type: prime-field
                Prime:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:ff
                A:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:fc
                B:
                    28:e9:fa:9e:9d:9f:5e:34:4d:5a:9e:4b:cf:65:09:
                    a7:f3:97:89:f5:15:ab:8f:92:dd:bc:bd:41:4d:94:
                    0e:93
                Generator (uncompressed):
                    04:32:c4:ae:2c:1f:19:81:19:5f:99:04:46:6a:39:
                    c9:94:8f:e3:0b:bf:f2:66:0b:e1:71:5a:45:89:33:
                    4c:74:c7:bc:37:36:a2:f4:f6:77:9c:59:bd:ce:e3:
                    6b:69:21:53:d0:a9:87:7c:c6:2a:47:40:02:df:32:
                    e5:21:39:f0:a0
                Order:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:72:03:df:6b:21:c6:05:2b:53:bb:f4:09:39:
                    d5:41:23
                Cofactor:  1 (0x1)
        X509v3 extensions:
            X509v3 Subject Key Identifier:
                B9:B1:5E:B2:3B:36:67:EC:AC:B9:70:A6:72:EE:2F:DF:CB:94:74:A2
            X509v3 Authority Key Identifier:
                keyid:B9:B1:5E:B2:3B:36:67:EC:AC:B9:70:A6:72:EE:2F:DF:CB:94:74:A2

            X509v3 Basic Constraints: critical
                CA:TRUE
    Signature Algorithm: ecdsa-with-SHA512
         30:45:02:20:60:b1:c4:ce:f7:11:6b:02:6a:b1:d4:26:fe:f7:
         d6:17:95:64:2d:2c:d0:d6:10:74:5d:8c:ed:35:e5:8a:d8:66:
         02:21:00:db:18:fe:4e:a7:8b:32:69:ab:ee:02:0b:48:51:c7:
         f5:4f:da:45:45:8b:dd:0d:f6:6a:a8:12:00:2d:11:60:a5
```

## 二级CA

### 生成二级CA证书SM2私钥

```bash
~/SecondCA$ openssl ecparam -genkey -name SM2 -param_enc explicit -outform pem -out secondkey.pem
```

### 根据SM2私钥生成签名请求

```bash
~/SecondCA$ echo 02 >  ~/CA/serial
~/SecondCA$ openssl req -new -key secondkey.pem -out secondca.csr
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:SH
Locality Name (eg, city) []:XA
Organization Name (eg, company) [Internet Widgits Pty Ltd]:demo
Organizational Unit Name (eg, section) []:demo
Common Name (e.g. server FQDN or YOUR name) []:secondca
Email Address []:secondca@test.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
```

### 用根证书与其私钥签发二级CA

```bash
~/SecondCA$ openssl ca -extensions v3_ca -days 3650 -in secondca.csr -out secondca.pem # 这里不指定根证书的原因是openssl.cnf中已经设置
Using configuration from /usr/local/ssl/openssl.cnf
Can't open /home/blduan/CA/index.txt.attr for reading, No such file or directory
140298856036096:error:02001002:system library:fopen:No such file or directory:crypto/bio/bss_file.c:72:fopen('/home/blduan/CA/index.txt.attr','r')
140298856036096:error:2006D080:BIO routines:BIO_new_file:no such file:crypto/bio/bss_file.c:79:
Check that the request matches the signature
Signature ok
Certificate Details:
        Serial Number: 2 (0x2)
        Validity
            Not Before: Apr 12 10:04:23 2024 GMT
            Not After : Apr 10 10:04:23 2034 GMT
        Subject:
            countryName               = CN
            stateOrProvinceName       = SH
            localityName              = XA
            organizationName          = demo
            organizationalUnitName    = demo
            commonName                = secondca
            emailAddress              = secondca@test.com
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                89:BF:35:56:12:07:FF:57:E1:6E:FC:FF:8C:98:2E:A0:E2:5A:E9:1F
            X509v3 Authority Key Identifier:
                keyid:B9:B1:5E:B2:3B:36:67:EC:AC:B9:70:A6:72:EE:2F:DF:CB:94:74:A2

Certificate is to be certified until Apr 10 10:04:23 2034 GMT (3650 days)
Sign the certificate? [y/n]:y


1 out of 1 certificate requests certified, commit? [y/n]y
Write out database with 1 new entries
Data Base Updated
```

### 查看并校验二级CA证书

```bash
# 将pem证书转为crt
~/SecondCA$ openssl x509 -in secondca.pem -out secondca.crt
~/SecondCA$ tree
.
├── secondca.crt
├── secondca.csr
├── secondca.pem
└── secondkey.pem

0 directories, 4 files
~/CA$ tree
.
├── cert
├── crl
├── index.txt
├── index.txt.attr
├── index.txt.old
├── newcerts
│   └── 02.pem
├── private
│   └── rootkey.pem
├── rootca.crt
├── rootca.csr
├── rootca.pem
├── serial
└── serial.old

4 directories, 10 files

~/SecondCA$ openssl x509 -in secondca.crt -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number: 2 (0x2)
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = rootca, emailAddress = rootca@test.com
        Validity
            Not Before: Apr 12 10:32:18 2024 GMT
            Not After : Apr 10 10:32:18 2034 GMT
        Subject: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = secondca, emailAddress = secondca@test.com
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:18:b7:85:2b:41:e1:1e:3c:8e:4a:26:ef:39:80:
                    7a:5c:e4:63:b7:d4:4a:6e:79:c7:73:a3:be:36:b0:
                    ce:e6:69:a4:55:87:33:75:f9:7f:b0:5c:46:b9:bb:
                    ba:ca:06:a7:db:44:70:e6:e7:46:ab:d5:cb:19:40:
                    15:40:87:e9:02
                Field Type: prime-field
                Prime:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:ff
                A:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:fc
                B:
                    28:e9:fa:9e:9d:9f:5e:34:4d:5a:9e:4b:cf:65:09:
                    a7:f3:97:89:f5:15:ab:8f:92:dd:bc:bd:41:4d:94:
                    0e:93
                Generator (uncompressed):
                    04:32:c4:ae:2c:1f:19:81:19:5f:99:04:46:6a:39:
                    c9:94:8f:e3:0b:bf:f2:66:0b:e1:71:5a:45:89:33:
                    4c:74:c7:bc:37:36:a2:f4:f6:77:9c:59:bd:ce:e3:
                    6b:69:21:53:d0:a9:87:7c:c6:2a:47:40:02:df:32:
                    e5:21:39:f0:a0
                Order:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:72:03:df:6b:21:c6:05:2b:53:bb:f4:09:39:
                    d5:41:23
                Cofactor:  1 (0x1)
        X509v3 extensions:
            X509v3 Subject Key Identifier:
                F6:9F:82:16:2E:44:72:FA:BC:7F:B5:69:CD:5D:E1:D9:44:F4:4A:AF
            X509v3 Authority Key Identifier:
                keyid:E2:20:DD:FC:56:3A:3A:95:EF:71:85:08:B4:86:3A:4B:14:1D:2B:D0

            X509v3 Basic Constraints: critical
                CA:TRUE # 这里的标识决定该证书能否用来校验其他证书，由-extensions v3_ca指定
    Signature Algorithm: ecdsa-with-SHA256
         30:45:02:21:00:c3:14:5f:ee:f6:9e:a2:46:c6:ee:c5:cc:49:
         27:24:22:02:6d:fb:8d:fe:e3:9d:0e:df:35:7b:f5:93:8f:24:
         c5:02:20:53:f2:a7:01:dd:e2:99:fb:d9:35:4b:5c:82:46:8a:
         d3:b3:df:43:2a:8b:e4:32:5e:84:53:f5:19:f8:a8:a8:0d

# 验证2级证书
~/SecondCA$ openssl verify -verbose -CAfile ~/CA/rootca.crt secondca.pem
secondca.pem: OK
~/SecondCA$ openssl verify -verbose -CAfile ~/CA/rootca.crt secondca.crt
secondca.crt: OK
# 查看证书有效期
~/SecondCA$ openssl x509 -in secondca.crt -noout -dates
notBefore=Apr 12 09:23:54 2024 GMT
notAfter=Apr 10 09:23:54 2034 GMT
```

## 三级CA

### 生成三级CA证书SM2私钥

```bash
~/ThirdCA$ openssl ecparam -genkey -name SM2 -param_enc explicit -outform pem -out thridkey.pem
```

### 根据SM2私钥生成签名请求

```bash
~/ThirdCA$ echo 03 > ~/CA/serial
~/ThirdCA$ openssl req -new -key thridkey.pem -out thirdca.csr
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:SH
Locality Name (eg, city) []:XA
Organization Name (eg, company) [Internet Widgits Pty Ltd]:demo
Organizational Unit Name (eg, section) []:demo
Common Name (e.g. server FQDN or YOUR name) []:thirdca
Email Address []:thirdca@test.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
```

### 用根证书与其私钥签发三级CA

```bash
~/ThirdCA$ openssl ca -extensions v3_ca -days 3650 -in thirdca.csr -out thirdca.pem -cert ~/SecondCA/secondca.crt -keyfile ~/SecondCA/secondkey.pem
Using configuration from /usr/local/ssl/openssl.cnf
Check that the request matches the signature
Signature ok
Certificate Details:
        Serial Number: 3 (0x3)
        Validity
            Not Before: Apr 12 10:35:04 2024 GMT
            Not After : Apr 10 10:35:04 2034 GMT
        Subject:
            countryName               = CN
            stateOrProvinceName       = SH
            localityName              = XA
            organizationName          = demo
            organizationalUnitName    = demo
            commonName                = thirdca
            emailAddress              = thirdca@test.com
        X509v3 extensions:
            X509v3 Subject Key Identifier:
                93:79:B8:70:B3:54:AA:5E:79:10:2E:92:C5:35:B9:99:75:62:C0:62
            X509v3 Authority Key Identifier:
                keyid:F6:9F:82:16:2E:44:72:FA:BC:7F:B5:69:CD:5D:E1:D9:44:F4:4A:AF

            X509v3 Basic Constraints: critical
                CA:TRUE
Certificate is to be certified until Apr 10 10:35:04 2034 GMT (3650 days)
Sign the certificate? [y/n]:y


1 out of 1 certificate requests certified, commit? [y/n]y
Write out database with 1 new entries
Data Base Updated
```

### 查看并校验三级CA证书

```bash
# 将pem证书转为crt
~/ThirdCA$ openssl x509 -in thirdca.pem -out thirdca.crt
~/ThirdCA$ tree
.
├── thirdca.crt
├── thirdca.csr
├── thirdca.pem
└── thridkey.pem

0 directories, 4 files
# thridkey.pem是私钥，thirdca.pem、thirdca.crt是二级CA证书
~/CA$ tree
.
├── cert
├── crl
├── index.txt
├── index.txt.attr
├── index.txt.attr.old
├── index.txt.old
├── newcerts
│   ├── 02.pem
│   └── 03.pem
├── private
│   └── rootkey.pem
├── rootca.crt
├── rootca.csr
├── rootca.pem
├── serial
└── serial.old

4 directories, 12 files
~/ThirdCA$ openssl x509 -in thirdca.crt -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number: 3 (0x3)
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = secondca, emailAddress = secondca@test.com
        Validity
            Not Before: Apr 12 10:07:15 2024 GMT
            Not After : Apr 10 10:07:15 2034 GMT
        Subject: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = thirdca, emailAddress = thirdca@test.com
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:dd:40:15:d1:90:05:b7:7b:7e:c3:82:a6:ef:fe:
                    6d:c9:5c:b5:84:bb:f8:dd:e1:bd:f3:b8:aa:a1:3e:
                    db:81:00:54:47:c6:cf:60:aa:dc:57:6e:ab:b0:e7:
                    13:46:03:59:32:10:7c:94:2f:ff:cc:80:71:a4:92:
                    3a:7f:8f:fc:fe
                Field Type: prime-field
                Prime:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:ff
                A:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:fc
                B:
                    28:e9:fa:9e:9d:9f:5e:34:4d:5a:9e:4b:cf:65:09:
                    a7:f3:97:89:f5:15:ab:8f:92:dd:bc:bd:41:4d:94:
                    0e:93
                Generator (uncompressed):
                    04:32:c4:ae:2c:1f:19:81:19:5f:99:04:46:6a:39:
                    c9:94:8f:e3:0b:bf:f2:66:0b:e1:71:5a:45:89:33:
                    4c:74:c7:bc:37:36:a2:f4:f6:77:9c:59:bd:ce:e3:
                    6b:69:21:53:d0:a9:87:7c:c6:2a:47:40:02:df:32:
                    e5:21:39:f0:a0
                Order:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:72:03:df:6b:21:c6:05:2b:53:bb:f4:09:39:
                    d5:41:23
                Cofactor:  1 (0x1)
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                44:BA:F9:B8:6B:EC:F3:A0:0D:6A:15:A1:B9:E2:C0:02:FA:71:D5:39
            X509v3 Authority Key Identifier:
                keyid:89:BF:35:56:12:07:FF:57:E1:6E:FC:FF:8C:98:2E:A0:E2:5A:E9:1F

    Signature Algorithm: ecdsa-with-SHA256
         30:46:02:21:00:c7:20:30:7b:30:c0:13:35:2c:b9:dd:10:59:
         bb:02:b0:cc:89:b5:54:a7:e9:ca:e8:9d:17:45:3b:9b:f3:63:
         5a:02:21:00:ee:77:c1:1e:b1:f4:48:81:a1:56:07:01:5c:a0:
         32:2e:6c:cb:47:a3:b1:6e:95:0a:35:d4:7b:3e:1d:3e:8e:95

# 根证书与二级证书合并为证书链
~/ThirdCA$ cat ~/SecondCA/secondca.crt ~/CA/rootca.crt > ca-chain.crt
# 使用证书链验证三级证书
~/ThirdCA$ openssl verify -verbose -CAfile ca-chain.crt thirdca.crt
thirdca.crt: OK
# 查看证书有效期
~/ThirdCA$ openssl x509 -in thirdca.crt -noout -dates
notBefore=Apr 12 09:30:04 2024 GMT
notAfter=Apr 10 09:30:04 2034 GMT
```

## 服务端证书

```bash
~/Server$ openssl ecparam -genkey -name SM2 -param_enc explicit -outform pem -out server.pem
~/Server$ echo 04 > ~/CA/serial
~/Server$  openssl req -new -key server.pem -out server.csr
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:SH
Locality Name (eg, city) []:XA
Organization Name (eg, company) [Internet Widgits Pty Ltd]:demo
Organizational Unit Name (eg, section) []:demo
Common Name (e.g. server FQDN or YOUR name) []:server
Email Address []:server@test.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
~/Server$ openssl ca -days 3650 -in server.csr -out server.pem -cert ~/ThirdCA/thirdca.crt -keyfile ~/ThirdCA/t
hirdkey.pem
Using configuration from /usr/local/ssl/openssl.cnf
Check that the request matches the signature
Signature ok
Certificate Details:
        Serial Number: 4 (0x4)
        Validity
            Not Before: Apr 12 10:39:55 2024 GMT
            Not After : Apr 10 10:39:55 2034 GMT
        Subject:
            countryName               = CN
            stateOrProvinceName       = SH
            localityName              = XA
            organizationName          = demo
            organizationalUnitName    = demo
            commonName                = server
            emailAddress              = server@test.com
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                12:F3:D4:C5:F9:D6:33:D6:8A:59:4A:16:9D:58:F2:3F:EF:0F:9D:E8
            X509v3 Authority Key Identifier:
                keyid:93:79:B8:70:B3:54:AA:5E:79:10:2E:92:C5:35:B9:99:75:62:C0:62

Certificate is to be certified until Apr 10 10:39:55 2034 GMT (3650 days)
Sign the certificate? [y/n]:y


1 out of 1 certificate requests certified, commit? [y/n]y
Write out database with 1 new entries
Data Base Updated
~/Server$ openssl x509 -in server.pem -out server.crt
~/Server$ openssl x509 -noout -text -in server.crt
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number: 4 (0x4)
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = thirdca, emailAddress = thirdca@test.com
        Validity
            Not Before: Apr 12 10:39:55 2024 GMT
            Not After : Apr 10 10:39:55 2034 GMT
        Subject: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = server, emailAddress = server@test.com
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:21:af:ec:45:a6:08:a2:d3:48:41:3e:c8:15:73:
                    61:8b:ed:d2:7e:9b:d6:61:bc:51:d2:c7:3a:c2:10:
                    14:c8:69:8f:fe:af:26:29:86:01:bb:4d:4e:9a:51:
                    4e:6c:59:c2:83:db:ff:c3:2d:79:6e:96:44:90:ad:
                    40:4a:6d:b5:3d
                Field Type: prime-field
                Prime:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:ff
                A:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:fc
                B:
                    28:e9:fa:9e:9d:9f:5e:34:4d:5a:9e:4b:cf:65:09:
                    a7:f3:97:89:f5:15:ab:8f:92:dd:bc:bd:41:4d:94:
                    0e:93
                Generator (uncompressed):
                    04:32:c4:ae:2c:1f:19:81:19:5f:99:04:46:6a:39:
                    c9:94:8f:e3:0b:bf:f2:66:0b:e1:71:5a:45:89:33:
                    4c:74:c7:bc:37:36:a2:f4:f6:77:9c:59:bd:ce:e3:
                    6b:69:21:53:d0:a9:87:7c:c6:2a:47:40:02:df:32:
                    e5:21:39:f0:a0
                Order:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:72:03:df:6b:21:c6:05:2b:53:bb:f4:09:39:
                    d5:41:23
                Cofactor:  1 (0x1)
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                12:F3:D4:C5:F9:D6:33:D6:8A:59:4A:16:9D:58:F2:3F:EF:0F:9D:E8
            X509v3 Authority Key Identifier:
                keyid:93:79:B8:70:B3:54:AA:5E:79:10:2E:92:C5:35:B9:99:75:62:C0:62

    Signature Algorithm: ecdsa-with-SHA256
         30:46:02:21:00:c2:0a:9f:1e:61:76:50:3a:92:83:0c:72:09:
         ea:0b:b3:81:ee:3b:92:cf:70:ab:e7:a5:10:5d:3f:6e:03:b6:
         e3:02:21:00:e4:f4:77:74:ef:32:cc:ad:84:3c:3a:35:47:56:
         21:1d:6c:ea:a7:d3:db:9f:4f:fd:19:c1:f7:f0:4d:2e:bd:ef
~/Server$ cat ~/ThirdCA/thirdca.crt ~/SecondCA/secondca.crt ~/CA/rootca.crt > ca-chain.crt
~/Server$ openssl verify -verbose -CAfile ca-chain.crt server.crt
server.crt: OK
```

## 客户端证书

```
~/Client$ openssl ecparam -genkey -name SM2 -param_enc explicit -outform pem -out client.pem
~/Client$ echo 05 > ~/CA/serial
~/Client$ openssl req -new -key client.pem -out client.csr
You are about to be asked to enter information that will be incorporated
into your certificate request.
What you are about to enter is what is called a Distinguished Name or a DN.
There are quite a few fields but you can leave some blank
For some fields there will be a default value,
If you enter '.', the field will be left blank.
-----
Country Name (2 letter code) [AU]:CN
State or Province Name (full name) [Some-State]:SH
Locality Name (eg, city) []:XA
Organization Name (eg, company) [Internet Widgits Pty Ltd]:demo
Organizational Unit Name (eg, section) []:demo
Common Name (e.g. server FQDN or YOUR name) []:client
Email Address []:client@test.com

Please enter the following 'extra' attributes
to be sent with your certificate request
A challenge password []:
An optional company name []:
~/Client$ openssl ca -days 3650 -in client.csr -out client.pem -cert ~/ThirdCA/thirdca.crt -keyfile ~/ThirdCA/thridkey.pem
Using configuration from /usr/local/ssl/openssl.cnf
Check that the request matches the signature
Signature ok
Certificate Details:
        Serial Number: 5 (0x5)
        Validity
            Not Before: Apr 12 10:44:54 2024 GMT
            Not After : Apr 10 10:44:54 2034 GMT
        Subject:
            countryName               = CN
            stateOrProvinceName       = SH
            localityName              = XA
            organizationName          = demo
            organizationalUnitName    = demo
            commonName                = client
            emailAddress              = client@test.com
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                51:BC:6D:15:11:E1:A9:12:94:D4:2E:89:D0:4E:19:56:F6:DC:E6:0A
            X509v3 Authority Key Identifier:
                keyid:93:79:B8:70:B3:54:AA:5E:79:10:2E:92:C5:35:B9:99:75:62:C0:62

Certificate is to be certified until Apr 10 10:44:54 2034 GMT (3650 days)
Sign the certificate? [y/n]:y


1 out of 1 certificate requests certified, commit? [y/n]y
Write out database with 1 new entries
Data Base Updated
~/Client$ openssl x509 -in client.pem -out client.crt
~/Client$ openssl x509 -noout -text -in client.crt
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number: 5 (0x5)
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = thirdca, emailAddress = thirdca@test.com
        Validity
            Not Before: Apr 12 10:44:54 2024 GMT
            Not After : Apr 10 10:44:54 2034 GMT
        Subject: C = CN, ST = SH, L = XA, O = demo, OU = demo, CN = client, emailAddress = client@test.com
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:01:56:b7:87:cb:14:a7:7e:71:8b:e8:ef:11:e5:
                    d4:86:9c:b4:e3:b5:6e:ff:c0:0b:49:94:61:e6:89:
                    f6:4a:c6:bf:dd:fc:2a:10:0d:09:a6:d9:fb:7e:ab:
                    3b:7e:74:c8:d1:4a:e7:4c:7b:33:b0:c1:39:d3:4e:
                    9a:14:0a:5a:bb
                Field Type: prime-field
                Prime:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:ff
                A:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:ff:ff:ff:ff:00:00:00:00:ff:ff:ff:ff:ff:
                    ff:ff:fc
                B:
                    28:e9:fa:9e:9d:9f:5e:34:4d:5a:9e:4b:cf:65:09:
                    a7:f3:97:89:f5:15:ab:8f:92:dd:bc:bd:41:4d:94:
                    0e:93
                Generator (uncompressed):
                    04:32:c4:ae:2c:1f:19:81:19:5f:99:04:46:6a:39:
                    c9:94:8f:e3:0b:bf:f2:66:0b:e1:71:5a:45:89:33:
                    4c:74:c7:bc:37:36:a2:f4:f6:77:9c:59:bd:ce:e3:
                    6b:69:21:53:d0:a9:87:7c:c6:2a:47:40:02:df:32:
                    e5:21:39:f0:a0
                Order:
                    00:ff:ff:ff:fe:ff:ff:ff:ff:ff:ff:ff:ff:ff:ff:
                    ff:ff:72:03:df:6b:21:c6:05:2b:53:bb:f4:09:39:
                    d5:41:23
                Cofactor:  1 (0x1)
        X509v3 extensions:
            X509v3 Basic Constraints:
                CA:FALSE
            Netscape Comment:
                OpenSSL Generated Certificate
            X509v3 Subject Key Identifier:
                51:BC:6D:15:11:E1:A9:12:94:D4:2E:89:D0:4E:19:56:F6:DC:E6:0A
            X509v3 Authority Key Identifier:
                keyid:93:79:B8:70:B3:54:AA:5E:79:10:2E:92:C5:35:B9:99:75:62:C0:62

    Signature Algorithm: ecdsa-with-SHA256
         30:45:02:21:00:cb:01:6e:b8:f8:51:aa:9f:50:1d:4a:2e:9b:
         92:8a:68:cc:8f:7a:a6:aa:f0:7c:71:4c:ea:fd:b7:db:03:57:
         00:02:20:51:40:e9:e3:a2:74:4f:9c:d7:db:41:04:bc:86:dd:
         ca:e3:f5:6d:e9:19:4d:9a:d5:57:b9:3b:ee:bf:f6:62:b6
~/Client$ cat ~/ThirdCA/thirdca.crt ~/SecondCA/secondca.crt ~/CA/rootca.crt > ca-chain.crt
~/Client$ openssl verify -verbose -CAfile ca-chain.crt client.crt
client.crt: OK
```