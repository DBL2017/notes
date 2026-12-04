#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "Usage: $0 <existing-site-directory>" >&2
    exit 2
fi

directory=$1
if [[ ! -d "$directory" ]]; then
    echo "Site directory does not exist: $directory" >&2
    exit 2
fi

for command_name in find file cwebp; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "$command_name not found in PATH" >&2
        exit 1
    fi
done

# NUL 分隔可安全处理带空格或特殊字符的图片文件名。
find "$directory" -type f -iname '*.png' -print0 | {
    converted=0
    reused=0

    while IFS= read -r -d '' png_path; do
        webp_path="${png_path%.*}.webp"
        source_type=$(file --brief --mime-type -- "$png_path")

        if [[ "$source_type" == "image/png" ]]; then
            # 删除旧产物，确保有效 PNG 每次都重新编码。
            rm -f -- "$webp_path"
            if ! cwebp -quiet -q 80 "$png_path" -o "$webp_path"; then
                rm -f -- "$webp_path"
                echo "cwebp failed for $png_path" >&2
                exit 1
            fi
            if [[ ! -s "$webp_path" ]]; then
                echo "cwebp did not create an output: $webp_path" >&2
                exit 1
            fi
            # 仅在 cwebp 成功并生成输出后删除原图；失败时整个部署步骤会退出。
            rm -- "$png_path"
            converted=$((converted + 1))
        elif [[ -f "$webp_path" ]] \
            && [[ "$(file --brief --mime-type -- "$webp_path")" == "image/webp" ]]; then
            # 某些 .png 扩展名文件实际是 BMP；有有效同名 WebP 时直接复用。
            printf 'Reusing existing WebP for mislabeled source: %s\n' "$png_path"
            rm -- "$png_path"
            reused=$((reused + 1))
        else
            printf 'Cannot convert %s: expected image/png, found %s; no valid matching WebP exists\n' \
                "$png_path" "$source_type" >&2
            exit 1
        fi
    done

    printf 'Converted %d PNG files to WebP; reused %d existing WebP files.\n' \
        "$converted" "$reused"
}
