from pydantic import model_validator,field_validator,BaseModel
from typing import List,Dict



class Address(BaseModel):
    city_name:str
    state:str
    pincode:str

class Patient(BaseModel):
    name:str
    lastname:str
    address:Address


addreess_info={'city_name':'wani','state':'maha','pincode':'45656'}
Address1=Address(**addreess_info)




patient_info={'name':'abhishek','lastname':'patil','address':Address1}
patient1=Patient(**patient_info)

def show_patient(patient:Patient):
    print(patient.name)
    print(patient.lastname)
    print(patient.address)


# show_patient(patient1)
# print(patient1)
# print(patient1.address.city_name)
# temp=patient1.model_dump(include=['name'])   #to export as python(dict)
# temp=patient1.model_dump(exclude=['name'])
temp=patient1.model_dump(exclude={'address':['state','pincode']})  #aals we have exclude_unset
print("printing_temp",temp)
print(type(temp))

temp2=patient1.model_dump_json() # to export as json 
print("prinintg_Temp2",temp2,type(temp2))






