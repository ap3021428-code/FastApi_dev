


################################################################################################

from fastapi import FastAPI, Path, HTTPException, Depends , Query
from pydantic import BaseModel, Field
from typing import Optional, Literal
import logging

# security
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

# database
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from database import engine, get_db
from models import Base, Patient as PatientModel

# --------------------------------------------------
# LOGGING
# --------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("Patient_management_system api")

# --------------------------------------------------
# APP
# --------------------------------------------------
app = FastAPI()

# --------------------------------------------------
# CREATE TABLES ON STARTUP
# --------------------------------------------------
from sqlalchemy.exc import OperationalError
import time

@app.on_event("startup")
def wait_for_db():
    retries = 10
    while retries:
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database connected & tables ready")
            break
        except OperationalError:
            logger.warning("Waiting for MySQL...")
            retries -= 1
            time.sleep(3)

    if retries == 0:
        logger.error("Could not connect to MySQL")
        raise Exception("Database connection failed")


# --------------------------------------------------
# AUTH CONFIG
# --------------------------------------------------
SECRET_KEY = "CHANGE_THIS_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

fake_users_db = {
    "admin": {
        "username": "admin",
        "hashed_password": pwd_context.hash("admin123"),
        "role": "admin"
    }
}

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def authenticate_user(username: str, password: str):
    user = fake_users_db.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return None
    return user

def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

# --------------------------------------------------
# AUTH ENDPOINT
# --------------------------------------------------
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(
        data={"sub": user["username"], "role": user["role"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": token, "token_type": "bearer"}

# --------------------------------------------------
# SCHEMAS
# --------------------------------------------------
class PatientCreate(BaseModel):
    id: str = Field(..., example="P001")
    name: str
    city: str
    age: int = Field(gt=0, lt=120)
    gender: Literal["male", "female", "others"]
    height: float = Field(gt=0)
    weight: float = Field(gt=0)

class PatientUpdate(BaseModel):
    name: Optional[str]
    city: Optional[str]
    age: Optional[int] = Field(default=None, gt=0)
    gender: Optional[Literal["male", "female", "others"]]
    height: Optional[float] = Field(default=None, gt=0)
    weight: Optional[float] = Field(default=None, gt=0)

# --------------------------------------------------
# ROUTES
# --------------------------------------------------
@app.get("/")
def home(current_user: dict = Depends(get_current_user)):
    return {"message": "Welcome to Hospital API"}

# @app.get("/patients")
# def get_all_patients(db: Session = Depends(get_db)):
#     return db.query(PatientModel).all()

# Pagination implementation

# @app.get("/patients")
# def get_patients(
#     page: int = Query(1, ge=1),
#     limit: int = Query(5, le=100),
#     db: Session = Depends(get_db)
# ):
#     offset = (page - 1) * limit

#     patients = (
#         db.query(PatientModel)
#         .offset(offset)
#         .limit(limit)
#         .all()
#     )

#     return patients

@app.get("/patients")
def get_patients(
    page: int = Query(1, ge=1),
    limit: int = Query(5, le=100),
    sort_by:Literal["id","name","age","city","gender","height","weight"]=Query("id"),
    order:Literal["asc","desc"]=Query("asc"),
    db: Session = Depends(get_db)
):
    offset = (page - 1) * limit

    query=db.query(PatientModel)
    if order=="desc":
        query=query.order_by(desc(getattr(PatientModel,sort_by)))
    else:
        query=query.order_by(asc(getattr(PatientModel,sort_by)))

    patients = query.offset(offset).limit(limit).all()

    return patients


@app.get("/patients/{patient_id}")
def get_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(PatientModel).filter(PatientModel.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "Patient not found")
    return patient


from sqlalchemy.exc import IntegrityError, SQLAlchemyError  

@app.post("/patients", status_code=201)
def create_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        new_patient = PatientModel(**patient.dict())
        db.add(new_patient)
        db.commit()
        return {"message": "Patient created successfully"}

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Patient already exists")

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error")


@app.put("/patients/{patient_id}")
def update_patient(
    patient_id: str,
    updates: PatientUpdate,
    db: Session = Depends(get_db)
):
    patient = db.query(PatientModel).filter(PatientModel.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "Patient not found")

    for key, value in updates.dict(exclude_unset=True).items():
        setattr(patient, key, value)

    db.commit()
    return {"message": "Patient updated successfully"}

@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(PatientModel).filter(PatientModel.id == patient_id).first()
    if not patient:
        raise HTTPException(404, "Patient not found")

    db.delete(patient)
    db.commit()
    return {"message": "Patient deleted"}
