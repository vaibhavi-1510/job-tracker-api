from fastapi import FastAPI
from app.routers import applications

app=FastAPI()
app.include_router(applications.router)

@app.get('/')
def health_check():
    return {"status": "ok"}
