from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Garden, Tree

garden_bp = Blueprint('garden', __name__)


@garden_bp.route('', methods=['GET'])
@jwt_required()
def get_garden():
    """获取用户的花园"""
    user_id = int(get_jwt_identity())
    
    garden = Garden.query.filter_by(user_id=user_id).first()
    
    if not garden:
        # 创建默认花园
        garden = Garden(user_id=user_id)
        db.session.add(garden)
        db.session.commit()
    
    # 获取所有树
    trees = Tree.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'garden': garden.to_dict(),
        'trees': [tree.to_dict() for tree in trees],
        'tree_count': len(trees)
    }), 200


@garden_bp.route('/layout', methods=['PUT'])
@jwt_required()
def update_layout():
    """更新花园布局"""
    user_id = int(get_jwt_identity())
    
    garden = Garden.query.filter_by(user_id=user_id).first()
    if not garden:
        garden = Garden(user_id=user_id)
        db.session.add(garden)
    
    data = request.get_json()
    
    if 'layout_json' in data:
        garden.layout_json = data['layout_json']
    
    db.session.commit()
    
    return jsonify({
        'message': '布局更新成功',
        'garden': garden.to_dict()
    }), 200


@garden_bp.route('/background', methods=['PUT'])
@jwt_required()
def update_background():
    """更换花园背景"""
    user_id = int(get_jwt_identity())
    
    garden = Garden.query.filter_by(user_id=user_id).first()
    if not garden:
        garden = Garden(user_id=user_id)
        db.session.add(garden)
    
    data = request.get_json()
    background = data.get('background', 'meadow')
    
    valid_backgrounds = ['meadow', 'beach', 'mountain', 'forest', 'desert']
    if background not in valid_backgrounds:
        return jsonify({'error': '无效的背景类型'}), 400
    
    garden.background = background
    db.session.commit()
    
    return jsonify({
        'message': '背景更换成功',
        'garden': garden.to_dict()
    }), 200


@garden_bp.route('/positions', methods=['PUT'])
@jwt_required()
def update_tree_positions():
    """批量更新树的位置"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or 'positions' not in data:
        return jsonify({'error': '位置数据不能为空'}), 400
    
    positions = data['positions']  # [{tree_id: 1, x: 100, y: 200}, ...]
    
    for pos in positions:
        tree = Tree.query.filter_by(id=pos['tree_id'], user_id=user_id).first()
        if tree:
            tree.position_x = pos.get('x', 0)
            tree.position_y = pos.get('y', 0)
    
    db.session.commit()
    
    trees = Tree.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        'message': '位置更新成功',
        'trees': [tree.to_dict() for tree in trees]
    }), 200


@garden_bp.route('/backgrounds', methods=['GET'])
@jwt_required()
def get_backgrounds():
    """获取可用的背景列表"""
    backgrounds = [
        {'id': 'meadow', 'name': '草地', 'preview': '🌿'},
        {'id': 'beach', 'name': '海滩', 'preview': '🏖️'},
        {'id': 'mountain', 'name': '山丘', 'preview': '⛰️'},
        {'id': 'forest', 'name': '森林', 'preview': '🌲'},
        {'id': 'desert', 'name': '沙漠', 'preview': '🏜️'}
    ]
    return jsonify({'backgrounds': backgrounds}), 200
