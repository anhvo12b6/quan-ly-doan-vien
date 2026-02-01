"""
Main Blueprint
Trang chủ và các route chung
"""
from flask import Blueprint

bp = Blueprint('main', __name__)

from app.main import routes
