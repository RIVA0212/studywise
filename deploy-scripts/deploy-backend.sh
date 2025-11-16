#!/bin/bash
# 백엔드 배포 스크립트

echo "🔧 백엔드 배포 시작..."

cd /home/ubuntu/studywise-ai/backend

# 가상환경 생성 (없으면)
if [ ! -d "venv" ]; then
    echo "가상환경 생성 중..."
    python3 -m venv venv
fi

# 가상환경 활성화
source venv/bin/activate

# 패키지 설치
echo "📦 패키지 설치 중..."
pip install -r requirements.txt

# .env 파일 확인
if [ ! -f ".env" ]; then
    echo "⚠️  .env 파일이 없습니다!"
    echo "다음 명령어로 생성하세요:"
    echo "nano .env"
    exit 1
fi

# Systemd 서비스 파일 생성
echo "🔧 서비스 파일 생성 중..."
sudo tee /etc/systemd/system/studywise-backend.service > /dev/null <<EOF
[Unit]
Description=StudyWise AI Backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/studywise-ai/backend
Environment="PATH=/home/ubuntu/studywise-ai/backend/venv/bin"
ExecStart=/home/ubuntu/studywise-ai/backend/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 서비스 시작
echo "🚀 서비스 시작 중..."
sudo systemctl daemon-reload
sudo systemctl restart studywise-backend
sudo systemctl enable studywise-backend

echo "✅ 백엔드 배포 완료!"
echo ""
echo "상태 확인:"
sudo systemctl status studywise-backend --no-pager

