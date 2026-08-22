from fastapi import FastAPI
from app.routers import applications
from app.database import Base, engine
from app.models import JobApplication

Base.metadata.create_all(bind=engine)

app=FastAPI()
app.include_router(applications.router)

@app.get('/')
def health_check():
    return {"status": "ok"}
