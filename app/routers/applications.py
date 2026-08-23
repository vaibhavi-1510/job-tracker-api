from fastapi import APIRouter, HTTPException, status, Query, Depends
from app.schemas import *
from app import models
from app.models import JobApplication
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user


router = APIRouter(prefix='/applications', tags=['applications'])

@router.post('/', response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(application: JobApplicationCreate, db: Session=Depends(get_db), user: str = Depends(get_current_user)):
    data=application.model_dump(exclude={"salary_range"})
    if application.salary_range:
        data["salary_min_lpa"] = application.salary_range.min_lpa
        data["salary_max_lpa"] = application.salary_range.max_lpa
    db_app = models.JobApplication(**data)
    db.add(db_app)
    db.commit()
    db.refresh(db_app)
    return db_app


@router.get('/{application_id}', response_model=JobApplicationResponse)
def get_application(application_id:int, db: Session=Depends(get_db)):
    db_app = db.get(models.JobApplication, application_id)
    if db_app is None:
        raise HTTPException(status_code=404, detail='Application not found')
    return db_app


@router.patch('/{application_id}', response_model=JobApplicationResponse)
def update_application(application_id:int, application: JobApplicationUpdate, db: Session=Depends(get_db)):
    db_app = db.get(models.JobApplication, application_id)
    if db_app is None:
        raise HTTPException(status_code=404, detail='No such application found')
    data=application.model_dump(exclude_unset=True, exclude={"salary_range"})
    if application.salary_range:
        data["salary_min_lpa"] = application.salary_range.min_lpa
        data["salary_max_lpa"] = application.salary_range.max_lpa

    for key, value in data.items():
        setattr(db_app, key, value)

    db.commit()
    db.refresh(db_app)
    return db_app


@router.delete('/delete/{application_id}', status_code=status.HTTP_204_NO_CONTENT)
def deleted_application(application_id:int, db: Session=Depends(get_db)):
    db_app = db.get(models.JobApplication, application_id)
    if db_app is None:
        raise HTTPException(status_code=404, detail='No such application found')
    db.delete(db_app)
    db.commit()
    # return True


@router.get("/", response_model=list[JobApplicationResponse])
def list_applications(status: Status | None = None, company: str | None = None, limit: int = Query(10, le=100), 
                      offset: int = Query(0, ge=0), db:Session=Depends(get_db)):
    query = db.query(JobApplication)

    if status is not None:
        query = query.filter(JobApplication.status == status)

    if company is not None:
        query = query.filter(models.JobApplication.company.ilike(f"%{company}%"))

    return query.offset(offset).limit(limit).all()