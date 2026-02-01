"""
Đoàn viên Blueprint
Quản lý Đoàn viên
"""
from flask import Blueprint

bp = Blueprint('doan_vien', __name__)

from app.doan_vien import routes
