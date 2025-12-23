from fastapi import FastAPI, Depends, Request, Response
from fastapi.responses import PlainTextResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from auth import create_access_token, get_current_user
from services import MarketService

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="India Market Analyzer")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/token")
async def login():
    access_token = create_access_token(data={"sub": "guest_user"})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/analyze/{sector}", response_class=PlainTextResponse)
@limiter.limit("5/minute")
async def analyze_sector(
    request: Request, 
    sector: str, 
    user: str = Depends(get_current_user)
):
    try:
        raw_data = await MarketService.fetch_market_data(sector)
        report = await MarketService.analyze_with_gemini(sector, raw_data)
        return report
    except Exception as e:
        return f"Error processing analysis: {str(e)}"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)