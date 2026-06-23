from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Garden, Tree, Habit, Checkin

user_bp = Blueprint('user', __name__)


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    # 获取统计数据
    total_trees = Tree.query.filter_by(user_id=user_id).count()
    main_tree = Tree.query.filter_by(user_id=user_id, is_main=True).first()
    total_habits = Habit.query.filter_by(user_id=user_id).count()
    active_habits = Habit.query.filter(Habit.user_id == user_id, Habit.current_streak > 0).count()
    
    return jsonify({
        'user': user.to_dict(),
        'stats': {
            'total_trees': total_trees,
            'main_tree': main_tree.to_dict() if main_tree else None,
            'total_habits': total_habits,
            'active_habits': active_habits
        }
    }), 200


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if 'username' in data:
        # 检查用户名是否被占用
        existing = User.query.filter_by(username=data['username']).first()
        if existing and existing.id != user_id:
            return jsonify({'error': '用户名已被使用'}), 409
        user.username = data['username']
    
    if 'avatar' in data:
        user.avatar = data['avatar']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'user': user.to_dict()
    }), 200


@user_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user_id = int(get_jwt_identity())
    
    # 获取所有树的经验值总和
    trees = Tree.query.filter_by(user_id=user_id).all()
    total_experience = sum(tree.experience for tree in trees)
    
    # 获取所有习惯的连续天数统计
    habits = Habit.query.filter_by(user_id=user_id).all()
    max_streak = max([h.current_streak for h in habits], default=0)
    
    # 获取总打卡次数
    total_checkins = db.session.query(db.func.count(Checkin.id)).join(
        Habit, Checkin.habit_id == Habit.id
    ).filter(Habit.user_id == user_id).scalar() or 0
    
    return jsonify({
        'total_experience': total_experience,
        'tree_count': len(trees),
        'max_streak': max_streak,
        'total_checkins': total_checkins,
        'trees': [tree.to_dict() for tree in trees]
    }), 200
