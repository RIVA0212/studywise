from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image
import io

# 환경 변수 로드
load_dotenv()

app = FastAPI(title="StudyWise AI API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 데이터 모델
class StudyRecord(BaseModel):
    date: str
    subject: str
    minutes: int
    memo: Optional[str] = ""

class AnalysisRequest(BaseModel):
    records: List[StudyRecord]

class AnalysisResponse(BaseModel):
    summary: str
    feedback: str
    next_week_plan: str
    statistics: dict

class ImageAnalysisResponse(BaseModel):
    summary: str
    key_concepts: List[str]
    notes: str

# AI 클라이언트 초기화
def get_ai_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="API 키가 설정되지 않았습니다")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-flash-latest')

# 통계 계산 함수
def calculate_statistics(records: List[StudyRecord]) -> dict:
    """공부 기록의 통계를 계산합니다"""
    total_minutes = sum(r.minutes for r in records)
    
    # 과목별 통계
    subject_stats = {}
    for record in records:
        if record.subject not in subject_stats:
            subject_stats[record.subject] = 0
        subject_stats[record.subject] += record.minutes
    
    # 과목별 비율
    subject_percentages = {
        subject: (minutes / total_minutes * 100) if total_minutes > 0 else 0
        for subject, minutes in subject_stats.items()
    }
    
    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 1),
        "subject_minutes": subject_stats,
        "subject_percentages": subject_percentages,
        "record_count": len(records)
    }

