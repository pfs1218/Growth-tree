from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Share, Like, Comment, User
from app.utils.redis_util import cache_ranking, get_cached_ranking, invalidate_ranking_cache

share_bp = Blueprint('share', __name__)


@share_bp.route('', methods=['GET'])
@jwt_required()
def get_shares():
    """获取分享列表（广场动态）"""
    user_id = int(get_jwt_identity())
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    shares = Share.query.order_by(Share.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'shares': [share.to_dict() for share in shares.items],
        'total': shares.total,
        'pages': shares.pages,
        'current_page': page
    }), 200


@share_bp.route('', methods=['POST'])
@jwt_required()
def create_share():
    """发布分享"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': '分享标题不能为空'}), 400
    
    share = Share(
        user_id=user_id,
        tree_id=data.get('tree_id'),
        title=data['title'],
        content=data.get('content', ''),
        image_url=data.get('image_url')
    )
    db.session.add(share)
    db.session.commit()
    
    # 新分享可能影响排行榜，清除缓存
    invalidate_ranking_cache()
    
    return jsonify({
        'message': '发布成功',
        'share': share.to_dict()
    }), 201


@share_bp.route('/<int:share_id>', methods=['GET'])
@jwt_required()
def get_share(share_id):
    """获取单个分享详情"""
    share = db.session.get(Share, share_id)
    
    if not share:
        return jsonify({'error': '分享不存在'}), 404
    
    # 获取评论
    comments = Comment.query.filter_by(share_id=share_id).order_by(Comment.created_at.desc()).all()
    
    # 检查当前用户是否点赞
    user_id = int(get_jwt_identity())
    is_liked = Like.query.filter_by(share_id=share_id, user_id=user_id).first() is not None
    
    return jsonify({
        'share': share.to_dict(),
        'comments': [c.to_dict() for c in comments],
        'is_liked': is_liked
    }), 200


@share_bp.route('/<int:share_id>', methods=['DELETE'])
@jwt_required()
def delete_share(share_id):
    """删除分享"""
    user_id = int(get_jwt_identity())
    share = Share.query.filter_by(id=share_id, user_id=user_id).first()
    
    if not share:
        return jsonify({'error': '分享不存在'}), 404
    
    db.session.delete(share)
    db.session.commit()
    
    # 删除分享可能影响排行榜，清除缓存
    invalidate_ranking_cache()
    
    return jsonify({'message': '删除成功'}), 200


@share_bp.route('/<int:share_id>/like', methods=['POST'])
@jwt_required()
def like_share(share_id):
    """点赞"""
    user_id = int(get_jwt_identity())
    share = db.session.get(Share, share_id)
    
    if not share:
        return jsonify({'error': '分享不存在'}), 404
    
    # 检查是否已点赞
    existing = Like.query.filter_by(share_id=share_id, user_id=user_id).first()
    
    if existing:
        # 取消点赞
        db.session.delete(existing)
        share.like_count = max(0, share.like_count - 1)
        liked = False
    else:
        # 添加点赞
        like = Like(share_id=share_id, user_id=user_id)
        db.session.add(like)
        share.like_count += 1
        liked = True
    
    db.session.commit()
    
    # 点赞变化影响排行榜，清除缓存
    invalidate_ranking_cache()
    
    return jsonify({
        'liked': liked,
        'like_count': share.like_count
    }), 200


@share_bp.route('/<int:share_id>/comment', methods=['POST'])
@jwt_required()
def add_comment(share_id):
    """添加评论"""
    user_id = int(get_jwt_identity())
    share = db.session.get(Share, share_id)
    
    if not share:
        return jsonify({'error': '分享不存在'}), 404
    
    data = request.get_json()
    
    if not data or not data.get('content'):
        return jsonify({'error': '评论内容不能为空'}), 400
    
    comment = Comment(
        share_id=share_id,
        user_id=user_id,
        content=data['content']
    )
    db.session.add(comment)
    
    share.comment_count += 1
    db.session.commit()
    
    return jsonify({
        'message': '评论成功',
        'comment': comment.to_dict()
    }), 201


@share_bp.route('/<int:share_id>/comments', methods=['GET'])
@jwt_required()
def get_comments(share_id):
    """获取评论列表"""
    share = db.session.get(Share, share_id)
    
    if not share:
        return jsonify({'error': '分享不存在'}), 404
    
    comments = Comment.query.filter_by(share_id=share_id).order_by(Comment.created_at.desc()).all()
    
    return jsonify({
        'comments': [c.to_dict() for c in comments]
    }), 200


@share_bp.route('/ranking', methods=['GET'])
@jwt_required()
def get_ranking():
    """获取热门成就排行榜"""
    limit = request.args.get('limit', 10, type=int)
    
    # 尝试从缓存获取
    cached = get_cached_ranking()
    if cached:
        return jsonify({'ranking': cached[:limit], 'cached': True}), 200
    
    # 按点赞数排序
    shares = Share.query.order_by(Share.like_count.desc()).limit(50).all()
    
    ranking = []
    for i, share in enumerate(shares):
        ranking.append({
            'rank': i + 1,
            **share.to_dict()
        })
    
    # 缓存结果（5分钟）
    cache_ranking(ranking, expire=300)
    
    return jsonify({'ranking': ranking[:limit], 'cached': False}), 200


@share_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_shares():
    """获取我的分享"""
    user_id = int(get_jwt_identity())
    
    shares = Share.query.filter_by(user_id=user_id).order_by(Share.created_at.desc()).all()
    
    return jsonify({
        'shares': [s.to_dict() for s in shares]
    }), 200
