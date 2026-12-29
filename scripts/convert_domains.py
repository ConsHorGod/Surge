#!/usr/bin/env python3

import sys
import time
import urllib.request
from pathlib import Path

# ==========================================
# ConsHorGod Surge TXT Rule Converter
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "RULESET"

USER_AGENT = "ConsHorGod-Surge-TXT-Converter/2.0"
TIMEOUT = 180
RETRIES = 3

SOURCES = {
    "iOS_PUSH.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_PUSH.list",
        "minimum": 1,
    },
    "iOS_OTA.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_OTA.list",
        "minimum": 1,
    },
    "Apple_All.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Apple/Apple_All.list",
        "minimum": 1,
    },
    "ChinaMax_All.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/ChinaMax/ChinaMax_All.list",
        "minimum": 1,
    },
    "MY_DIRECT.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_DIRECT.list",
        "minimum": 1,
    },
    "MY_PROXY.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_PROXY.list",
        "minimum": 1,
    },
    "AI.txt": {
        "url": "https://yfamilys.com/rule/ai.list",
        "minimum": 1,
    },
    "Telegram.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Telegram/Telegram.list",
        "minimum": 1,
    },
    "TikTok.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/TikTok/TikTok.list",
        "minimum": 1,
    },
    "Global_All.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Global/Global_All.list",
        "minimum": 1,
    },
}


def download_source(url):
    last_error = None

    for attempt in range(1, RETRIES + 1):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Cache-Control": "no-cache",
                    "Accept": "text/plain,*/*",
                },
            )

            with urllib.request.urlopen(
                request,
                timeout=TIMEOUT,
            ) as response:

                if response.status != 200:
                    raise RuntimeError(
                        f"HTTP 状态码异常：{response.status}"
                    )

                raw_data = response.read()

            content = raw_data.decode("utf-8-sig")

            if not content.strip():
                raise RuntimeError("下载内容为空")

            return content

        except Exception as error:
            last_error = error

            print(
                f"下载失败：第 {attempt}/{RETRIES} 次，"
                f"{error}"
            )

            if attempt < RETRIES:
                time.sleep(attempt * 5)

    raise RuntimeError(
        f"下载最终失败：{url}\n原因：{last_error}"
    )


def convert_to_txt(raw_content):
    """
    转换原则：
    1. 保留原始规则类型。
    2. 保留 IP、域名、进程名、用户代理等规则。
    3. 保留 no-resolve、策略参数及 OR 组合规则。
    4. 保留注释。
    5. 统一 UTF-8 和换行符。
    6. 不提取域名、不修改规则、不合并规则、不删除重复规则。
    """

    raw_content = raw_content.replace("\r\n", "\n")
    raw_content = raw_content.replace("\r", "\n")

    output_lines = []

    for original_line in raw_content.split("\n"):
        line = original_line.strip()

        if not line:
            continue

        output_lines.append(line)

    if not output_lines:
        raise RuntimeError("转换后没有任何内容")

    return "\n".join(output_lines) + "\n"


def count_rules(content):
    count = 0

    for line in content.splitlines():
        line = line.strip()

        if not line:
            continue

        if line.startswith(("#", "//", ";")):
            continue

        count += 1

    return count


def validate_content(filename, content, minimum):
    stripped = content.lstrip().lower()

    # 防止把网站错误页面保存成规则文件
    if (
        stripped.startswith("<!doctype html")
        or stripped.startswith("<html")
        or stripped.startswith("<head")
    ):
        raise RuntimeError(
            f"{filename} 下载到的是 HTML 页面，不是规则文件"
        )

    rule_count = count_rules(content)

    if rule_count < minimum:
        raise RuntimeError(
            f"{filename} 规则数量异常：{rule_count}"
        )

    return rule_count


def main():
    print("=" * 65)
    print("ConsHorGod Surge TXT Rule Converter")
    print("=" * 65)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = {}

    # 第一阶段：下载全部来源并完成检查
    print("\n第一阶段：下载及检查全部规则")

    for filename, config in SOURCES.items():
        print("\n" + "-" * 60)
        print(f"来源文件：{filename}")
        print(f"下载地址：{config['url']}")

        raw_content = download_source(config["url"])

        txt_content = convert_to_txt(raw_content)

        rule_count = validate_content(
            filename,
            txt_content,
            config["minimum"],
        )

        results[filename] = {
            "content": txt_content,
            "rules": rule_count,
            "bytes": len(txt_content.encode("utf-8")),
        }

        print(f"规则数量：{rule_count}")
        print(f"文件大小：{results[filename]['bytes']} bytes")
        print("检查结果：通过")

    # 第二阶段：所有来源通过检查后，才写入临时文件
    print("\n" + "=" * 65)
    print("第二阶段：生成 TXT 文件")
    print("=" * 65)

    temporary_files = []

    try:
        for filename, result in results.items():
            output_file = OUTPUT_DIR / filename
            temp_file = OUTPUT_DIR / (filename + ".tmp")

            temp_file.write_text(
                result["content"],
                encoding="utf-8",
                newline="\n",
            )

            temporary_files.append(
                (temp_file, output_file)
            )

        # 第三阶段：替换正式文件
        print("\n第三阶段：更新正式文件")

        for temp_file, output_file in temporary_files:
            temp_file.replace(output_file)

            print(f"已更新：RULESET/{output_file.name}")

    except Exception:
        for temp_file, _ in temporary_files:
            if temp_file.exists():
                temp_file.unlink()

        raise

    # 最终统计
    print("\n" + "=" * 65)
    print("全部转换完成")
    print("=" * 65)

    total_rules = 0

    for filename, result in results.items():
        total_rules += result["rules"]

        print(
            f"{filename:<20} "
            f"{result['rules']:>8} 条"
        )

    print("-" * 65)
    print(f"规则总数：{total_rules}")
    print(f"输出目录：{OUTPUT_DIR}")
    print("编码格式：UTF-8")
    print("文件格式：纯文本 TXT")
    print("=" * 65)


if __name__ == "__main__":
    try:
        main()

    except Exception as error:
        print("\n转换失败：", file=sys.stderr)
        print(str(error), file=sys.stderr)
        sys.exit(1)
