#!/bin/bash
# 프론트엔드 배포 스크립트

echo "🎨 프론트엔드 배포 시작..."

# EC2 퍼블릭 IP 입력받기
read -p "EC2 퍼블릭 IP 주소를 입력하세요: " EC2_IP

cd /home/ubuntu/studywise-ai/frontend

# API URL 업데이트
echo "🔧 API URL 업데이트 중..."
sed -i "s|http://localhost:8000|http://$EC2_IP:8000|g" src/App.js
sed -i "s|http://localhost:8000|http://$EC2_IP:8000|g" src/components/ImageAnalyzer.js

# 패키지 설치
echo "📦 패키지 설치 중..."
npm install

# 빌드
echo "🏗️  프로덕션 빌드 중..."
npm run build

# Nginx로 복사
echo "📁 파일 복사 중..."
sudo rm -rf /var/www/html/*
sudo cp -r build/* /var/www/html/

# Nginx 설정
echo "🌐 Nginx 설정 중..."
sudo tee /etc/nginx/sites-available/default > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    # 프론트엔드
    location / {
        root /var/www/html;
        index index.html;
        try_files \$uri \$uri/ /index.html;
    }

    # 백엔드 API (선택사항)
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Nginx 재시작
echo "🔄 Nginx 재시작 중..."
sudo systemctl restart nginx

echo "✅ 프론트엔드 배포 완료!"
echo ""
echo "접속 URL: http://$EC2_IP"

