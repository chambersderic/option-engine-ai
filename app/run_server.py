'''Run FastApi server.
'''
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi_config import set_routes


load_dotenv()

app = FastAPI()

set_routes(app)
