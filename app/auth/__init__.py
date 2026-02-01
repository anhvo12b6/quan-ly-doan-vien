"""
Authentication Blueprint
Xử lý đăng nhập, đăng xuất
"""
from flask import Blueprint

bp = Blueprint('auth', __name__)

from app.auth import routes
