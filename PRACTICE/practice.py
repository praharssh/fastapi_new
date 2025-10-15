from pydantic import BaseModel
from typing import List,Dict,Optional

class Cart(BaseModel):
    user_id :  int
    items : List[str]
    quantities : Dict[str, int]

class BlogPost(BaseModel):
    title : str
    content : str
    image_url : Optional[str] = None


# Field Validations

from pydantic import Field

class Employee(BaseModel):
    id : int
    name : str = Field(
        ...,
        min_length=3,
        max_length=50,
        description='Employee Name',
        examples= ['John Doe']
    )
    department : Optional[str] = 'General'
    salary : float = Field(
        ...,
        ge=10000
    )

# class Product(BaseModel):
#     id: int
#     name: str
#     price: float
#     in_stock: bool
    
# Validators 

from pydantic import field_validator, model_validator, computed_field

class Userr(BaseModel):
    username : str

    @field_validator('username')
    def username_lenght(cls ,v):
        if len(v) < 4:
            raise ValueError("Username must be atleast 4 characters")
        return v
    
class SignupData(BaseModel):
    password : str
    confirm_password : str

    @model_validator(mode='after')
    def password_match(cls,values):
        if values.password != values.confirm_password :
            raise ValueError("Password does not match")
        return values
    
class Product(BaseModel):
    price : float
    quantity : int

    @computed_field
    @property
    def total_price(self) -> float: 
        return self.price * self.quantity
    

class Booking(BaseModel):
    user_id : int
    room_id: int
    nights : int = Field(
        ...,
        ge=1
    )
    rate_per_night : float

    @computed_field
    @property
    def total_amount(self) -> float:
        return self.nights * self.rate_per_night
    

#NESTED MODELS

class Address(BaseModel):
    street : str
    city : str
    postal_code : str

class User(BaseModel):
    id : int
    name :  str
    address : Address

class Comment(BaseModel):
    id : int
    content : str
    replies : Optional[List["Comment"]] = None

Comment.model_rebuild()  # V V Necessary when working with self referencing classes / forward referencing to the same class


address = Address(
    street='123 something',
    city='Valsad',
    postal_code='123456789'
)# Example

user =  User(
    id=1,
    name='My name',
    address= address
)

comment = Comment(
    id=1,
    content='First Comment',
    replies=[
        Comment(id=2,content='reply1'),
        Comment(id=3, content='reply2')
    ]
)


class Lessons(BaseModel):
    id: int
    title: str
    content : str

class Modules(BaseModel):
    id: int
    title : str
    description : str
    lessons : Optional[List['Lessons']] = None

class Course(BaseModel):
    id : int
    title : str
    description : str
    modules : Optional[List['Modules']] = None

# no need of model_rebuild here


#SERIALIZATION
from datetime import datetime

class Addresss(BaseModel):
    street : str
    city : str
    zip_code : str

from pydantic import ConfigDict

class Userrr(BaseModel):
    id :int
    name : str
    email : str
    is_active : bool=True
    created_at : datetime
    address : Addresss
    tags : List[str] = []

    model_config = ConfigDict(
        json_encoders={ datetime : lambda v: v.strftime('%d-%m-%Y %H:%M%S')}
    )

userr = Userrr(
    id=1,
    name='My name',
    email='myemail@gamil.com',
    created_at= datetime(2025,9,17, 12,35),
    address= Addresss(
        street='My street',
        city="my city",
        zip_code='123456'
    ),
)

#When using model_dump() expected output is in -> dict

# python_dict = userr.model_dump()
# print(python_dict)

# print("\n===============================================================================\n")
# #When using model_dump_json() expected output is in -> json

# python_json = userr.model_dump_json()
# print(python_json)


#FAST API +++ PYDANTIC DEMO

from fastapi import FastAPI, Depends
from pydantic import BaseModel, EmailStr

app = FastAPI()

class UserSignup(BaseModel):
    username: str
    email: EmailStr
    password : str

class Settings(BaseModel):
    app_name: str = "My app"
    admin_email: str = "admin@myapp.co"

def get_settings():
    return Settings()

@app.post('/signup')
def signup(user: UserSignup):
    return {'message': f'User {user.username} signed up successfully'}


@app.get('/settings')
def get_settings_endpoint(settings: Settings = Depends(get_settings)):
    return settings

# import pyodbc
# print(pyodbc.drivers())