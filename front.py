import asyncio
from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import re

FRONT_ADDRESS="localhost"
FRONT_PORT=8001

app = FastAPI()
templates = Jinja2Templates(directory="templates")

async def start():
    from uvicorn import Config, Server
    config = Config(app=app, host=FRONT_ADDRESS, port=FRONT_PORT)
    server = Server(config)
    await server.serve()

@app.get("/")
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})
