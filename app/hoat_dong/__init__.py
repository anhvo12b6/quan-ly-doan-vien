"""
Hoạt động Blueprint
Quản lý Hoạt động và Sinh hoạt
"""
from flask import Blueprint

bp = Blueprint('hoat_dong', __name__)

from app.hoat_dong import routes
