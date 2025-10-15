from fastapi import FastAPI,Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

data = [] #here we are using a python list to store data

# class Book(BaseModel):
#    id: int
#    title: str
#    author: str
#    publisher: str

# @app.post("/book")
# def add_book(book: Book):
#    data.append(book.model_dump())
#    return data

# @app.get("/list")
# def get_books():
#    return data

# @app.get("/book/{id}")
# def get_book(id: int):
#    if data[id] is None:
#       return JSONResponse(status_code=500, content={"error": "No book found"})
#    return data[id]

# @app.put("/book/{id}")
# def update_book(id: int, book: Book):
#    data[id-1] = book
#    return data

# @app.delete("/book/{id}")
# def delete_book(id: int):
#    data.pop(id-1)
#    return data

#SQLite integration
from sqlalchemy import create_engine

# SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
SQLALCHEMY_DATABASE_URL = (
    "mssql+pyodbc://localhost\\SQLEXPRESS/FASTapiTUT"
    "?driver=ODBC+Driver+17+for+SQL+Server"
    "&trusted_connection=yes"
)
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args = {"check_same_thread": False})

from sqlalchemy.orm import sessionmaker, Session
session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from sqlalchemy.ext.declarative import declarative_base
Base = declarative_base()

from sqlalchemy import Column, Integer, String
class Books(Base):
   __tablename__ = 'book'
   id = Column(Integer, primary_key=True, nullable=False)
   title = Column(String(50), unique=True)
   author = Column(String(50))
   publisher = Column(String(50))

#To Create the Table  
Base.metadata.create_all(bind=engine)

from typing import List
from pydantic import BaseModel, constr
class Book(BaseModel):
   id: int
   title: str
   author:str
   publisher: str
   class Config:
      orm_mode = True

def get_db():
   db = session()
   try:
      yield db
   finally:
      db.close()

@app.post('/add_new', response_model=Book)
def add_book(b1: Book, db: Session = Depends(get_db)):
   bk=Books(id=b1.id, title=b1.title, author=b1.author,publisher=b1.publisher)
   db.add(bk)
   db.commit()
   db.refresh(bk)
   return Books(**b1.model_dump())

@app.get('/list', response_model=List[Book])
def get_books(db: Session = Depends(get_db)):
   recs = db.query(Books).all()
   return recs

@app.get('/book/{id}', response_model=Book)
def get_book(id:int, db: Session = Depends(get_db)):
   return db.query(Books).filter(Books.id == id).first()

@app.put('/update/{id}', response_model=Book)
def update_book(id:int , book: Book, db: Session = Depends(get_db)):
   b1 = db.query(Books).filter(Books.id == id).first()
   b1.id = book.id
   b1.title = book.title
   b1.author = book.author
   b1.publisher = book.publisher
   db.commit()
   return db.query(Books).filter(Books.id == id).first()

@app.delete('/delete/{id}')
def del_book(id : int, db : Session = Depends(get_db)):
   try:
      db.query(Books).filter(Books.id == id).delete()
      db.commit()
   except Exception as e:
      raise Exception(e)
   return {"deletion" : "success"}  
