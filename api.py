from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.seo_writer import WriterConfig, run_pipeline


class GenerateRequest(BaseModel):
    keyword: str = Field(..., description="产品关键词")
    audience: str = Field(default="潜在购买用户")
    tone: str = Field(default="专业、可信、易懂")
    length: int = Field(default=1500, ge=300, le=10000)
    brand: str = Field(default="")
    domain: str = Field(default="")
    count: int = Field(default=1, ge=1, le=20)


class GenerateItem(BaseModel):
    index: int
    content: str


class GenerateResponse(BaseModel):
    items: list[GenerateItem]


load_dotenv()
app = FastAPI(title="AI SEO Writer API", version="1.0.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    try:
        config = WriterConfig.from_env()
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    items = []
    for idx in range(1, req.count + 1):
        content = run_pipeline(
            keyword=req.keyword,
            audience=req.audience,
            tone=req.tone,
            length=req.length,
            config=config,
            brand_name=req.brand,
            domain=req.domain,
        )
        items.append(GenerateItem(index=idx, content=content))

    return GenerateResponse(items=items)
