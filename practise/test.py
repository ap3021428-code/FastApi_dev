from fastapi import FastAPI,Path,HTTPException,Depends
from pydantic import BaseModel,computed_field,field_validator,model_validator,Field
from typing import List,Dict,Annotated,Literal,Optional
import json 
from fastapi.responses import JSONResponse,FileResponse
import logging
import os
import logging

# security 
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from jose import JWTError,jwt
from datetime import datetime, timedelta

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("Patient_management_system api")

app=FastAPI()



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
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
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




class Patient(BaseModel):
    id:Annotated[str,Field(...,description='ID OF THE PATIENT',example='P001')]
    name:Annotated[str,Field(...,description="name of the patient")]
    city:Annotated[str,Field(...,description="where the patient is living")]
    age:Annotated[int,Field(...,gt=0,lt=120,description="age of patient")]
    gender:Annotated[Literal['male','female','others'],Field(...,description="gender of patient")]
    height:Annotated[float,Field(...,gt=0,description='height of patient')]
    weight:Annotated[float,Field(...,gt=0,description='weight of patient')]




    @computed_field
    @property
    def bmi(self) -> float:
        bmi=round(self.weight / (self.height ** 2),2)
        return bmi
    
    @computed_field
    @property
    def validator(self) ->str:
        if self.bmi < 18.5:
            return "Underweight"

        elif self.bmi < 20:
            return "Overweight"
        
        
        elif self.bmi < 30:
            return "Normal"
        
        else:
            return "Obese"
        
class PatientUpdate(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None,gt=0)]
    gender:Annotated[Literal['male','female','others'],Field(default=None)]
    hieght:Annotated[Optional[float],Field(default=None,gt=0)]
    weight:Annotated[Optional[float],Field(default=None,gt=0)]

# def load_data():
#     with open('patient.json','r') as f:
#         data=json.load(f)
#     return data


def load_data():
    try:
        logger.info("loading patient data from file")      
        if not os.path.exists("patient.json"):
            logger.warning("patient.json  is not found,returnin empty data ")
        with open('patient.json','r') as f:
            data=json.load(f)
        logger.info("patient data loaded succesfuly")
        return data 
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON format: {e}")
        return {}
    except Exception as e:
        logger.exception("Unexpected error while loading data")
        raise       
        


def save_data(data):

    try:
        logger.info("exporting loading to json file")
        if not os.path.exists("patient.json"):
            logger.warning("patient,json not found,not able to export data")

        with open('patient.json','w') as f:
            data=json.dump(data,f)
        logger.info("patient data export succesfly")
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON format: {e}")
        return {}
    except Exception as e:
        logger.exception("Unexpected error while loading data")
        raise       
           
    

@app.get("/")
def hellow(current_user: dict = Depends(get_current_user)):
    logger.info("home / endpoint is called ")
    return {"message":"helllow to hospital"}


@app.get("/about")
def about():
    logger.info("get /about endpoint is called ")
    return {"about":"fully functioal api to manage hospital patients "}


@app.get("/views")
def views():
    data=load_data()
    return data

@app.get("/patient/{patient_id}")
def patient(patient_id:str=Path(...,description="ID of the patient in the DB ",example="P001")):
    logger.info("get /patient endpoint is called ")

    data=load_data()

    if patient_id in data:
        logger.info(f"patient is found {patient_id}")
        return data[patient_id]
    logger.warning(f"patient id is not found {patient_id}")
    raise HTTPException(404,detail="patient not found")
    
      
@app.get("/.well-known/appspecific/com.chrome.devtools.json", include_in_schema=False)
async def chrome_devtools():
    return JSONResponse(content={})

@app.post("/create")
def create_patient(patient:Patient,urrent_user: dict = Depends(get_current_user)):
    logger.info("get /create endpoint is called ")
    data=load_data()
    #check patient if already exist
    if patient.id in data:
        logger.info("patient is already available")
        raise HTTPException(status_code=400,detail="patient is aleady available")
        
    
        #new patint add patient detail

    data[patient.id]=patient.model_dump(exclude=['id'])
    #save into json file 
    save_data(data)
    logger.info(f"Patient created successfully: patient_id={patient.id}")

    return JSONResponse(status_code=201,content={"messae":'patient created sucessfuly'})



@app.put("/edit/{patient_id}")
def update_patient(patient_id:str,patient_update:PatientUpdate):
    logger.info("put /edit endpoint is called")
    data=load_data()


    if patient_id not in data:
        logger.warning(f"{patient_id}patient is not found in json file ")
        raise HTTPException(status_code=404,detail="Patient not found")
    
    exisitng_data=data[patient_id]

    updated_patient_info=patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        exisitng_data[key]=value
     
    #existing patient info  ->pydantic object ->upate bmi+verdict
    exisitng_data['id']=patient_id
    patient_pydantic_obj=Patient(**exisitng_data)

    # pydantic object ->dict 
    exisitng_data=patient_pydantic_obj.model_dump(exclude='id')
    data[patient_id]=exisitng_data

    # save data
    save_data(data)
    
    logger.info(f"{patient_id} updated succefully ")
    return JSONResponse(status_code=200,content={'message':'message updated'})


@app.delete("/delete/{patient_id}")
def delete_patient(patient_id:str):
    data=load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail="patient not found")
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'Patient deleted' })





