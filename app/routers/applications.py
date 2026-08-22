from fastapi import APIRouter, HTTPException, status, Query
from app.schemas import *

router = APIRouter(prefix='/applications', tags=['applications'])

db: dict[int: dict]={}
next_id=1

@router.post('/', response_model=JobApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(application: JobApplicationCreate):
    global next_id
    data=application.model_dump()
    data['id']=next_id
    db[next_id]=data
    data["debug_info"] = "created at 3pm" 
    next_id+=1
    return data


@router.get('/{application_id}', response_model=JobApplicationResponse)
def get_application(application_id:int):
    if application_id not in db:
        raise HTTPException(status_code=404, detail='Application not found')
    return db[application_id]


@router.patch('/update/{application_id}', response_model=JobApplicationResponse, status_code=status.HTTP_202_ACCEPTED)
def update_application(application_id:int, application: JobApplicationUpdate):
    if application_id not in db:
        raise HTTPException(status_code=404, detail='No such application found')
    updates = application.model_dump(exclude_unset=True) 
    db[application_id].update(updates)
    return db[application_id]


@router.delete('/delete/{application_id}', status_code=status.HTTP_204_NO_CONTENT)
def deleted_application(application_id:int):
    if application_id not in db:
        raise HTTPException(status_code=404, detail='No such application found')
    del db[application_id]


@router.get("/", response_model=list[JobApplicationResponse])
def list_applications(status: Status | None = None, company: str | None = None, limit: int = Query(10, le=100), offset: int = Query(0, ge=0)):
    results = list(db.values())

    if status is not None:
        results=[item for item in results if item['status']==status]

    if company is not None:
        results=[item for item in results if item['company']==company]

    return results[offset : offset + limit]