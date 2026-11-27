#!/usr/bin/env python3
"""检查网站证书是否即将到期，并在需要时将新证书部署到阿里云 OSS。"""

import argparse
import datetime
import os
import re
import ssl
import subprocess
import sys
import time


# 证书剩余有效期不超过 30 天时，开始更新。
RENEWAL_THRESHOLD_DAYS = 30


def _run_openssl_x509(arguments, certificate):
    """把证书交给 OpenSSL 处理，并返回它输出的文字结果。"""
    result = subprocess.run(
        ["openssl", "x509"] + arguments,
        input=certificate,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def certificate_expiry(certificate):
    """从证书中读取到期时间，并转换成带时区的 UTC 时间。"""
    output = _run_openssl_x509(["-noout", "-enddate"], certificate)
    _, date_text = output.split("=", 1)
    timestamp = ssl.cert_time_to_seconds(date_text)
    return datetime.datetime.fromtimestamp(timestamp, datetime.timezone.utc)


def fetch_live_certificate(domain):
    """连接域名的 HTTPS 443 端口，取回网站当前实际提供的证书。"""
    result = subprocess.run(
        [
            "openssl",
            "s_client",
            "-connect",
            "{}:443".format(domain),
            "-servername",
            domain,
            "-showcerts",
        ],
        input="",
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    # TLS 连接输出里可能包含其他信息；只提取 PEM 格式的证书正文。
    match = re.search(
        r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----",
        result.stdout,
        re.DOTALL,
    )
    if match is None:
        raise RuntimeError(
            "Could not retrieve a TLS certificate from {}:443".format(domain)
        )
    return match.group(0) + "\n"


def renewal_required(expiry, now=None):
    """判断证书是否已到期，或是否会在更新阈值内到期。"""
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    return expiry <= now + datetime.timedelta(days=RENEWAL_THRESHOLD_DAYS)


def check_certificate(domain):
    """检查线上证书，并把是否需要更新的结果交给工作流。"""
    certificate = fetch_live_certificate(domain)
    expiry = certificate_expiry(certificate)
    due = renewal_required(expiry)
    remaining = expiry - datetime.datetime.now(datetime.timezone.utc)
    print(
        "Certificate for {} expires at {} ({} days remaining); renewal required: {}".format(
            domain, expiry.isoformat(), remaining.days, str(due).lower()
        )
    )
    # GitHub Actions 会提供 GITHUB_OUTPUT 文件，用它把结果传给后续步骤；
    # 本地运行时则直接打印结果，方便查看。
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as output:
            output.write("renewal_required={}\n".format(str(due).lower()))
    else:
        print("renewal_required={}".format(str(due).lower()))


def _required_env(name):
    """读取必需的环境变量；缺少时立即报错，避免用不完整配置继续操作。"""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError("{} must be set".format(name))
    return value


def install_certificate(domain, certificate_path, private_key_path):
    """验证新证书，将它上传到 OSS，并确认网站已经切换到新证书。"""
    # 读取前一步生成的证书和私钥文件。
    with open(certificate_path, "r", encoding="utf-8") as certificate_file:
        certificate = certificate_file.read()
    with open(private_key_path, "r", encoding="utf-8") as private_key_file:
        private_key = private_key_file.read()

    # 先确认这张证书确实适用于目标域名；不匹配就不继续部署。
    subprocess.run(
        ["openssl", "x509", "-noout", "-checkhost", domain],
        input=certificate,
        capture_output=True,
        text=True,
        check=True,
    )
    # 记下新证书的到期时间，稍后用它判断线上是否已经换成这张证书。
    expected_expiry = certificate_expiry(certificate)

    # oss2 是阿里云 OSS 的 Python SDK，只在部署时需要。
    try:
        import oss2
    except ImportError as error:
        raise RuntimeError("Install the oss2 package before deploying the certificate") from error

    # 从环境变量读取 OSS 连接信息和密钥，不把敏感凭据写在脚本里。
    endpoint = _required_env("OSS_ENDPOINT")
    bucket_name = _required_env("OSS_BUCKET")
    access_key_id = _required_env("OSS_ACCESS_KEY_ID")
    access_key_secret = _required_env("OSS_ACCESS_KEY_SECRET")

    bucket = oss2.Bucket(
        oss2.Auth(access_key_id, access_key_secret), endpoint, bucket_name
    )
    # 查询这个存储空间的自定义域名绑定信息，找到目标域名对应的配置。
    cname_result = bucket.list_bucket_cname()
    cname = next(
        (item for item in cname_result.cname if item.domain == domain),
        None,
    )
    if cname is None:
        raise RuntimeError(
            "Domain {} is not bound to bucket {}".format(domain, bucket_name)
        )
    certificate_info = cname.certificate
    # OSS 更新证书时需要旧证书 ID，以便明确替换正确的证书。
    previous_cert_id = (
        certificate_info.cert_id if certificate_info is not None else None
    )
    if not previous_cert_id:
        raise RuntimeError(
            "OSS did not return the existing certificate ID for {}; "
            "cannot safely replace its certificate".format(domain)
        )

    # 组装上传请求：提供新证书和私钥，并指定旧证书 ID；
    # 不要求 OSS 删除旧证书，避免意外清理其他证书。
    new_certificate = oss2.models.CertInfo(
        certificate=certificate,
        private_key=private_key,
        previous_cert_id=previous_cert_id,
        force=True,
        delete_certificate=False,
    )
    # 把新证书绑定到该域名。
    bucket.put_bucket_cname(
        oss2.models.PutBucketCnameRequest(domain, new_certificate)
    )
    print("Uploaded the renewed certificate to OSS for {}".format(domain))

    # OSS 接收请求后，线上切换可能需要一点时间。每隔 10 秒检查一次，
    # 最多检查 6 次；通过比较到期时间确认网站已开始提供新证书。
    for attempt in range(6):
        live_expiry = certificate_expiry(fetch_live_certificate(domain))
        if abs((live_expiry - expected_expiry).total_seconds()) <= 60:
            print("Verified the renewed certificate is served for {}".format(domain))
            return
        if attempt < 5:
            time.sleep(10)

    # 上传成功不代表线上已完成切换；超时仍未看到新证书时明确报错。
    raise RuntimeError(
        "OSS accepted the certificate, but {} is not serving it yet".format(domain)
    )


def main():
    """解析命令行参数，并分派到「检查」或「部署」流程。"""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    # check 只检查当前线上证书，不会修改任何配置。
    check_parser = subparsers.add_parser("check")
    check_parser.add_argument(
        "--domain", default=os.environ.get("OSS_CERT_DOMAIN", "blduan.top")
    )

    # install 部署新证书；证书和私钥文件路径必须由调用者提供。
    install_parser = subparsers.add_parser("install")
    install_parser.add_argument(
        "--domain", default=os.environ.get("OSS_CERT_DOMAIN", "blduan.top")
    )
    install_parser.add_argument("--certificate", required=True)
    install_parser.add_argument("--private-key", required=True)

    arguments = parser.parse_args()
    # 根据子命令选择对应流程。
    if arguments.command == "check":
        check_certificate(arguments.domain)
    else:
        install_certificate(
            arguments.domain, arguments.certificate, arguments.private_key
        )


if __name__ == "__main__":
    # 统一以易读的错误信息结束失败流程，并返回非零状态，
    # 让 GitHub Actions 将本次工作流标记为失败。
    try:
        main()
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
