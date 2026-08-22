from sqlalchemy import Column, Integer, String, Date, Float
from app.database import Base


class JobApplication(Base):
    __tablename__ = 'applications'

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(100), nullable=False)
    role = Column(String(100), nullable=False)
    status = Column(String, nullable=False, default='applied')
    applied_date = Column(Date, nullable=False)
    salary_min_lpa = Column(Float, nullable=False)
    salary_max_lpa  = Column(Float, nullable=False)
    notes = Column(String, nullable= True)