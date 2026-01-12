#!/usr/bin/env python3
"""
Test script to check crawler functionality
"""

from app import app
from app.services import crawler_service

with app.app_context():
    print('Testing baidunews crawler:')
    results = crawler_service.run_crawler('baidunews', keyword='人工智能')
    for i, result in enumerate(results, 1):
        print(f'{i}. Title: {result.get("title")}, Source: {result.get("source")}')
    print('\nTesting baidusearch crawler:')
    results = crawler_service.run_crawler('baidusearch', keyword='人工智能')
    for i, result in enumerate(results, 1):
        print(f'{i}. Title: {result.get("title")}, Source: {result.get("source")}')