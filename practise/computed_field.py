from pydantic import BaseModel,EmailStr,AnyUrl,Field,field_validator,model_validator,computed_field
from typing import List,Dict,Optional,Annotated

class Patient(BaseModel):
    # name:str
    name:str
    age:Optional[int]=None
    height:float
    weight:float
    allergies:List[str]
    contact:Dict[str,str]
    email:EmailStr
    contact_details:Dict[str,str]


    @computed_field
    @property
    def calculae_bmi(self) -> float:
        bmi=round(self.weight / (self.height ** 2),2)
        return bmi


def insert_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)        
    print("inserted")

def update_patient_data(patient:Patient):

    print(patient.name)
    print(patient.age)   
    print(patient.allergies)     
    print("update")    
    print('BMI',patient.calculae_bmi)  #we have to give the name of the function here where we are calculating bmi

patient_info={'name':'abhishek','age':65,'height':11.5,'weight':30.6,'allergies':['dust','synos'],'contact':{'conatno':'9545'},'email':'ap@hdfc.com','contact_details':{'phone':'12565','emergency':'88888'}}

patient1=Patient(**patient_info)

# insert_patient_data(patient1)
update_patient_data(patient1)