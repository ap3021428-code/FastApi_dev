# from pydantic import BaseModel,EmailStr,AnyUrl,Field
# from typing import List,Dict,Optional,Annotated

# class Patient(BaseModel):
#     # name:str
#     name:Annotated[str,Field(title='name of the patient',description="give the name of patient",max_length=20)]
#     # name:str=Field(max_length=10)
#     age:Optional[int]=None
#     weight:float=Field(gt=30,lt=31)
#     allergies:List[str]
#     contact:Dict[str,str]
#     email:EmailStr

# def insert_patient_data(patient:Patient):

#     print(patient.name)
#     print(patient.age)        
#     print("inserted")

# def update_patient_data(patient:Patient):

#     print(patient.name)
#     print(patient.age)   
#     print(patient.allergies)     
#     print("update")    

# patient_info={'name':'abhishek','age':30,'weight':30.6,'allergies':['dust','synos'],'contact':{'conatno':'9545'},'email':'ap@gmail.com'}

# patient1=Patient(**patient_info)

# # insert_patient_data(patient1)
# update_patient_data(patient1)


from pydantic import BaseModel,EmailStr,AnyUrl,Field,field_validator,model_validator,computed_field
from typing import List,Dict,Optional,Annotated

class Patient(BaseModel):
    # name:str
    name:Annotated[str,Field(title='name of the patient',description="give the name of patient",max_length=20)]
    # name:str=Field(max_length=10)
    age:Optional[int]=None
    weight:float=Field(gt=30,lt=31)
    allergies:List[str]
    contact:Dict[str,str]
    email:EmailStr


    @field_validator('email')
    @classmethod
    def email_validator(cls,value):
        valid_domain=['hdfc.com','google.com']
        data=value.split('@')[-1]

        if data in valid_domain:
            return data
        else:
            raise ValueError("email is not valid")
        

    @model_validator(mode='after')
    def validate_emegrncy_contact(cls,model):
        if model.age>50 and 'emrgency' not in model.contact:
            raise ValueError("emegeceny contact is mandatory for for age more that 50")
        else:
            return model
        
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
    print(patient.email)    
    print("update")    

patient_info={'name':'abhishek','age':30,'weight':30.6,'allergies':['dust','synos'],'contact':{'conatno':'9545','emrgency':'9568'},'email':'ap@hdfc.com'}

patient1=Patient(**patient_info)

# insert_patient_data(patient1)
update_patient_data(patient1)

