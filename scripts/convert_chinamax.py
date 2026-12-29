
#!/usr/bin/env python3
import ipaddress
import re
import sys
import urllib.request
from pathlib import Path

# 原始规则地址
SOURCE_URL = (
    "https://raw.githubusercontent.com/blackmatrix7/"
    "ios_rule_script/refs/heads/master/"
    "rule/Surge/ChinaMax/ChinaMax_Domain.list"
)

# 输出位置
OUTPUT_FILE = Path("RULESET/ChinaMax_Domain.txt")

# 最低有效域名数量，防止异常数据覆盖旧文件
MIN_DOMAINS = 10000

# 域名格式验证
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

    if len(labels) < 2:
        return False

    return all(
        DOMAIN_LABEL.fullmatch(label)
        for label in labels
    )


def download_source():
    request = urllib.request.Request(
        SOURCE_URL,
        headers={
            "User-Agent": "ConsHorGod-Surge-ChinaMax-Updater"
        }
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        if response.status != 200:
            raise RuntimeError(
                f"下载失败，HTTP 状态码：{response.status}"
            )

        content = response.read()

    return content.decode("utf-8-sig")


def convert_domains(raw_text):
    domains = set()

    for original_line in raw_text.splitlines():
        line = original_line.strip()

        if not line or line.startswith("#"):
            continue

        # 兼容 DOMAIN、DOMAIN-SUFFIX 等 Surge 规则格式
        parts = [part.strip() for part in line.split(",")]

        if len(parts) >= 2:
            rule_type = parts[0].upper()

            if rule_type in ("DOMAIN", "DOMAIN-SUFFIX"):
                domain = parts[1]
            else:
                continue
        else:
            # 兼容原始文件的纯域名及 .example.com 格式
            domain = line

        domain = domain.strip().lower()

        # 删除域名前缀点
        domain = domain.lstrip(".")

        # 去除末尾点
        domain = domain.rstrip(".")

        if valid_domain(domain):
            domains.add(domain)

    return domains


def save_domains(domains):
    if len(domains) < MIN_DOMAINS:
        raise RuntimeError(
            f"有效域名数量异常：{len(domains)}，"
            f"最低要求：{MIN_DOMAINS}，拒绝覆盖旧文件。"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    content = "\n".join(sorted(domains)) + "\n"

    temp_file = OUTPUT_FILE.with_name(
        OUTPUT_FILE.name + ".tmp"
    )

    temp_file.write_text(
        content,
        encoding="utf-8"
    )

    temp_file.replace(OUTPUT_FILE)


def main():
    print("开始下载 ChinaMax 域名规则...")

    raw_text = download_source()

    print(
        f"下载完成，原始数据："
        f"{len(raw_text.splitlines())} 行"
    )

    print("开始提取和验证域名...")

    domains = convert_domains(raw_text)

    print(
        f"有效域名数量：{len(domains)}"
    )

    save_domains(domains)

    print("转换成功！")
    print(f"输出文件：{OUTPUT_FILE}")
    print(f"最终域名数量：{len(domains)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(
            f"ERROR: {error}",
            file=sys.stderr
        )
        sys.exit(1)
