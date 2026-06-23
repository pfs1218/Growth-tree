from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Habit, Checkin, Tree
from datetime import datetime

habit_bp = Blueprint('habit', __name__)


@habit_bp.route('', methods=['GET'])
@jwt_required()
def get_habits():
    user_id = int(get_jwt_identity())
    habits = Habit.query.filter_by(user_id=user_id).all()
    return jsonify({
        'habits': [habit.to_dict() for habit in habits]
    }), 200


@habit_bp.route('', methods=['POST'])
@jwt_required()
def create_habit():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': '习惯名称不能为空'}), 400
    
    habit = Habit(
        user_id=user_id,
        tree_id=data.get('tree_id'),
        title=data['title'],
        description=data.get('description', ''),
        frequency=data.get('frequency', 'daily'),
        experience_per_checkin=data.get('experience_per_checkin', 10)
    )
    db.session.add(habit)
    db.session.commit()
    
    return jsonify({
        'message': '习惯创建成功',
        'habit': habit.to_dict()
    }), 201


@habit_bp.route('/<int:habit_id>', methods=['PUT'])
@jwt_required()
def update_habit(habit_id):
    user_id = int(get_jwt_identity())
    habit = Habit.query.filter_by(id=habit_id, user_id=user_id).first()
    
    if not habit:
        return jsonify({'error': '习惯不存在'}), 404
    
    data = request.get_json()
    
    if 'title' in data:
        habit.title = data['title']
    if 'description' in data:
        habit.description = data['description']
    if 'frequency' in data:
        habit.frequency = data['frequency']
    if 'tree_id' in data:
        habit.tree_id = data['tree_id']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'habit': habit.to_dict()
    }), 200


@habit_bp.route('/<int:habit_id>', methods=['DELETE'])
@jwt_required()
def delete_habit(habit_id):
    user_id = int(get_jwt_identity())
    habit = Habit.query.filter_by(id=habit_id, user_id=user_id).first()
    
    if not habit:
        return jsonify({'error': '习惯不存在'}), 404
    
    db.session.delete(habit)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@habit_bp.route('/<int:habit_id>/checkin', methods=['POST'])
@jwt_required()
def checkin(habit_id):
    """打卡"""
    user_id = int(get_jwt_identity())
    habit = Habit.query.filter_by(id=habit_id, user_id=user_id).first()
    
    if not habit:
        return jsonify({'error': '习惯不存在'}), 404
    
    data = request.get_json() or {}
    
    # 创建打卡记录
    checkin_record = Checkin(
        habit_id=habit_id,
        user_id=user_id,
        note=data.get('note', '')
    )
    db.session.add(checkin_record)
    
    # 更新连续天数
    habit.check_and_update_streak()
    
    # 给关联的树添加经验
    if habit.tree_id:
        tree = Tree.query.get(habit.tree_id)
        if tree:
            exp_reward = int(habit.experience_per_checkin * (1 + habit.current_streak * 0.1))
            tree.add_experience(exp_reward)
            tree.energy = min(100, tree.energy + 5)
    
    db.session.commit()
    
    return jsonify({
        'message': f'打卡成功！连续 {habit.current_streak} 天',
        'habit': habit.to_dict(),
        'streak_bonus': f'+{int(habit.experience_per_checkin * (1 + habit.current_streak * 0.1))} 经验'
    }), 200


@habit_bp.route('/<int:habit_id>/checkins', methods=['GET'])
@jwt_required()
def get_checkins(habit_id):
    """获取打卡记录"""
    user_id = int(get_jwt_identity())
    habit = Habit.query.filter_by(id=habit_id, user_id=user_id).first()
    
    if not habit:
        return jsonify({'error': '习惯不存在'}), 404
    
    checkins = Checkin.query.filter_by(habit_id=habit_id).order_by(Checkin.created_at.desc()).limit(30).all()
    
    return jsonify({
        'checkins': [c.to_dict() for c in checkins]
    }), 200


@habit_bp.route('/streaks', methods=['GET'])
@jwt_required()
def get_all_streaks():
    """获取所有习惯的连续打卡信息"""
    user_id = int(get_jwt_identity())
    habits = Habit.query.filter_by(user_id=user_id).all()
    
    streaks = [{
        'habit_id': h.id,
        'title': h.title,
        'current_streak': h.current_streak,
        'longest_streak': h.longest_streak,
        'last_checkin': h.last_checkin.isoformat() if h.last_checkin else None
    } for h in habits]
    
    return jsonify({'streaks': streaks}), 200


@habit_bp.route('/today', methods=['GET'])
@jwt_required()
def get_today_habits():
    """获取今日应打卡的习惯"""
    user_id = int(get_jwt_identity())
    habits = Habit.query.filter_by(user_id=user_id).all()
    
    today = datetime.utcnow().date()
    
    today_habits = []
    for habit in habits:
        checked = habit.last_checkin == today if habit.last_checkin else False
        today_habits.append({
            **habit.to_dict(),
            'checked_today': checked
        })
    
    return jsonify({'habits': today_habits}), 200
