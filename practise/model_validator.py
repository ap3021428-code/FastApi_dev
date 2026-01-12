from pydantic import BaseModel,EmailStr,AnyUrl,Field,field_validator,model_validator
from typing import List,Dict,Optional,Annotated

class Patient(BaseModel):
    # name:str
    name:str
    age:Optional[int]=None
    weight:float
    allergies:List[str]
    contact:Dict[str,str]
    email:EmailStr
    contact_details:Dict[str,str]

    @model_validator(mode='after')
    def validate_emergency_contact(cls,model):
        if model.age>60 and 'emergency' not in model.contact_details:
            raise ValueError("patient age more that 60 must can emgergeny number")
        else:
            model





def insert_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)        
    print("inserted")

def update_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)   
    print(patient.allergies)     
    print("update")    

patient_info={'name':'abhishek','age':65,'weight':30.6,'allergies':['dust','synos'],'contact':{'conatno':'9545'},'email':'ap@hdfc.com','contact_details':{'phone':'12565','emergency':'88888'}}

patient1=Patient(**patient_info)

# insert_patient_data(patient1)
update_patient_data(patient1)