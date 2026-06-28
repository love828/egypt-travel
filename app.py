#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Egypt Travel - 埃及旅游信息网站
含景点介绍、B站视频、浏览时长记录
"""

import os
import sys
from datetime import datetime, timedelta
import uuid

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, make_response
)
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class VisitRecord(db.Model):
    __tablename__ = 'visit_record'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(64), nullable=False, index=True)
    page = db.Column(db.String(50), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_seconds = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'session_id': self.session_id,
            'page': self.page,
            'started_at': self.started_at.strftime('%Y-%m-%d %H:%M:%S'),
            'total_seconds': self.total_seconds,
        }


# ---------------------------------------------------------------------------
# App Setup
# ---------------------------------------------------------------------------

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'egypt-travel-secret-2024')

# 确保 instance 目录存在（Railway 上目录可能不存在）
instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
os.makedirs(instance_path, exist_ok=True)

# SQLite 数据库路径（生产环境使用绝对路径）
db_path = os.environ.get(
    'DATABASE_URL',
    'sqlite:///' + os.path.join(instance_path, 'egypt_travel.db').replace('\\', '/')
)
app.config['SQLALCHEMY_DATABASE_URI'] = db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# 确保响应使用 UTF-8
@app.after_request
def fix_encoding(response):
    content_type = response.content_type or ''
    if 'charset' not in content_type and 'text/' in content_type:
        response.content_type = content_type + '; charset=utf-8'
    return response


def get_or_create_session():
    """获取或创建 session_id"""
    session_id = request.cookies.get('egypt_session_id')
    if not session_id:
        session_id = str(uuid.uuid4())
    return session_id


# ---------------------------------------------------------------------------
# Routes - Pages
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    session_id = get_or_create_session()
    resp = make_response(render_template('index.html'))
    resp.set_cookie('egypt_session_id', session_id, max_age=86400 * 365)
    return resp


@app.route('/cairo')
def cairo():
    return render_template('cairo.html')


@app.route('/aswan')
def aswan():
    return render_template('aswan.html')


@app.route('/luxor')
def luxor():
    return render_template('luxor.html')


@app.route('/redsea')
def redsea():
    return render_template('redsea.html')


# ---------------------------------------------------------------------------
# Routes - Tracking API
# ---------------------------------------------------------------------------

@app.route('/api/start_viewing', methods=['POST'])
def start_viewing():
    """开始浏览页面"""
    data = request.get_json()
    session_id = get_or_create_session()
    page = data.get('page', 'unknown')

    record = VisitRecord(
        session_id=session_id,
        page=page,
        started_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        total_seconds=0,
        is_active=True,
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({'record_id': record.id, 'session_id': session_id})


@app.route('/api/heartbeat', methods=['POST'])
def heartbeat():
    """心跳更新浏览时长"""
    data = request.get_json()
    session_id = data.get('session_id')
    page = data.get('page')
    seconds = data.get('seconds', 0)

    # 查找当前活跃记录
    record = VisitRecord.query.filter_by(
        session_id=session_id, page=page, is_active=True
    ).order_by(VisitRecord.started_at.desc()).first()

    if record:
        record.total_seconds += seconds
        record.updated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'status': 'ok', 'total': record.total_seconds})

    return jsonify({'status': 'error', 'message': 'no active record'}), 404


@app.route('/api/end_viewing', methods=['POST'])
def end_viewing():
    """结束浏览"""
    data = request.get_json()
    session_id = data.get('session_id')
    page = data.get('page')

    records = VisitRecord.query.filter_by(
        session_id=session_id, page=page, is_active=True
    ).all()

    for record in records:
        record.is_active = False
        if record.total_seconds == 0:
            elapsed = (datetime.utcnow() - record.started_at).total_seconds()
            record.total_seconds = int(elapsed)
    db.session.commit()

    return jsonify({'status': 'ok'})


# ---------------------------------------------------------------------------
# Routes - Stats (查看浏览统计)
# ---------------------------------------------------------------------------

@app.route('/stats')
def stats():
    """查看所有浏览记录"""
    # 按session分组统计
    from sqlalchemy import func

    sessions = db.session.query(
        VisitRecord.session_id,
        func.sum(VisitRecord.total_seconds).label('total_time'),
        func.count(VisitRecord.id).label('page_count'),
        func.min(VisitRecord.started_at).label('first_visit'),
    ).group_by(VisitRecord.session_id).order_by(
        func.min(VisitRecord.started_at).desc()
    ).all()

    # 按页面统计
    page_stats = db.session.query(
        VisitRecord.page,
        func.count(VisitRecord.id).label('views'),
        func.sum(VisitRecord.total_seconds).label('total_time'),
    ).group_by(VisitRecord.page).order_by(
        func.sum(VisitRecord.total_seconds).desc()
    ).all()

    # 总览
    total_visits = VisitRecord.query.count()
    total_time_all = db.session.query(
        func.sum(VisitRecord.total_seconds)
    ).scalar() or 0

    # 最近7天趋势
    week_ago = datetime.utcnow() - timedelta(days=7)
    daily_stats = db.session.query(
        func.date(VisitRecord.started_at).label('day'),
        func.count(VisitRecord.id).label('views'),
        func.sum(VisitRecord.total_seconds).label('total_time'),
    ).filter(VisitRecord.started_at >= week_ago
    ).group_by(func.date(VisitRecord.started_at)
    ).order_by(func.date(VisitRecord.started_at).desc()).all()

    return render_template(
        'stats.html',
        sessions=sessions,
        page_stats=page_stats,
        total_visits=total_visits,
        total_time_all=total_time_all,
        daily_stats=daily_stats,
    )


# ---------------------------------------------------------------------------
# Entry
# ---------------------------------------------------------------------------

# Railway 启动时 gunicorn 会 import 这个模块，需要确保数据库已创建
try:
    with app.app_context():
        db.create_all()
        print('  ✅ 数据库初始化成功', flush=True)
except Exception as e:
    print(f'  ⚠️ 数据库初始化警告: {e}', flush=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    print('=' * 50)
    print('  埃及旅游信息网站已启动！')
    print(f'  访问地址: http://127.0.0.1:{port}')
    print(f'  统计面板: http://127.0.0.1:{port}/stats')
    print(f'  数据库: {app.config["SQLALCHEMY_DATABASE_URI"]}')
    print(f'  Python: {sys.version}')
    print('=' * 50)
    app.run(debug=debug, host='0.0.0.0', port=port)
