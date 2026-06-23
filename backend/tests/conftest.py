import pytest
import uuid
from app import create_app, db
from app.models import User, Tree, Habit, Garden, Share, Weather, Goal, Checkin
from datetime import datetime, date, timedelta


@pytest.fixture(scope='function')
def app():
    """创建测试应用"""
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'test-secret-key'
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """测试客户端"""
    return app.test_client()


def get_auth_headers_for_user(app, user_id, username):
    """为指定用户生成认证头"""
    with app.app_context():
        # 使用用户ID创建token
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(user_id))
        return {'Authorization': f'Bearer {token}'}


@pytest.fixture(scope='function')
def auth_headers(client, app):
    """获取认证头 - 为测试用户生成token"""
    with app.app_context():
        # 清理可能存在的用户
        User.query.filter_by(email='test@example.com').delete()
        db.session.commit()
        
        user = User(username='testuser', email='test@example.com')
        user.set_password('123456')
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
        # 立即获取token
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(user_id))
        return {'Authorization': f'Bearer {token}'}


@pytest.fixture(scope='function')
def test_user(app):
    """创建测试用户"""
    with app.app_context():
        # 清理可能存在的用户
        User.query.filter_by(email='test@example.com').delete()
        db.session.commit()
        
        user = User(username='testuser', email='test@example.com')
        user.set_password('123456')
        db.session.add(user)
        db.session.commit()
        return user.id


@pytest.fixture(scope='function')
def test_tree(app, test_user):
    """创建测试树"""
    with app.app_context():
        tree = Tree(user_id=test_user, name='测试树', level=1, experience=0, energy=0, health=100)
        db.session.add(tree)
        db.session.commit()
        return tree.id


@pytest.fixture(scope='function')
def test_habit(app, test_user):
    """创建测试习惯"""
    with app.app_context():
        habit = Habit(user_id=test_user, title='早起', frequency='daily')
        db.session.add(habit)
        db.session.commit()
        return habit.id
