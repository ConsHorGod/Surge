
#!/usr/bin/env python3

import sys
import time
import urllib.request
from pathlib import Path

OUTPUT_DIR = Path("RULESET")
USER_AGENT = "ConsHorGod-Surge-TXT-Converter/1.0"

SOURCES = {
    "iOS_PUSH.txt": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_PUSH.list",
    "iOS_OTA.txt": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/iOS_OTA.list",
    "Apple_All.txt": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Apple/Apple_All.list",
    "ChinaMax_All.txt": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/ChinaMax/ChinaMax_All.list",
    "MY_DIRECT.txt": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_DIRECT.list",
    "MY_PROXY.txt": "https://raw.githubusercontent.com/ConsHorGod/Surge/refs/heads/main/RULESET/MY_PROXY.list",
    "AI.txt": "https://yfamilys.com/rule/ai.list",
    "Telegram.txt": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Telegram/Telegram.list",
    "TikTok.txt": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/TikTok/TikTok.list",
    "Global_All.txt": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/refs/heads/master/rule/Surge/Global/Global_All.list",
}

MINIMUM_RULES = {
    "iOS_PUSH.txt": 2,
    "iOS_OTA.txt": 3,
    "Apple_All.txt": 100,
    "ChinaMax_All.txt": 10000,
    "MY_DIRECT.txt": 5,
    "MY_PROXY.txt": 5,
    "AI.txt": 100,
    "Telegram.txt": 10,
    "TikTok.txt": 10,
    "Global_All.txt": 10000,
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

                return response.read().decode("utf-8-sig")

        except Exception as error:
            last_error = error
            print(f"下载失败 {attempt}/3：{error}")

            if attempt < 3:
                time.sleep(attempt * 5)

    raise RuntimeError(f"下载失败：{url}；{last_error}")

def convert_to_txt(content):
    output = []

    for line in content.splitlines():
        line = line.strip()

        if not line:
            continue

        # 保留注释
        if line.startswith(("#", "//", ";")):
            output.append(line)
            continue

        # 统一换行和空白，不修改规则类型、参数及匹配语义
        output.append(line)

    # 去重但保留原始顺序
    return list(dict.fromkeys(output))

def main():
    print("=" * 60)
    print("ConsHorGod Surge TXT Rule Converter")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = {}

    # 先下载和验证全部来源
    for filename, url in SOURCES.items():
        print(f"\n正在处理：{filename}")

        raw = download(url)
        rules = convert_to_txt(raw)

        rule_count = sum(
            1 for line in rules
            if line.strip()
            and not line.startswith(("#", "//", ";"))
        )

        minimum = MINIMUM_RULES[filename]

        if rule_count < minimum:
            raise RuntimeError(
                f"{filename} 数量异常：{rule_count}，最低要求：{minimum}"
            )

        results[filename] = "\n".join(rules) + "\n"

        print(f"原始行数：{len(raw.splitlines())}")
        print(f"有效规则：{rule_count}")
        print("检查通过")

    # 全部通过后再写临时文件
    temporary_files = []

    for filename, content in results.items():
        output_file = OUTPUT_DIR / filename
        temp_file = OUTPUT_DIR / (filename + ".tmp")

        temp_file.write_text(content, encoding="utf-8")
        temporary_files.append((temp_file, output_file))

    for temp_file, output_file in temporary_files:
        temp_file.replace(output_file)

    print("\n" + "=" * 60)
    print("全部 TXT 转换成功")
    print("=" * 60)

    total = 0

    for filename, content in results.items():
        count = sum(
            1 for line in content.splitlines()
            if line.strip()
            and not line.startswith(("#", "//", ";"))
        )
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
