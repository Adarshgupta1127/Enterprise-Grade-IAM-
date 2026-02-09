from fastapi import FastAPI, Request
from app.middleware import rate_limit_middleware

app = FastAPI()

@app.middleware("http")
async def limiter(request: Request, call_next):
    await rate_limit_middleware(request)
    return await call_next(request)

@app.get("/ping")
def ping():
    return {"status": "ok"}
