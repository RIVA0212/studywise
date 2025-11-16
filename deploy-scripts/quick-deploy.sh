#!/bin/bash
# 전체 배포 한 번에 실행하기

echo "🚀 StudyWise AI 전체 배포 시작..."
echo ""

# 서버 설정
bash /home/ubuntu/studywise-ai/deploy-scripts/setup-server.sh

echo ""
echo "⏸️  백엔드 배포 전에 .env 파일을 설정해주세요!"
read -p "계속하려면 Enter를 누르세요..."

# 백엔드 배포
bash /home/ubuntu/studywise-ai/deploy-scripts/deploy-backend.sh

echo ""

# 프론트엔드 배포
bash /home/ubuntu/studywise-ai/deploy-scripts/deploy-frontend.sh

echo ""
echo "🎉 모든 배포가 완료되었습니다!"
echo ""
echo "테스트:"
echo "1. 백엔드: curl http://localhost:8000"
echo "2. 프론트엔드: 브라우저에서 EC2 IP 접속"

