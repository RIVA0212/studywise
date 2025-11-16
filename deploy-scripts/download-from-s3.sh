#!/bin/bash
# S3에서 프로젝트 다운로드하는 스크립트

echo "📥 S3에서 프로젝트 다운로드 시작..."

# S3 버킷 이름 입력받기
read -p "S3 버킷 이름을 입력하세요 (예: my-bucket): " BUCKET_NAME
read -p "S3에 업로드한 파일 경로를 입력하세요 (예: studywise-ai.zip): " FILE_PATH

# AWS CLI 설치 확인
if ! command -v aws &> /dev/null; then
    echo "AWS CLI 설치 중..."
    sudo apt install awscli -y
fi

# AWS 자격 증명 설정 확인
if [ ! -f ~/.aws/credentials ]; then
    echo "⚠️  AWS 자격 증명이 설정되지 않았습니다."
    echo "다음 명령어를 실행하세요:"
    echo "aws configure"
    echo ""
    read -p "지금 설정하시겠습니까? (y/n): " SETUP_NOW
    
    if [ "$SETUP_NOW" = "y" ]; then
        aws configure
    else
        echo "aws configure를 먼저 실행하고 다시 시도하세요."
        exit 1
    fi
fi

# 작업 디렉토리로 이동
cd /home/ubuntu

# S3에서 파일 다운로드
echo "📦 S3에서 다운로드 중..."
aws s3 cp "s3://${BUCKET_NAME}/${FILE_PATH}" ./

# 파일 압축 해제 (zip 파일인 경우)
if [[ "$FILE_PATH" == *.zip ]]; then
    echo "📂 압축 해제 중..."
    sudo apt install unzip -y
    unzip -o "$(basename $FILE_PATH)"
    rm "$(basename $FILE_PATH)"
elif [[ "$FILE_PATH" == *.tar.gz ]]; then
    echo "📂 압축 해제 중..."
    tar -xzf "$(basename $FILE_PATH)"
    rm "$(basename $FILE_PATH)"
fi

echo "✅ S3에서 다운로드 완료!"
echo "프로젝트 위치: /home/ubuntu/studywise-ai"

