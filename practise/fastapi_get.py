from fastapi import FastAPI,Path,HTTPException
import json

from gg import BaseModel

app=FastAPI()
 

def load_data():
    with open('patient.json','r') as f:
        data=json.load(f)
    return data

@app.get("/")
def hellow():
    return {"message":"helllow to hospital"}


@app.get("/about")
def about():
    return {"about":"fully functioal api to manage hospital patients "}


@app.get("/views")
def views():
    data=load_data()
    return data

@app.get("/patient/{patient_id}")
def patient(patient_id:str=Path(...,description="ID of the patient in the DB ",example="P001")):

    data=load_data()

    if patient_id in data:
        return data[patient_id]
    
    raise HTTPException(404,detail="patient not found")
      

