from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_service import AIServiceError, analyze_with_ai_service

app = FastAPI(title="UniMind Backend API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw input text to analyze")


class ActionItem(BaseModel):
    task: str
    owner: str
    priority: str


class AnalyzeResponse(BaseModel):
    summary: str
    key_points: list[str]
    action_items: list[ActionItem]
    decisions: list[str]
    missing_info: list[str]


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_text(payload: AnalyzeRequest) -> AnalyzeResponse:
    cleaned_text = payload.text.strip()
    if not cleaned_text:
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")

    try:
        result = analyze_with_ai_service(cleaned_text)
        return AnalyzeResponse(**result)
    except HTTPException:
        raise
    except AIServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis service error: {exc}",
        ) from exc
