from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Weather
from datetime import date
import random
from app.utils.redis_util import cache_weather, get_cached_weather

weather_bp = Blueprint('weather', __name__)


@weather_bp.route('', methods=['GET'])
@jwt_required()
def get_weather():
    """获取今日天气"""
    user_id = int(get_jwt_identity())
    today = date.today()
    
    # 尝试从缓存获取
    cached_data = get_cached_weather(user_id)
    if cached_data:
        return jsonify(cached_data), 200
    
    weather = Weather.query.filter_by(user_id=user_id, date=today).first()
    
    if not weather:
        # 生成新天气
        weather = generate_weather(user_id, today)
    
    # 获取明日预测
    tomorrow_weather = Weather.query.filter_by(user_id=user_id, date=today).first()
    
    response_data = {
        'weather': weather.to_dict(),
        'tomorrow': tomorrow_weather.to_dict() if tomorrow_weather else {
            'weather_type': 'cloudy',
            'icon': '🌤️',
            'name': '未知',
            'effect_multiplier': 1.0
        }
    }
    
    # 缓存结果（1小时）
    cache_weather(user_id, response_data, expire=3600)
    
    return jsonify(response_data), 200


@weather_bp.route('/forecast', methods=['GET'])
@jwt_required()
def get_forecast():
    """获取天气预报（未来7天）"""
    user_id = int(get_jwt_identity())
    today = date.today()
    
    weathers = Weather.query.filter(
        Weather.user_id == user_id,
        Weather.date >= today
    ).order_by(Weather.date).limit(7).all()
    
    return jsonify({
        'forecasts': [w.to_dict() for w in weathers]
    }), 200


def generate_weather(user_id, weather_date):
    """生成随机天气"""
    # 天气概率分布
    weather_weights = {
        'sunny': 0.25,   # 25%
        'cloudy': 0.35,  # 35%
        'rainy': 0.20,   # 20%
        'storm': 0.10,   # 10%
        'snow': 0.10    # 10%
    }
    
    # 按概率选择天气
    rand = random.random()
    cumulative = 0
    selected_weather = 'cloudy'
    
    for weather_type, weight in weather_weights.items():
        cumulative += weight
        if rand <= cumulative:
            selected_weather = weather_type
            break
    
    # 根据天气类型设置效果
    effects = {
        'sunny': 2.0,
        'cloudy': 1.0,
        'rainy': 1.5,
        'storm': 0.8,
        'snow': 0.9
    }
    
    weather = Weather(
        user_id=user_id,
        weather_type=selected_weather,
        effect_multiplier=effects[selected_weather],
        date=weather_date
    )
    db.session.add(weather)
    db.session.commit()
    
    return weather
