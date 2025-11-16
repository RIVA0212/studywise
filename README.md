# 📚 StudyWise AI

공부 기록을 분석하고 AI 피드백을 제공하는 웹 애플리케이션

## 🎯 주요 기능

1. **공부 기록 입력** - 날짜, 과목, 공부시간, 메모 입력
2. **통계 시각화** - 총 공부시간, 과목별 비율 차트
3. **AI 피드백** - Claude AI가 제공하는 요약, 피드백, 다음 주 계획
4. **즉시 결과 표시** - 저장 없이 실시간 분석

## 🛠️ 기술 스택

### Frontend
- React 18
- Chart.js & react-chartjs-2
- Axios
- CSS3

### Backend
- FastAPI (Python)
- Google Gemini 1.5 Flash API
- Uvicorn

## 📦 설치 방법

### 1. 저장소 클론
```bash
git clone <your-repo-url>
cd studywise-ai
```

### 2. 백엔드 설정

```bash
cd backend

# Python 가상환경 생성 (선택)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어서 ANTHROPIC_API_KEY를 입력하세요
```

### 3. 프론트엔드 설정

```bash
cd ../frontend

# 패키지 설치
npm install
```

## 🚀 실행 방법

### 터미널 1: 백엔드 실행
```bash
cd backend
python main.py
```
백엔드가 `http://localhost:8000`에서 실행됩니다.

### 터미널 2: 프론트엔드 실행
```bash
cd frontend
npm start
```
프론트엔드가 `http://localhost:3000`에서 실행됩니다.

## 🔑 API 키 발급

### Google Gemini API 키 받기
1. https://makersuite.google.com/app/apikey 접속 (또는 https://aistudio.google.com/)
2. Google 계정으로 로그인
3. "Get API Key" 또는 "Create API Key" 버튼 클릭
4. `backend/.env` 파일에 키 입력:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

### 다른 AI 모델 사용 (선택)
다른 AI 모델(OpenAI, Claude 등)을 사용하려면 `backend/main.py`를 수정하여 해당 API를 통합할 수 있습니다.

## 📱 사용 방법

1. **공부 기록 추가**
   - 날짜, 과목, 공부 시간(분), 메모 입력
   - "기록 추가" 버튼 클릭

2. **분석하기**
   - 여러 개의 기록을 추가한 후
   - "🚀 AI 분석하기" 버튼 클릭

3. **결과 확인**
   - 오른쪽 패널에 통계 차트와 AI 피드백 표시
   - 과목별 비율, 총 공부시간 확인
   - AI의 요약, 피드백, 다음 주 계획 확인

## 📂 프로젝트 구조

```
studywise-ai/
├── frontend/               # React 프론트엔드
│   ├── src/
│   │   ├── components/    # React 컴포넌트
│   │   │   ├── StudyForm.js
│   │   │   ├── StatisticsChart.js
│   │   │   └── AIFeedback.js
│   │   ├── App.js
│   │   └── App.css
│   └── package.json
├── backend/               # FastAPI 백엔드
│   ├── main.py           # API 서버
│   ├── requirements.txt
│   └── .env.example
└── README.md
```

## 🎨 주요 화면

- **좌측 패널**: 공부 기록 입력 폼 + 기록 목록 + 분석 버튼
- **우측 패널**: 통계 차트 + AI 피드백

## 🔧 API 엔드포인트

### POST /analyze
공부 기록을 분석하고 AI 피드백 생성

**요청 본문:**
```json
{
  "records": [
    {
      "date": "2025-01-15",
      "subject": "수학",
      "minutes": 120,
      "memo": "미적분 복습"
    }
  ]
}
```

**응답:**
```json
{
  "summary": "전반적인 공부 패턴 요약...",
  "feedback": "잘한 점과 개선할 점...",
  "next_week_plan": "다음 주 계획...",
  "statistics": {
    "total_minutes": 120,
    "total_hours": 2.0,
    "subject_minutes": {"수학": 120},
    "subject_percentages": {"수학": 100},
    "record_count": 1
  }
}
```

## 🐛 문제 해결

### CORS 오류
- 백엔드가 `http://localhost:8000`에서 실행 중인지 확인
- 프론트엔드가 `http://localhost:3000`에서 실행 중인지 확인

### API 키 오류
- `.env` 파일에 올바른 API 키가 입력되었는지 확인
- 백엔드를 재시작하여 환경 변수 다시 로드

### 차트가 표시되지 않음
- Chart.js가 제대로 설치되었는지 확인: `npm list chart.js react-chartjs-2`

## 📝 라이선스

MIT License

## 👨‍💻 개발자

Capstone Project - StudyWise AI

---

**Tip**: 이 프로젝트는 간단한 버전으로, 데이터 저장 기능은 포함되어 있지 않습니다. 
페이지를 새로고침하면 기록이 사라지니 참고하세요!

