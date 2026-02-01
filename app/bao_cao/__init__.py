"""
Báo cáo Blueprint
Báo cáo và Thống kê
"""
from flask import Blueprint

bp = Blueprint('bao_cao', __name__)

from app.bao_cao import routes
