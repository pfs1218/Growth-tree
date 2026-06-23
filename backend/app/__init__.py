from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import redis
from config import Config
from app.utils.redis_util import init_redis, get_redis

db = SQLAlchemy()
jwt = JWTManager()
redis_client = None


def create_app(config_name=None):
    global redis_client
    
    app = Flask(__name__)
    
    if config_name == 'testing':
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['JWT_SECRET_KEY'] = 'test-secret-key'
        app.config['SECRET_KEY'] = 'test-secret-key'
    else:
        app.config.from_object(Config)
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # 初始化 Redis (仅在非测试模式)
    if config_name != 'testing':
        try:
            redis_client = redis.Redis(
                host=Config.REDIS_HOST,
                port=Config.REDIS_PORT,
                db=Config.REDIS_DB,
                decode_responses=True
            )
            redis_client.ping()
            # 初始化 Redis 工具模块
            init_redis(app, redis_client)
            print(f"Redis 连接成功: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
            
            # 注册 JWT 黑名单检查回调
            from app.utils.redis_util import is_token_blacklisted
            @jwt.token_in_blocklist_loader
            def check_if_token_revoked(jwt_header, jwt_payload):
                jti = jwt_payload['jti']
                return is_token_blacklisted(jti)
            
            @jwt.revoked_token_loader
            def revoked_token_callback(jwt_header, jwt_payload):
                return jsonify({'error': 'Token 已失效，请重新登录'}), 401
            
        except Exception as e:
            print(f"Redis 连接失败: {e}")
            redis_client = None
            init_redis(app, None)
    else:
        init_redis(app, None)
    
    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.tree import tree_bp
    from app.routes.habit import habit_bp
    from app.routes.garden import garden_bp
    from app.routes.share import share_bp
    from app.routes.weather import weather_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(tree_bp, url_prefix='/api/tree')
    app.register_blueprint(habit_bp, url_prefix='/api/habit')
    app.register_blueprint(garden_bp, url_prefix='/api/garden')
    app.register_blueprint(share_bp, url_prefix='/api/share')
    app.register_blueprint(weather_bp, url_prefix='/api/weather')
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
    
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'message': 'Growth Tree API is running'}
    
    return app
