from pydantic import BaseModel,EmailStr,AnyUrl,Field,field_validator,model_validator
from typing import List,Dict,Optional,Annotated

class Patient(BaseModel):

    name : Annotated[str, Field(max_length=50, title="Name of the patient")]
    age : int 
    weight : Annotated[float, Field(gt=0, strict=True)] 
    married : Optional[bool] = False
    allergies : List[str]
    contacts : Dict[str,str]
    email : EmailStr
    linked_in : AnyUrl

class Patient1(BaseModel):

    name : str
    age : int 
    weight : float
    married : bool
    allergies : List[str]
    contacts : Dict[str,str]
    email : EmailStr

    @field_validator('email')
    @classmethod
    def email_validator(cls, value):
        valid_domain = ['hdfc.com', 'axis.com']
        domain_name = value[value.index("@")+1:]
        if domain_name not in valid_domain:
            raise ValueError('Not a valid domain') 
        else:
            return value
        
    @field_validator('name')
    @classmethod
    def lower_the_name(cls, value):
        return value[0].upper() + value[1:]
    

class Patient2(BaseModel):

    name : str
    email : EmailStr
    age : int 
    weight : float
    married : bool
    allergies : List[str]
    contacts : Dict[str,str]

    @model_validator(mode='after')
    def validate_emergency_contact(cls, model):
        if model.age>60 and 'emergency' not in model.contacts:
            raise ValueError("Bro please do smtg")
        return model






def insert_patient_data(patient: Patient2):

    print(patient.name)
    print(patient.age)
    print(patient.weight)
    print(patient.married)
    print(patient.allergies)
    print(patient.contacts)
    print("Data inserted sucessfully")

def update_patient_data(patient: Patient):

    print(patient.name)
    print(patient.age)
    print("Data updateed sucessfully")


data = {'name' : "nitish" , 'email' : 'abc@hdfc.com', 'age' : '70' , 'weight' : 34.8 , 'married' : False , 'allergies' : ["dust" , "pollen"] ,'contacts' : {'phone' : '35'} }

patient1 = Patient2(**data)

insert_patient_data(patient1)
