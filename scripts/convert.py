#!/usr/bin/env python3
"""
小红书 → Twitter/X 内容转换脚本
一键提取小红书笔记并转换为 Twitter 线程
"""

import argparse
import json
import os
import sys
import subprocess
import tempfile
from pathlib import Path

def extract_note_content(url, cookie, output_dir):
    """提取小红书笔记内容"""
    print("📥 正在提取小红书笔记...")

    # 创建临时 URL 文件
    url_file = os.path.join(output_dir, "note_url.txt")
    with open(url_file, "w") as f:
        f.write(url)

    # 调用 xhs-search-workflow
    xhs_skill_path = Path.home() / ".claude" / "skills" / "xhs-search-workflow"
    output_file = os.path.join(output_dir, "note_content.json")

    cmd = [
        str(xhs_skill_path / ".venv" / "Scripts" / "python.exe"),
        str(xhs_skill_path / "scripts" / "fetch_note_texts.py"),
        "--url-file", url_file,
        "--cookie", cookie,
        "--no-env-proxy",
        "--out", output_file
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ 提取失败: {result.stderr}")
        return None

    # 读取结果
    with open(output_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not data or not data[0].get("success"):
        print(f"❌ 提取失败: {data[0].get('msg', '未知错误')}")
        return None

    print(f"✅ 提取成功: {data[0]['title']}")
    return data[0]

def download_images(image_urls, output_dir):
    """下载图片"""
    print(f"📥 正在下载 {len(image_urls)} 张图片...")

    image_dir = os.path.join(output_dir, "images")
    os.makedirs(image_dir, exist_ok=True)

    image_paths = []
    for i, url in enumerate(image_urls):
        ext = url.split("!")[0].split(".")[-1] if "!" in url else "webp"
        if ext not in ["jpg", "jpeg", "png", "webp"]:
            ext = "webp"

        image_path = os.path.join(image_dir, f"image{i+1}.{ext}")

        cmd = ["curl", "-sL", url, "-o", image_path]
        subprocess.run(cmd)

        if os.path.exists(image_path) and os.path.getsize(image_path) > 0:
            image_paths.append(image_path)
            print(f"  ✅ image{i+1}.{ext}")
        else:
            print(f"  ❌ image{i+1}.{ext} 下载失败")

    return image_paths

def analyze_images(image_paths, api_key):
    """分析图片内容"""
    print(f"🔍 正在分析 {len(image_paths)} 张图片...")

    qwen_skill_path = Path.home() / ".claude" / "skills" / "qwen-image"

    cmd = [
        str(qwen_skill_path / "scripts" / "analyze.py"),
    ] + image_paths + [
        "提取这三张图片中的所有文字内容，并描述每张图片展示的核心信息"
    ]

    env = os.environ.copy()
    env["QWEN_API_KEY"] = api_key

    result = subprocess.run(cmd, capture_output=True, text=True, env=env)

    if result.returncode != 0:
        print(f"❌ 图片分析失败: {result.stderr}")
        return None

    print("✅ 图片分析完成")
    return result.stdout

def generate_twitter_thread(note_data, image_analysis):
    """生成 Twitter 线程"""
    print("\n📝 正在生成 Twitter 线程...")

    # 整合内容
    content = f"""
【小红书标题】
{note_data['title']}

【小红书正文】
{note_data['desc']}

【图片内容分析】
{image_analysis}
"""

    # 这里可以调用 content-wand 和 twitter-algorithm-optimizer
    # 目前先返回整合后的内容供人工处理

    return content

def main():
    parser = argparse.ArgumentParser(description="小红书 → Twitter/X 内容转换")
    parser.add_argument("url", help="小红书笔记链接")
    parser.add_argument("--cookie", help="小红书 Cookie", default=os.getenv("XHS_COOKIE"))
    parser.add_argument("--qwen-key", help="Qwen API Key", default=os.getenv("QWEN_API_KEY"))
    parser.add_argument("--output", "-o", help="输出目录", default=None)

    args = parser.parse_args()

    # 检查必要参数
    if not args.cookie:
        print("❌ 请提供小红书 Cookie (通过 --cookie 或 XHS_COOKIE 环境变量)")
        sys.exit(1)

    if not args.qwen_key:
        print("❌ 请提供 Qwen API Key (通过 --qwen-key 或 QWEN_API_KEY 环境变量)")
        sys.exit(1)

    # 创建输出目录
    if args.output:
        output_dir = args.output
    else:
        output_dir = tempfile.mkdtemp(prefix="xhs_to_twitter_")

    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 输出目录: {output_dir}\n")

    # Step 1: 提取笔记内容
    note_data = extract_note_content(args.url, args.cookie, output_dir)
    if not note_data:
        sys.exit(1)

    # Step 2: 下载图片
    image_paths = []
    if note_data.get("image_urls"):
        image_paths = download_images(note_data["image_urls"], output_dir)

    # Step 3: 分析图片
    image_analysis = ""
    if image_paths:
        analysis = analyze_images(image_paths, args.qwen_key)
        if analysis:
            image_analysis = analysis
            # 保存分析结果
            with open(os.path.join(output_dir, "image_analysis.txt"), "w", encoding="utf-8") as f:
                f.write(analysis)

    # Step 4: 生成整合内容
    full_content = generate_twitter_thread(note_data, image_analysis)

    # 保存完整内容
    content_file = os.path.join(output_dir, "full_content.txt")
    with open(content_file, "w", encoding="utf-8") as f:
        f.write(full_content)

    print(f"\n✅ 内容已保存到: {content_file}")
    print("\n下一步：")
    print("1. 查看 full_content.txt 中的整合内容")
    print("2. 使用 content-wand 转换为 Twitter 格式")
    print("3. 使用 twitter-algorithm-optimizer 优化算法表现")

if __name__ == "__main__":
    main()
