from fastapi import APIRouter, HTTPException, status, Query, Depends
from app.schemas import *
from app import models
from app.models import JobApplication
from sqlalchemy.orm import Session
from app.database import get_db


router = APIRouter(prefix='/applications', tags=['applications'])

# db: dict[int: dict]={}
# next_id=1

#### This with memory

# @router.post('/', response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
# def create_application(application: JobApplicationCreate):
#     global next_id
#     data=application.model_dump()
#     data['id']=next_id
#     db[next_id]=data
#     data["debug_info"] = "created at 3pm" 
#     next_id+=1
#     return data


# @router.get('/{application_id}', response_model=JobApplicationResponse)
# def get_application(application_id:int):
#     if application_id not in db:
#         raise HTTPException(status_code=404, detail='Application not found')
#     return db[application_id]


# @router.patch('/update/{application_id}', response_model=JobApplicationResponse, status_code=status.HTTP_202_ACCEPTED)
# def update_application(application_id:int, application: JobApplicationUpdate):
#     if application_id not in db:
#         raise HTTPException(status_code=404, detail='No such application found')
#     updates = application.model_dump(exclude_unset=True) 
#     db[application_id].update(updates)
#     return db[application_id]


# @router.delete('/delete/{application_id}', status_code=status.HTTP_204_NO_CONTENT)
# def deleted_application(application_id:int):
#     if application_id not in db:
#         raise HTTPException(status_code=404, detail='No such application found')
#     del db[application_id]


# @router.get("/", response_model=list[JobApplicationResponse])
# def list_applications(status: Status | None = None, company: str | None = None, limit: int = Query(10, le=100), offset: int = Query(0, ge=0)):
#     results = list(db.values())

#     if status is not None:
#         results=[item for item in results if item['status']==status]

#     if company is not None:
#         results=[item for item in results if item['company']==company]

#     return results[offset : offset + limit]


#this for the database


@router.post('/', response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(application: JobApplicationCreate, db: Session=Depends(get_db)):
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


@router.patch('/update/{application_id}', response_model=JobApplicationResponse, status_code=status.HTTP_202_ACCEPTED)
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
def list_applications(status: Status | None = None, company: str | None = None, limit: int = Query(10, le=100), offset: int = Query(0, ge=0), db:Session=Depends(get_db)):
    query = db.query(JobApplication)

    if status is not None:
        query = query.filter(JobApplication.status == status)

    if company is not None:
        query = query.filter(models.JobApplication.company.ilike(f"%{company}%"))

    return query.offset(offset).limit(limit).all()