#!/bin/bash
# 小红书 → Twitter Skill 发布脚本
# 用法: ./publish.sh "你的GitHub用户名" "你的邮箱" "你的名字"

set -e

USERNAME=$1
EMAIL=$2
NAME=$3

if [ -z "$USERNAME" ] || [ -z "$EMAIL" ] || [ -z "$NAME" ]; then
    echo "用法: ./publish.sh \"GitHub用户名\" \"邮箱\" \"名字\""
    exit 1
fi

echo "🚀 开始发布 xhs-to-twitter skill..."

# 配置 Git
echo "📋 配置 Git..."
git config user.email "$EMAIL"
git config user.name "$NAME"

# 提交代码
echo "💾 提交代码..."
git add .
git commit -m "Initial release: xhs-to-twitter skill

A Claude Code skill for converting Xiaohongshu (Little Red Book) notes
to Twitter/X threads.

Features:
- Extract note content and images from XHS
- AI-powered image analysis (Qwen/Gemini)
- Content format conversion (XHS style → Twitter thread)
- Algorithm optimization for Twitter engagement

Created through collaborative development with Claude Code."

# 添加远程仓库
echo "🔗 连接 GitHub..."
git remote add origin "https://github.com/$USERNAME/xhs-to-twitter.git" || true

# 推送代码
echo "📤 推送到 GitHub..."
git branch -M main
git push -u origin main

echo ""
echo "✅ 发布成功！"
echo "📎 仓库地址: https://github.com/$USERNAME/xhs-to-twitter"
echo ""
echo "接下来你可以:"
echo "1. 在 GitHub 上完善仓库信息（About 部分）"
echo "2. 添加 topics: claude-skill, xiaohongshu, twitter, content-conversion"
echo "3. 分享到社交媒体"
