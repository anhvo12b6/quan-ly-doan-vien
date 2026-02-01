"""
Chatbot Blueprint
Chatbot tra cứu quy chế
"""
from flask import Blueprint

bp = Blueprint('chatbot', __name__)

from app.chatbot import routes