# AI 피드백 생성 함수
def generate_ai_feedback(records: List[StudyRecord], statistics: dict) -> dict:
    """AI를 사용하여 피드백을 생성합니다"""
    client = get_ai_client()
    
    # 기록을 텍스트로 변환
    records_text = "\n".join([
        f"- {r.date}: {r.subject} {r.minutes}분 {f'({r.memo})' if r.memo else ''}"
        for r in records
    ])
    
    # AI 프롬프트 생성
    prompt = f"""다음은 학생의 공부 기록입니다:

{records_text}

통계:
- 총 공부시간: {statistics['total_hours']}시간 ({statistics['total_minutes']}분)
- 기록 수: {statistics['record_count']}개
- 과목별 시간: {statistics['subject_minutes']}

다음 형식으로 정확하게 답변해주세요:

[요약]
전반적인 공부 패턴을 2-3문장으로 요약해주세요.

[피드백]
잘한 점과 개선할 점을 각각 2-3가지씩 작성해주세요.

[다음주계획]
다음 주 학습 계획을 구체적으로 3-4가지 제안해주세요.

각 섹션은 반드시 [요약], [피드백], [다음주계획] 제목으로 구분해주세요."""

    try:
        # Gemini 1.5 Flash API 호출
        response = client.generate_content(prompt)
        response_text = response.text
        
        # 응답 파싱 개선
        summary = ""
        feedback = ""
        next_week_plan = ""
        
        # [요약] 섹션 추출
        if "[요약]" in response_text:
            try:
                summary_part = response_text.split("[요약]")[1]
                if "[피드백]" in summary_part:
                    summary = summary_part.split("[피드백]")[0].strip()
                else:
                    summary = summary_part.split("\n\n")[0].strip()
            except:
                pass
        
        # [피드백] 섹션 추출
        if "[피드백]" in response_text:
            try:
                feedback_part = response_text.split("[피드백]")[1]
                if "[다음주계획]" in feedback_part or "[다음 주 계획]" in feedback_part:
                    feedback = feedback_part.split("[다음")[0].strip()
                else:
                    feedback = feedback_part.split("\n\n")[0].strip()
            except:
                pass
        
        # [다음주계획] 섹션 추출
        if "[다음주계획]" in response_text or "[다음 주 계획]" in response_text:
            try:
                if "[다음주계획]" in response_text:
                    next_week_plan = response_text.split("[다음주계획]")[1].strip()
                elif "[다음 주 계획]" in response_text:
                    next_week_plan = response_text.split("[다음 주 계획]")[1].strip()
            except:
                pass
        
        # 기본값 설정 (파싱 실패 시)
        if not summary:
            summary = "공부 기록을 분석했습니다."
        if not feedback:
            feedback = response_text if response_text else "피드백을 생성할 수 없습니다."
        if not next_week_plan:
            next_week_plan = "다음 주 계획을 세워보세요."
        
        return {
            "summary": summary,
            "feedback": feedback,
            "next_week_plan": next_week_plan
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 분석 중 오류가 발생했습니다: {str(e)}")

# API 엔드포인트
@app.get("/")
async def root():
    return {"message": "StudyWise AI API가 실행 중입니다!"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_study_records(request: AnalysisRequest):
    """공부 기록을 분석하고 AI 피드백을 생성합니다"""
    
    if not request.records:
        raise HTTPException(status_code=400, detail="공부 기록이 비어있습니다")
    
    # 통계 계산
    statistics = calculate_statistics(request.records)
    
    # AI 피드백 생성
    ai_feedback = generate_ai_feedback(request.records, statistics)
    
    return AnalysisResponse(
        summary=ai_feedback["summary"],
        feedback=ai_feedback["feedback"],
        next_week_plan=ai_feedback["next_week_plan"],
        statistics=statistics
    )

@app.post("/analyze-image", response_model=ImageAnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    """이미지를 업로드하여 공부 내용을 분석합니다"""
    
    # 이미지 파일 확인
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="이미지 파일만 업로드 가능합니다")
    
    try:
        # 이미지 읽기
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # AI 클라이언트 가져오기
        client = get_ai_client()
        
        # 프롬프트 생성
        prompt = """이 이미지에 있는 공부 자료를 분석해주세요.

다음 형식으로 정확하게 답변해주세요:

[요약]
이미지 내용을 2-3문장으로 요약해주세요.

[핵심개념]
주요 개념이나 키워드를 쉼표로 구분하여 나열해주세요. (예: 개념1, 개념2, 개념3)

[학습팁]
이 내용을 공부할 때 주의할 점이나 팁을 작성해주세요."""
        
        # Gemini API로 이미지 분석
        response = client.generate_content([prompt, image])
        response_text = response.text
        
        # 응답 파싱 개선
        summary = ""
        key_concepts = []
        notes = ""
        
        # [요약] 섹션 추출
        if "[요약]" in response_text or "요약" in response_text:
            try:
                if "[요약]" in response_text:
                    summary_part = response_text.split("[요약]")[1]
                    if "[핵심개념]" in summary_part or "[핵심 개념]" in summary_part:
                        summary = summary_part.split("[핵심")[0].strip()
                    else:
                        summary = summary_part.split("\n\n")[0].strip()
                else:
                    # "요약:" 형태로 시작하는 경우
                    lines = response_text.split("\n")
                    for i, line in enumerate(lines):
                        if "요약" in line and ":" in line:
                            # 다음 줄부터 내용 추출
                            summary_lines = []
                            for j in range(i+1, len(lines)):
                                if "[" in lines[j] or "핵심" in lines[j]:
                                    break
                                if lines[j].strip():
                                    summary_lines.append(lines[j].strip())
                            summary = " ".join(summary_lines)
                            break
            except:
                summary = "요약을 추출할 수 없습니다."
        
        # [핵심개념] 섹션 추출
        if "[핵심개념]" in response_text or "[핵심 개념]" in response_text or "핵심" in response_text:
            try:
                if "[핵심개념]" in response_text:
                    concepts_part = response_text.split("[핵심개념]")[1]
                elif "[핵심 개념]" in response_text:
                    concepts_part = response_text.split("[핵심 개념]")[1]
                else:
                    concepts_part = response_text.split("핵심")[1]
                
                if "[학습팁]" in concepts_part or "[학습 팁]" in concepts_part:
                    concepts_text = concepts_part.split("[학습")[0].strip()
                else:
                    concepts_text = concepts_part.split("\n\n")[0].strip()
                
                # 쉼표, 줄바꿈, 숫자+점 등으로 구분된 개념 추출
                concepts_text = concepts_text.replace("\n", ",").replace("*", "").replace("-", ",")
                raw_concepts = [c.strip() for c in concepts_text.split(",")]
                
                for concept in raw_concepts:
                    # 숫자와 점 제거 (1. 개념1 -> 개념1)
                    clean = concept.strip()
                    if clean and len(clean) > 1:
                        # 숫자. 형태 제거
                        import re
                        clean = re.sub(r'^\d+\.\s*', '', clean)
                        if clean and not clean.startswith('['):
                            key_concepts.append(clean)
                
            except:
                key_concepts = ["개념 추출 실패"]
        
        # [학습팁] 섹션 추출
        if "[학습팁]" in response_text or "[학습 팁]" in response_text or "학습" in response_text or "팁" in response_text:
            try:
                if "[학습팁]" in response_text:
                    notes = response_text.split("[학습팁]")[1].strip()
                elif "[학습 팁]" in response_text:
                    notes = response_text.split("[학습 팁]")[1].strip()
                else:
                    # "학습 팁:" 또는 "팁:" 형태
                    lines = response_text.split("\n")
                    for i, line in enumerate(lines):
                        if ("학습" in line or "팁" in line or "노트" in line or "주의" in line) and ":" in line:
                            notes_lines = []
                            for j in range(i+1, len(lines)):
                                if lines[j].strip():
                                    notes_lines.append(lines[j].strip())
                            notes = " ".join(notes_lines)
                            break
            except:
                notes = "학습 팁을 추출할 수 없습니다."
        
        # 기본값 설정
        if not summary:
            summary = response_text[:200] + "..." if len(response_text) > 200 else response_text
        if not key_concepts:
            key_concepts = ["이미지 분석 완료"]
        if not notes:
            notes = "추가 학습 팁이 없습니다."
        
        return ImageAnalysisResponse(
            summary=summary,
            key_concepts=key_concepts,
            notes=notes
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"이미지 분석 중 오류가 발생했습니다: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

