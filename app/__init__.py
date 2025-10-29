from flask import Flask
from config import UPLOAD_FOLDER
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Import routes
from app import routes
