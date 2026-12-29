
#!/usr/bin/env python3

import ipaddress
import re
import sys
import urllib.request
from pathlib import Path

# ==================================================
# 基础设置
# ==================================================

OUTPUT_DIR = Path("RULESET")

USER_AGENT = "ConsHorGod-Surge-Domain-Updater/1.0"

SOURCES = {
    "ChinaMax_Domain.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/ChinaMax/ChinaMax_Domain.list",
        "min_domains": 10000,
    },
    "Global_Domain.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Global/Global_Domain.list",
        "min_domains": 10000,
    },
    "Apple_All.txt": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Apple/Apple_All.list",
        "min_domains": 100,
    },
    "MY_DIRECT.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_DIRECT.list",
        "min_domains": 1,
    },
    "MY_PROXY.txt": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_PROXY.list",
        "min_domains": 1,
    },
}

# ==================================================
# 域名验证
# ==================================================

DOMAIN_LABEL = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$"
)


def is_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def valid_domain(domain):
    if not domain or len(domain) > 253:
        return False

    if is_ip(domain):
        return False

    labels = domain.split(".")

    if not all(DOMAIN_LABEL.fullmatch(x) for x in labels):
        return False

    return True


# ==================================================
# 下载规则
# ==================================================

def download_source(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=120
    ) as response:

        if response.status != 200:
            raise RuntimeError(
                f"HTTP 下载失败：{response.status}"
            )

        data = response.read()

    return data.decode("utf-8-sig")


# ==================================================
# 提取域名
# ==================================================

def extract_domains(raw_text):
    domains = set()

    stats = {
        "DOMAIN": 0,
        "DOMAIN-SUFFIX": 0,
        "DOMAIN-KEYWORD": 0,
        "OTHER": 0,
        "INVALID": 0,
    }

    for original_line in raw_text.splitlines():

        line = original_line.strip()

        # 跳过空行和注释
        if not line or line.startswith("#"):
            continue

        # 删除行内注释
        line = line.split("//", 1)[0].strip()

        if not line:
            continue

        parts = [
            item.strip()
            for item in line.split(",")
        ]

        rule_type = parts[0].upper()

        if rule_type in (
            "DOMAIN",
            "DOMAIN-SUFFIX"
        ):
            if len(parts) < 2:
                stats["INVALID"] += 1
                continue

            domain = parts[1]

            stats[rule_type] += 1

        elif rule_type == "DOMAIN-KEYWORD":

            # 关键词不是完整域名，不能转换成 DOMAIN-SET
            stats["DOMAIN-KEYWORD"] += 1
            continue

        elif len(parts) == 1:

            # 兼容 .example.com 和 example.com
            domain = line

        else:

            # 跳过 IP、端口、进程及其他规则
            stats["OTHER"] += 1
            continue

        # 规范化
        domain = domain.strip().lower()

        # 删除前置点和末尾点
        domain = domain.lstrip(".").rstrip(".")

        if valid_domain(domain):
            domains.add(domain)
        else:
            stats["INVALID"] += 1

    return domains, stats


# ==================================================
# 主程序
# ==================================================

def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = {}

    print("=" * 55)
    print("ConsHorGod Surge Domain Converter")
    print("=" * 55)

    # 先下载和检查全部来源，不提前覆盖任何旧文件
    for filename, config in SOURCES.items():

        print(f"\n正在处理：{filename}")

        raw_text = download_source(
            config["url"]
        )

        domains, stats = extract_domains(
            raw_text
        )

        minimum = config["min_domains"]

        if len(domains) < minimum:
            raise RuntimeError(
                f"{filename} 域名数量异常："
                f"{len(domains)}，最低要求：{minimum}"
            )

        results[filename] = {
            "domains": sorted(domains),
            "stats": stats,
            "raw_lines": len(raw_text.splitlines()),
        }

        print(
            f"原始行数：{len(raw_text.splitlines())}"
        )

        print(
            f"有效域名：{len(domains)}"
        )

        print(
            f"DOMAIN：{stats['DOMAIN']}"
        )

        print(
            f"DOMAIN-SUFFIX：{stats['DOMAIN-SUFFIX']}"
        )

        print(
            f"跳过关键词：{stats['DOMAIN-KEYWORD']}"
        )

        print(
            f"跳过其他规则：{stats['OTHER']}"
        )

    # 全部来源通过检查后才开始写入
    temporary_files = []

    for filename, result in results.items():

        output_file = OUTPUT_DIR / filename

        temp_file = OUTPUT_DIR / (
            filename + ".tmp"
        )

        content = "\n".join(
            result["domains"]
        ) + "\n"

        temp_file.write_text(
            content,
            encoding="utf-8"
        )

        temporary_files.append(
            (temp_file, output_file)
        )

    # 替换正式文件
    for temp_file, output_file in temporary_files:

        temp_file.replace(output_file)

    # 汇总
    print("\n" + "=" * 55)
    print("全部转换成功！")
    print("=" * 55)

    total = 0

    for filename, result in results.items():

        count = len(result["domains"])

        total += count

        print(
            f"{filename}: {count} 个域名"
        )

    print("-" * 55)
    print(f"总计：{total} 个域名")
    print(f"输出目录：{OUTPUT_DIR}")
    print("=" * 55)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        print(
            f"\n转换失败：{error}",
            file=sys.stderr
        )

        sys.exit(1)
