from fastapi import FastAPI,Path, HTTPException,Query
from fastapi.responses import JSONResponse
import json

from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional

class Patient(BaseModel):

    id : Annotated[str, Field(..., description='ID of the patient', examples = ['P001'])]
    name : Annotated[str, Field(..., description="Name of the patient")]
    city : Annotated[str, Field(..., description ="City u reside in")]
    age : Annotated[int, Field(..., gt=0, lt=120, description="Enter the age of the patient.")]
    gender : Annotated[Literal['male','feamle','others'], Field(..., description="enter your gender.")] 
    height : Annotated[float, Field(..., gt=0, description="enter the height of the patient")]
    weight : Annotated[float, Field(..., gt=0, description="enter the weight of the patient")]


    @computed_field
    @property
    def bmi(self) -> float:
        bmi = (self.weight)/(self.height**2)
        return bmi 
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'under weight'
        elif self.bmi < 30:
            return "normal"
        else:
            return "obtuse"
        
class Patient_update(BaseModel):
    name : Annotated[Optional[str], Field(description="Name of the patient", default=None)]
    city : Annotated[Optional[str], Field(description ="City u reside in", default=None)]
    age : Annotated[Optional[int], Field(gt=0, lt=120, description="Enter the age of the patient.", default=None)]
    gender : Annotated[Optional[Literal['male','feamle','others']], Field(description="enter your gender.", default=None)] 
    height : Annotated[Optional[float], Field(gt=0, description="enter the height of the patient", default=None)]
    weight : Annotated[Optional[float], Field(gt=0, description="enter the weight of the patient", default=None)]




app = FastAPI()

def load_data():
    with open("patient.json",'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patient.json','w') as f:
        json.dump(data,f)

@app.get("/")
def hello():
    return {"message" : "Hello world!"}

@app.get("/view")
def get_data():
    data = load_data()
    return data

@app.get("/patient_details/{p_id}")
def get_detail(p_id : str = Path(..., description= "Patient ID" , example="P003")):

    data = load_data()

    if p_id in data:
        return data[p_id]
    raise HTTPException(status_code=404 , detail="record not found")

@app.get("/sort")
def sort_patients(sort_by :str = Query(..., description="sort by height, weight ot bmi"), order :str = Query('asc', description="u need accending or decending")):

    fields = ["height","weight","bmi"]


    if sort_by not in fields:
        raise HTTPException(status_code=401 , detail=f"wrong inputs broo expected {fields}")
    if order not in ["asc","desc"]:
        raise HTTPException(status_code=401 , detail=f"malli wrong broo {order}")

    orders = False if order == 'asc' else True
    data = load_data()

    sorted_data = sorted(data.values(), key= lambda x: x.get(sort_by,0), reverse=orders)

    return sorted_data

@app.post("/create")
def creat_patient(patient: Patient):
    
    #first load the database
    data = load_data()

    #check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="this patient already exists bro!")
    
    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content={"details" : "the data hase bee savedd.!"})

@app.put("/edit/{patient_id}")
def  update_patient(patient_id : str , patient_update: Patient_update):
    
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=400 , detail={"detils" : "the id not exists in the DB"})
    
    existing_patient_info = data[patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key,value in  updated_patient_info.items():
        existing_patient_info[key] = value
    
    existing_patient_info['id'] = patient_id

    patient_pydantic_obj = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_obj.model_dump(exclude=['id'])


    data[patient_id] = existing_patient_info

    save_data(data)

    return JSONResponse(status_code=200, content={"deatails": "pattient updated suscess fully"})
    
@app.delete("/delete/{patient_id}")
def delete_patient(patient_id : str):
    
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=400, detail="endhi ro idhi patient e ledhu")
    
    new_dic = {}

    for key,value in data.items():
        if key == patient_id:
            continue 
        else:
            new_dic[key] = value 
    
    save_data(new_dic)

    raise JSONResponse(status_code=200, content={"details" : "executed suscessfully"})

