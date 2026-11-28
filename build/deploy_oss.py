#!/usr/bin/env python3
"""Publish a built site directory to Alibaba Cloud OSS."""

# 解析目录参数，以便脚本既能发布默认目录也能发布指定目录。
import argparse  # 提供命令行参数解析。
# 根据文件扩展名推断上传对象应使用的 Content-Type。
import mimetypes  # 提供标准 MIME 类型映射。
# 读取 OSS endpoint、Bucket 名称和访问凭据。
import os  # 提供环境变量读取接口。
# 遍历本地网站构建产物并生成 OSS 对象键。
from pathlib import Path  # 提供跨平台的路径操作。
# 将配置或文件错误写入标准错误输出。
import sys  # 提供标准错误流和进程退出接口。

# 为上传的网站对象设置与本地部署脚本相同的长期缓存策略。
CACHE_CONTROL = "max-age=315360000000"
# OSS 单次批量删除最多处理 1000 个对象。
DELETE_BATCH_SIZE = 1000


# 从环境变量读取必填配置，缺少时立即给出明确错误。
def _required_env(name):
    # 取出指定名称的环境变量；未设置或为空字符串都视为缺失。
    value = os.environ.get(name)
    # 缺少必填值时终止部署，避免连接错误目标或使用不完整凭据。
    if not value:
        # 报出缺少的变量名称，便于在 Actions 日志中定位配置问题。
        raise RuntimeError("{} must be set".format(name))
    # 返回校验通过的环境变量值。
    return value


# 将本地构建目录同步到指定 OSS Bucket。
def sync_directory(bucket, source_dir, object_iterator):
    """Upload local files, then remove OSS objects absent from the source."""
    # 统一将输入路径转换为 Path，便于检查和遍历。
    source_dir = Path(source_dir)
    # 源目录不存在时停止，防止因路径错误误删远端对象。
    if not source_dir.is_dir():
        # 报出实际检查的目录路径。
        raise RuntimeError("Site directory does not exist: {}".format(source_dir))

    # 递归收集并排序目录中的文件，确保处理顺序稳定。
    files = sorted(path for path in source_dir.rglob("*") if path.is_file())
    # 空目录不应被当作有效站点发布，以免清空 Bucket 内容。
    if not files:
        # 明确提示源目录为空并停止后续上传和删除。
        raise RuntimeError("Site directory contains no files: {}".format(source_dir))

    # 保存本次构建中的 OSS 对象键，用于稍后识别远端过期对象。
    local_keys = set()
    # 逐个处理本地网站文件。
    for path in files:
        # 使用相对路径作为 OSS 对象键，并统一使用正斜杠分隔目录。
        key = path.relative_to(source_dir).as_posix()
        # 记录当前对象键，确保清理阶段不会删除本次产物。
        local_keys.add(key)
        # 根据文件扩展名推断 MIME 类型，未知类型使用通用二进制类型。
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        # 将本地文件上传为对应的 OSS 对象。
        bucket.put_object_from_file(
            # 使用相对路径作为远端对象键。
            key,
            # 传入待上传文件的本地路径。
            str(path),
            # 在对象元数据中设置缓存时长和正确的内容类型。
            headers={
                # 使用长期缓存策略，减少网站访客重复下载产生的流量。
                "Cache-Control": CACHE_CONTROL,
                # 让浏览器和 OSS 按文件类型处理上传对象。
                "Content-Type": content_type,
            },
        )
        # 在日志中记录已成功上传的对象键。
        print("Uploaded {}".format(key))

    # 找出 OSS 中存在但本地构建产物中不存在的对象，并按键排序。
    stale_keys = sorted(
        # 遍历 Bucket 对象，仅保留不属于本次站点构建的对象键。
        obj.key for obj in object_iterator(bucket) if obj.key not in local_keys
    )
    # 按 OSS 批量删除接口允许的最大数量分组清理过期对象。
    for offset in range(0, len(stale_keys), DELETE_BATCH_SIZE):
        # 取出当前批次需要删除的对象键。
        batch = stale_keys[offset : offset + DELETE_BATCH_SIZE]
        # 从 Bucket 中删除当前批次的过期对象。
        bucket.batch_delete_objects(batch)
        # 记录本次成功提交删除的对象数量。
        print("Deleted {} stale OSS objects".format(len(batch)))


# 解析命令行参数并执行 OSS 发布。
def main():
    # 创建命令行参数解析器，并以模块说明作为帮助信息。
    parser = argparse.ArgumentParser(description=__doc__)
    # 允许调用者指定网站目录，默认使用 Hugo 的 public 输出目录。
    parser.add_argument("--directory", default="public")
    # 解析命令行参数。
    arguments = parser.parse_args()

    # 延迟导入 OSS SDK，使同步逻辑单元测试不依赖真实 SDK。
    try:
        # 导入阿里云 OSS Python SDK。
        import oss2
    # 将依赖缺失转换成对部署者更明确的错误提示。
    except ImportError as error:
        # 说明安装依赖的方式，并保留原始导入异常作为上下文。
        raise RuntimeError(
            "Install the oss2 package before deploying the site"
        ) from error

    # 读取 OSS 服务 endpoint。
    endpoint = _required_env("OSS_ENDPOINT")
    # 读取目标 OSS Bucket 名称。
    bucket_name = _required_env("OSS_BUCKET")
    # 读取用于 OSS 身份验证的 AccessKey ID。
    access_key_id = _required_env("OSS_ACCESS_KEY_ID")
    # 读取用于 OSS 身份验证的 AccessKey Secret。
    access_key_secret = _required_env("OSS_ACCESS_KEY_SECRET")

    # 使用环境变量中的访问凭据、endpoint 和 Bucket 创建 OSS 客户端。
    bucket = oss2.Bucket(
        # 构造 OSS 静态访问凭据。
        oss2.Auth(access_key_id, access_key_secret), endpoint, bucket_name
    )
    # 将目录同步函数连接到 SDK 的对象遍历器并执行发布。
    sync_directory(bucket, arguments.directory, oss2.ObjectIterator)


# 仅在脚本被直接执行时运行命令行入口。
if __name__ == "__main__":
    # 捕获可预期的配置、文件和参数错误并以清晰信息退出。
    try:
        # 运行命令行主流程。
        main()
    # 将错误信息写到标准错误，供 GitHub Actions 标记任务失败。
    except (OSError, RuntimeError, ValueError) as error:
        # 输出异常详情，避免失败原因被静默忽略。
        print(str(error), file=sys.stderr)
        # 使用非零退出码明确表示部署失败。
        sys.exit(1)
