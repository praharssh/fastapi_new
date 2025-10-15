from fastapi import FastAPI
from typing import List
from pydantic import BaseModel, Field

app = FastAPI()

class Student(BaseModel):
   id: int
   name :str = Field(..., title="name of student", max_length=10)
   subjects: List[str] = []

# data = {
#    'id': 1,
#    'name': 'Ravikumar',
#    'subjects': ["Eng", "Maths", "Sci"],
# }
# s1=Student(**data)
# print (s1)
# print(s1.model_dump())


# data = {
#    'id': [1,2],
#    'name': 'Ravikumar',
#    'subjects': ["Eng", "Maths", "Sci"],
# }
# s1=Student(**data)


# data = {
#    'id': 1,
#    'name': 'Ravikumar Sharma',
#    'subjects': ["Eng", "Maths", "Sci"],
# }
# s1=Student(**data)

from fastapi import FastAPI, Body
@app.post("/students")
async def student_data(name:str=Body(...),marks:int=Body(...)):
   return {"name":name,"marks": marks}


@app.post("/students/{college}")
async def student_dataa(college:str, age:int, student:Student):
   retval={"college":college, "age":age, **student.model_dump()}
   return retval



from fastapi.responses import HTMLResponse

@app.get("/hello/")
async def hello():
   ret='''
<html>
<body>
<h2>Hello World!</h2>
<h3>Welcome to FastAPI</h3>
</body>
</html>
'''
   return HTMLResponse(content=ret)


from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi.staticfiles import StaticFiles

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory='static'), name="static")

@app.get("/hello2/{name}", response_class=HTMLResponse)
async def hello0(request: Request, name:str):
   return templates.TemplateResponse("hello.html", {"request": request, "name":name})

#FORM TEMPLATE URL

@app.get("/login/", response_class=HTMLResponse)
async def login(request: Request):
   return templates.TemplateResponse("login.html", {"request": request})

#TO POST FORM DATA
from fastapi import Form

@app.post("/submit/")
async def submit(nm: str = Form(...), pwd: str = Form(...)):
   return {"username": nm}

#UPLOAD SITE
@app.get("/upload/", response_class=HTMLResponse)
async def upload(request: Request):
   return templates.TemplateResponse("upload.html", {"request": request})

#FILE UPLOAD LINK
from fastapi import File, UploadFile
import shutil,os

@app.post("/uploader/")
async def create_upload_file(file: UploadFile = File(...)):
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)  # Create the folder if it doesn't exist

    file_path = os.path.join(upload_dir, str(file.filename))
    
    with open(file_path, "wb") as buffer:
      shutil.copyfileobj(file.file, buffer)
    return {"filename": file.filename}

#COOKIE CREATION URL
from fastapi.responses import JSONResponse
@app.get("/cookie/")
def create_cookie():
   content = {"message": "cookie set"}
   response = JSONResponse(content=content)
   response.set_cookie(key="username", value="admin")
   return response

#READ COOKIE
from fastapi import FastAPI, Cookie
@app.get("/readcookie/")
async def read_cookie(username: str = Cookie(None)):
   return {"username": username}

#HEADAER READING
from fastapi import Header
from typing import Optional

@app.get("/headers/")
async def read_header(accept_language: Optional[str] = Header(None)):
   return {"Accept-Language": accept_language} 

#HEADER in RESPONSE
@app.get("/rspheader/")
def set_rsp_headers():
   content = {"message": "Hello World"}
   headers = {"X-Web-Framework": "FastAPI", "Content-Language": "en-US"}
   return JSONResponse(content=content, headers=headers)

#RESPONSE MODEL
class students(BaseModel):
   id: int
   name : Optional[str] = Field(None, title="name of student", max_length=10)
   marks: List[int] = []
   percent_marks: float

class percent(BaseModel):
   id:int
   name : Optional[str] = Field(None, title="name of student", max_length=10)
   percent_marks: float

@app.post("/marks", response_model=percent)
async def get_percent(s1:students):
   s1.percent_marks=sum(s1.marks)/len(s1.marks)
   return s1

#NESTED MODELS
from typing import Tuple

class supplier(BaseModel):
   supplierID:int
   supplierName:str
class product(BaseModel):
   productID:int
   prodname:str
   price:int
   supp:supplier
class customer(BaseModel):
   custID:int
   custname:str
   prod:Tuple[product]

@app.post('/invoice')
async def getInvoice(c1:customer):
   return c1

#DEPENDENCY INJECTION
from fastapi import Depends

# @app.get("/user/")
# async def user(id: str, name: str, age: int):
#    return {"id": id, "name": name, "age": age}
# @app.get("/admin/")
# async def admin(id: str, name: str, age: int):
#    return {"id": id, "name": name, "age": age}

# async def dependency(id: str, name: str, age: int):
#    return {"id": id, "name": name, "age": age}

# @app.get("/user/")
# async def user(dep: dict = Depends(dependency)):
#    return dep

class dependency:
   def __init__(self, id: str, name: str, age: int):
      self.id = id
      self.name = name
      self.age = age 

# @app.get("/user/")
# async def useer(dep: dependency = Depends(dependency)):
#    return dep
# @app.get("/admin/")
# async def admin(dep: dependency = Depends(dependency)):
#    return dep 

from fastapi import HTTPException

async def validate(dep: dependency = Depends(dependency)):
   if dep.age > 18:
      raise HTTPException(status_code=400, detail="You are not eligible")
   
@app.get("/user/", dependencies=[Depends(validate)])
async def user():
   return {"message": "You are eligible"}

