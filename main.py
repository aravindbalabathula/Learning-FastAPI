from fastapi import FastAPI,Path, HTTPException,Query
from fastapi.responses import JSONResponse
import json

from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal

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

