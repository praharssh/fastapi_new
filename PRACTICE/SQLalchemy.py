from typing import List
from typing import Optional
from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

class Base(DeclarativeBase):
     pass

class User(Base):
     __tablename__ = "user_account"

     id: Mapped[int] = mapped_column(primary_key=True)
     name: Mapped[str] = mapped_column(String(30))
     fullname: Mapped[Optional[str]]

     addresses: Mapped[List["Address"]] = relationship(
         back_populates="user", cascade="all, delete-orphan"
     )

     def __repr__(self) -> str:
         return f"User(id={self.id!r}, name={self.name!r}, fullname={self.fullname!r})"

class Address(Base):
     __tablename__ = "address"

     id: Mapped[int] = mapped_column(primary_key=True)
     email_address: Mapped[str]
     user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))

     user: Mapped["User"] = relationship(back_populates="addresses")

     def __repr__(self) -> str:
         return f"Address(id={self.id!r}, email_address={self.email_address!r})"

from fastapi import FastAPI,Depends

from sqlalchemy import create_engine

SQLALCHEMY_DATABASE_URL = (
    "mssql+pyodbc://localhost\\SQLEXPRESS/FASTapiTUT"
    "?driver=ODBC+Driver+17+for+SQL+Server"
    "&trusted_connection=yes"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args = {"check_same_thread": False})

from sqlalchemy.orm import sessionmaker, Session
session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

from pydantic import BaseModel
from typing import List, Optional

class Usr(BaseModel):
    id : int
    name : str
    fullname : Optional[str]
    addresses : Optional[List["Addrs"]] = []
    class Config:
      orm_mode = True

class Addrs(BaseModel):
    id : int
    email_address : str
    user_id : int

    class Config:
      orm_mode = True

# Resolve forward references
Addrs.model_rebuild()

def get_db():
   db = session()
   try:
      yield db
   finally:
      db.close()

app = FastAPI()

@app.post('/add_new', response_model=Usr)
def add_user(b1: Usr, db: Session = Depends(get_db)):
    user = User(
        id=b1.id,
        name=b1.name,
        fullname=b1.fullname,
        addresses=[
            Address(
                id=addr.id,
                email_address=addr.email_address,
                user_id=addr.user_id
            ) for addr in b1.addresses or []
        ]
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.get('/list', response_model=List[Usr])
def get_users(db: Session = Depends(get_db)):
   recs = db.query(User).all()
   return recs

@app.get('/addressanduserlist', response_model=List[Addrs])
def get_addressanduserlist(db: Session = Depends(get_db)):
    recs = db.query(Address).all()
    return recs

@app.put('/update/{id}',response_model=Usr)
def update_user(id:int , u1: Usr, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == id).first()
    user.id = u1.id
    user.name = u1.name
    user.fullname = u1.fullname
    db.commit()
    return db.query(User).filter(User.id == id).first()
