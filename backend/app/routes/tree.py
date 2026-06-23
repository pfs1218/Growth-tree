from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Tree, Goal, Weather
from datetime import datetime, date
import random

tree_bp = Blueprint('tree', __name__)


@tree_bp.route('', methods=['GET'])
@jwt_required()
def get_trees():
    user_id = int(get_jwt_identity())
    trees = Tree.query.filter_by(user_id=user_id).all()
    return jsonify({
        'trees': [tree.to_dict() for tree in trees]
    }), 200


@tree_bp.route('/<int:tree_id>', methods=['GET'])
@jwt_required()
def get_tree(tree_id):
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    goals = Goal.query.filter_by(tree_id=tree_id).all()
    
    return jsonify({
        'tree': tree.to_dict(),
        'goals': [goal.to_dict() for goal in goals]
    }), 200


@tree_bp.route('', methods=['POST'])
@jwt_required()
def create_tree():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '树名称不能为空'}), 400
    
    name = data.get('name', '我的成长树')
    tree_type = data.get('tree_type', 'default')
    is_main = data.get('is_main', False)
    
    # 如果是主树，先取消其他主树
    if is_main:
        Tree.query.filter_by(user_id=user_id, is_main=True).update({'is_main': False})
    
    tree = Tree(
        user_id=user_id,
        name=name,
        tree_type=tree_type,
        is_main=is_main or Tree.query.filter_by(user_id=user_id).count() == 0
    )
    db.session.add(tree)
    db.session.commit()
    
    return jsonify({
        'message': '创建成功',
        'tree': tree.to_dict()
    }), 201


@tree_bp.route('/<int:tree_id>', methods=['PUT'])
@jwt_required()
def update_tree(tree_id):
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    data = request.get_json()
    
    if 'name' in data:
        tree.name = data['name']
    if 'position_x' in data:
        tree.position_x = data['position_x']
    if 'position_y' in data:
        tree.position_y = data['position_y']
    if 'is_main' in data and data['is_main']:
        # 取消其他主树
        Tree.query.filter_by(user_id=user_id, is_main=True).update({'is_main': False})
        tree.is_main = True
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功',
        'tree': tree.to_dict()
    }), 200


@tree_bp.route('/<int:tree_id>', methods=['DELETE'])
@jwt_required()
def delete_tree(tree_id):
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    db.session.delete(tree)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200


@tree_bp.route('/<int:tree_id>/water', methods=['POST'])
@jwt_required()
def water_tree(tree_id):
    """浇水操作"""
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    # 获取今日天气
    today = date.today()
    weather = Weather.query.filter_by(user_id=user_id, date=today).first()
    
    if not weather:
        # 生成默认天气
        weather_types = ['sunny', 'cloudy', 'cloudy', 'cloudy', 'rainy']
        weather_type = random.choice(weather_types)
        effect = 1.0
        if weather_type == 'sunny':
            effect = 2.0
        elif weather_type == 'rainy':
            effect = 1.5
        elif weather_type == 'storm':
            effect = 0.8
        elif weather_type == 'snow':
            effect = 0.9
        
        weather = Weather(user_id=user_id, weather_type=weather_type, effect_multiplier=effect, date=today)
        db.session.add(weather)
    
    # 检查天气影响
    if weather.weather_type == 'storm':
        # 暴雨天气，健康值下降
        tree.health = max(0, tree.health - 5)
        db.session.commit()
        return jsonify({
            'error': '暴雨天气，无法浇水！',
            'weather': weather.to_dict(),
            'tree': tree.to_dict()
        }), 400
    
    # 计算经验奖励
    base_exp = 10
    exp_reward = int(base_exp * weather.effect_multiplier)
    
    # 添加经验
    tree.add_experience(exp_reward)
    tree.energy = min(100, tree.energy + 10)
    
    db.session.commit()
    
    return jsonify({
        'message': f'浇水成功！获得 {exp_reward} 经验值',
        'weather': weather.to_dict(),
        'tree': tree.to_dict()
    }), 200


# 目标相关路由
@tree_bp.route('/<int:tree_id>/goals', methods=['GET'])
@jwt_required()
def get_goals(tree_id):
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    goals = Goal.query.filter_by(tree_id=tree_id).order_by(Goal.priority, Goal.created_at).all()
    
    return jsonify({
        'goals': [goal.to_dict() for goal in goals]
    }), 200


@tree_bp.route('/<int:tree_id>/goals', methods=['POST'])
@jwt_required()
def create_goal(tree_id):
    user_id = int(get_jwt_identity())
    tree = Tree.query.filter_by(id=tree_id, user_id=user_id).first()
    
    if not tree:
        return jsonify({'error': '树不存在'}), 404
    
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': '目标标题不能为空'}), 400
    
    goal = Goal(
        tree_id=tree_id,
        user_id=user_id,
        title=data['title'],
        description=data.get('description', ''),
        priority=data.get('priority', 2),
        experience_reward=data.get('experience_reward', 50)
    )
    db.session.add(goal)
    db.session.commit()
    
    return jsonify({
        'message': '目标创建成功',
        'goal': goal.to_dict()
    }), 201


@tree_bp.route('/goals/<int:goal_id>/complete', methods=['PUT'])
@jwt_required()
def complete_goal(goal_id):
    user_id = int(get_jwt_identity())
    goal = Goal.query.filter_by(id=goal_id, user_id=user_id).first()
    
    if not goal:
        return jsonify({'error': '目标不存在'}), 404
    
    if goal.status == 'completed':
        return jsonify({'error': '目标已完成'}), 400
    
    goal.status = 'completed'
    goal.completed_at = datetime.utcnow()
    
    # 给树添加经验
    tree = Tree.query.get(goal.tree_id)
    if tree:
        tree.add_experience(goal.experience_reward)
        tree.energy = min(100, tree.energy + 20)
    
    db.session.commit()
    
    return jsonify({
        'message': f'目标完成！获得 {goal.experience_reward} 经验值',
        'goal': goal.to_dict(),
        'tree': tree.to_dict() if tree else None
    }), 200


@tree_bp.route('/goals/<int:goal_id>', methods=['DELETE'])
@jwt_required()
def delete_goal(goal_id):
    user_id = int(get_jwt_identity())
    goal = Goal.query.filter_by(id=goal_id, user_id=user_id).first()
    
    if not goal:
        return jsonify({'error': '目标不存在'}), 404
    
    db.session.delete(goal)
    db.session.commit()
    
    return jsonify({'message': '目标删除成功'}), 200
