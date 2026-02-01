"""
Đánh giá Blueprint
Đánh giá và Xếp loại Đoàn viên
"""
from flask import Blueprint

bp = Blueprint('danh_gia', __name__)

from app.danh_gia import routes
