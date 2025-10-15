from fastapi import FastAPI

app = FastAPI()

@app.get('/hello')
async def hello():
    return "Welcome to Fast API"

@app.get('/hello/{name}')
async def hello_name(name : str):
    return f"Welcome to Fast API {name}"

import asyncio,time
@app.get("/")
async def home():
    await asyncio.sleep(10)  # non-blocking sleep
    # time.sleep(10)
    return {"message": "done after 10 secs"}

from fastapi import Path,Query

@app.get("/hellos/{name}/{age}")
async def hellos(name:str=Path(..., min_length=3, max_length=10), age:int = Path(..., ge=0, le=100), percent : float = Query(..., ge=75, le=100)):
   return {"name": name, "age":age}