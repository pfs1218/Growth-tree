"""用户认证模块测试"""
import pytest
from app import db
from app.models import User


class TestAuthRegister:
    """用户注册测试"""
    
    def test_register_success(self, client):
        """TC-AUTH-001: 正常注册"""
        response = client.post('/api/auth/register', json={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': '123456'
        })
        assert response.status_code == 201
        data = response.get_json()
        assert 'access_token' in data
        assert data['user']['username'] == 'newuser'
        assert data['user']['email'] == 'new@example.com'
    
    def test_register_empty_username(self, client):
        """TC-AUTH-002: 用户名为空"""
        response = client.post('/api/auth/register', json={
            'username': '',
            'email': 'test@example.com',
            'password': '123456'
        })
        assert response.status_code == 400
        assert '用户名' in response.get_json()['error']
    
    def test_register_empty_email(self, client):
        """TC-AUTH-003: 邮箱为空"""
        response = client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': '',
            'password': '123456'
        })
        assert response.status_code == 400
        assert '用户名' in response.get_json()['error']
    
    def test_register_short_password(self, client):
        """TC-AUTH-004: 密码过短"""
        response = client.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': '123'
        })
        assert response.status_code == 400
        assert '密码长度' in response.get_json()['error']
    
    def test_register_duplicate_username(self, client, app):
        """TC-AUTH-005: 用户名已存在"""
        with app.app_context():
            user = User(username='existing', email='other@example.com')
            user.set_password('123456')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/api/auth/register', json={
            'username': 'existing',
            'email': 'new@example.com',
            'password': '123456'
        })
        assert response.status_code == 409
        assert '用户名已存在' in response.get_json()['error']
    
    def test_register_duplicate_email(self, client, app):
        """TC-AUTH-006: 邮箱已注册"""
        with app.app_context():
            user = User(username='other', email='taken@example.com')
            user.set_password('123456')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/api/auth/register', json={
            'username': 'newuser',
            'email': 'taken@example.com',
            'password': '123456'
        })
        assert response.status_code == 409
        assert '邮箱已被注册' in response.get_json()['error']
    
    def test_register_empty_body(self, client):
        """TC-AUTH-007: 请求体为空"""
        response = client.post('/api/auth/register', json={})
        assert response.status_code == 400
        assert '不能为空' in response.get_json()['error']


class TestAuthLogin:
    """用户登录测试"""
    
    def test_login_success(self, client, app):
        """TC-AUTH-008: 正常登录"""
        with app.app_context():
            user = User(username='loginuser', email='login@example.com')
            user.set_password('123456')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/api/auth/login', json={
            'username': 'loginuser',
            'password': '123456'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
        assert data['user']['username'] == 'loginuser'
    
    def test_login_wrong_password(self, client, app):
        """TC-AUTH-010: 密码错误"""
        with app.app_context():
            user = User(username='test', email='test@example.com')
            user.set_password('correctpassword')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/api/auth/login', json={
            'username': 'test',
            'password': 'wrongpassword'
        })
        assert response.status_code == 401
        assert '用户名或密码错误' in response.get_json()['error']
    
    def test_login_nonexistent_user(self, client):
        """TC-AUTH-009: 用户名不存在"""
        response = client.post('/api/auth/login', json={
            'username': 'nonexist',
            'password': '123456'
        })
        assert response.status_code == 401
        assert '用户名或密码错误' in response.get_json()['error']
    
    def test_login_empty_username(self, client):
        """TC-AUTH-011: 用户名为空"""
        response = client.post('/api/auth/login', json={
            'username': '',
            'password': '123456'
        })
        assert response.status_code == 400
    
    def test_login_empty_password(self, client, app):
        """TC-AUTH-012: 密码为空"""
        with app.app_context():
            user = User(username='test', email='test@example.com')
            user.set_password('123456')
            db.session.add(user)
            db.session.commit()
        
        response = client.post('/api/auth/login', json={
            'username': 'test',
            'password': ''
        })
        assert response.status_code == 400


class TestAuthLogout:
    """用户登出测试"""
    
    def test_logout(self, client, auth_headers):
        """TC-AUTH-013: 登出"""
        response = client.post('/api/auth/logout', headers=auth_headers)
        assert response.status_code == 200
        assert '登出成功' in response.get_json()['message']


class TestAuthMe:
    """获取当前用户测试"""
    
    def test_get_current_user(self, client, auth_headers):
        """TC-AUTH-014: 获取当前用户"""
        response = client.get('/api/auth/me', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['user']['username'] == 'testuser'
    
    def test_get_current_user_no_token(self, client):
        """TC-AUTH-015: 未认证访问"""
        response = client.get('/api/auth/me')
        assert response.status_code == 401
