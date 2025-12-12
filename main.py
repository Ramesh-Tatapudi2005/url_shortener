from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import SessionLocal, engine
from models import Base, UrlMapping, Click
from schemas import ShortenRequest, ShortenResponse, StatsResponse
from utils import encode_base62

from fastapi.responses import RedirectResponse


Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener Service")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/api/shorten", response_model=ShortenResponse)
def create_short_url(payload: ShortenRequest, request: Request, db: Session = Depends(get_db)):
    url = UrlMapping(original_url=str(payload.original_url))
    db.add(url)
    db.flush() 

    short_code = encode_base62(url.id)
    url.short_code = short_code

    db.commit()
    db.refresh(url)

    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/{short_code}"

    return ShortenResponse(
        short_code=short_code,
        original_url=url.original_url,
        short_url=short_url
    )



@app.get("/{short_code}")
def redirect_short_url(short_code: str, request: Request, db: Session = Depends(get_db)):
    url = db.query(UrlMapping).filter(UrlMapping.short_code == short_code).first()
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short code not found"
        )

    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    click = Click(
        url_id=url.id,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.add(click)
    db.commit()

    return RedirectResponse(
        url=url.original_url,
        status_code=status.HTTP_302_FOUND
    )


@app.get("/api/stats/{short_code}", response_model=StatsResponse)
def get_stats(short_code: str, db: Session = Depends(get_db)):
    url = db.query(UrlMapping).filter(UrlMapping.short_code == short_code).first()
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short code not found"
        )

    total_clicks = db.query(func.count(Click.id)).filter(Click.url_id == url.id).scalar() or 0

    return StatsResponse(
        short_code=url.short_code,
        original_url=url.original_url,
        created_at=url.created_at,
        total_clicks=total_clicks,
    )
