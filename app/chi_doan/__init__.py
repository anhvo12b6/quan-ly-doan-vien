"""
Chi Đoàn Blueprint
Quản lý Chi đoàn
"""
from flask import Blueprint

bp = Blueprint('chi_doan', __name__)

from app.chi_doan import routes
