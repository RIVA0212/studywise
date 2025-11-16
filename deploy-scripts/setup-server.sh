#!/bin/bash
# StudyWise AI 서버 자동 설정 스크립트

echo "🚀 StudyWise AI 서버 설정 시작..."

# 시스템 업데이트
echo "📦 시스템 업데이트 중..."
sudo apt update && sudo apt upgrade -y

# Python 설치
echo "🐍 Python 설치 중..."
sudo apt install python3 python3-pip python3-venv -y

# Node.js 설치
echo "📗 Node.js 설치 중..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Nginx 설치
echo "🌐 Nginx 설치 중..."
sudo apt install nginx -y

# Git 설치
echo "📂 Git 설치 중..."
sudo apt install git -y

echo "✅ 서버 환경 설정 완료!"
echo ""
echo "설치된 버전:"
python3 --version
node --version
npm --version
nginx -v

