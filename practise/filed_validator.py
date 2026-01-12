from pydantic import BaseModel,EmailStr,AnyUrl,Field,field_validator
from typing import List,Dict,Optional,Annotated

class Patient(BaseModel):
    # name:str
    name:str
    age:Optional[int]=None
    weight:float
    allergies:List[str]
    contact:Dict[str,str]
    email:EmailStr

    @field_validator('email')
    @classmethod
    def email_validator(cls,value):
        valid_domains=['hdfc.com','icic.com']
        domain_name=value.split('@')[-1]
           
        if domain_name not in valid_domains:
            raise ValueError("not a valid domain")
        else:
            value




def insert_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)        
    print("inserted")

def update_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)   
    print(patient.allergies)     
    print("update")    

patient_info={'name':'abhishek','age':30,'weight':30.6,'allergies':['dust','synos'],'contact':{'conatno':'9545'},'email':'ap@hdfc.com'}

patient1=Patient(**patient_info)

# insert_patient_data(patient1)
update_patient_data(patient1)