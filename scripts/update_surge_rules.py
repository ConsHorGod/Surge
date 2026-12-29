
#!/usr/bin/env python3

import sys
import time
import urllib.request
from pathlib import Path

OUTPUT_DIR = Path("RULESET")
USER_AGENT = "ConsHorGod-Surge-RuleSet-Updater/1.0"

SOURCES = {
    "iOS_PUSH.list": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_PUSH.list",
        "minimum": 5,
    },
    "iOS_OTA.list": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_OTA.list",
        "minimum": 3,
    },
    "Apple_All.list": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Apple/Apple_All.list",
        "minimum": 100,
    },
    "ChinaMax_All.list": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/ChinaMax/ChinaMax_All.list",
        "minimum": 10000,
    },
    "MY_DIRECT.list": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_DIRECT.list",
        "minimum": 5,
    },
    "MY_PROXY.list": {
        "url": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_PROXY.list",
        "minimum": 5,
    },
    "AI.list": {
        "url": "https://yfamilys.com/rule/ai.list",
        "minimum": 100,
    },
    "Telegram.list": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Telegram/Telegram.list",
        "minimum": 10,
    },
    "TikTok.list": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/TikTok/TikTok.list",
        "minimum": 10,
    },
    "Global_All.list": {
        "url": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Global/Global_All.list",
        "minimum": 10000,
    },
}

def download(url):
    last_error = None

    for attempt in range(1, 4):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Cache-Control": "no-cache",
                },
            )

            with urllib.request.urlopen(request, timeout=180) as response:
                if response.status != 200:
                    raise RuntimeError(f"HTTP {response.status}")

                data = response.read()

            return data.decode("utf-8-sig")

        except Exception as error:
            last_error = error
            print(f"下载失败 {attempt}/3：{error}")

            if attempt < 3:
                time.sleep(attempt * 5)

    raise RuntimeError(f"下载失败：{url}；{last_error}")

def count_rules(content):
    return sum(
        1
        for line in content.splitlines()
        if line.strip()
        and not line.lstrip().startswith(("#", "//", ";"))
    )

def main():
    print("=" * 60)
    print("ConsHorGod Surge RULE-SET Updater")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    downloaded = {}

    # 先下载并检查全部规则
    for filename, config in SOURCES.items():
        print(f"\n正在下载：{filename}")

        content = download(config["url"])
        content = content.replace("\r\n", "\n").replace("\r", "\n")
        content = content.rstrip() + "\n"

        rule_count = count_rules(content)

        if rule_count < config["minimum"]:
            raise RuntimeError(
                f"{filename} 规则数量异常：{rule_count}，"
                f"最低要求：{config['minimum']}"
            )

        downloaded[filename] = content

        print(f"规则数量：{rule_count}")
        print("检查通过")

    # 全部下载成功后才写临时文件
    temporary_files = []

    for filename, content in downloaded.items():
        output_file = OUTPUT_DIR / filename
        temp_file = OUTPUT_DIR / (filename + ".tmp")

        temp_file.write_text(content, encoding="utf-8")
        temporary_files.append((temp_file, output_file))

    # 替换正式文件
    for temp_file, output_file in temporary_files:
        temp_file.replace(output_file)

    print("\n" + "=" * 60)
    print("全部 RULE-SET 更新成功")
    print("=" * 60)

    total = 0

    for filename, content in downloaded.items():
        count = count_rules(content)
        total += count
        print(f"{filename}: {count} 条")

    print("-" * 60)
    print(f"总规则数量：{total}")
    print(f"输出目录：{OUTPUT_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        sys.exit(1)
