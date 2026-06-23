"""用户资料模块测试"""
import pytest
from app import db
from app.models import User, Tree, Habit, Garden


class TestProfile:
    """个人资料测试"""
    
    def test_get_profile(self, client, auth_headers, app, test_user):
        """TC-PROFILE-001: 获取个人资料"""
        response = client.get('/api/user/profile', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'user' in data
        assert 'stats' in data
    
    def test_profile_stats_accuracy(self, client, auth_headers, app, test_user):
        """TC-PROFILE-002: 统计数据准确性"""
        with app.app_context():
            # 创建树
            tree = Tree(user_id=test_user, name='测试树')
            db.session.add(tree)
            
            # 创建习惯
            habit = Habit(user_id=test_user, title='测试习惯')
            db.session.add(habit)
            db.session.commit()
        
        response = client.get('/api/user/profile', headers=auth_headers)
        assert response.status_code == 200
        stats = response.get_json()['stats']
        assert stats['total_trees'] >= 1
    
    def test_update_username(self, client, auth_headers, app, test_user):
        """TC-PROFILE-003: 更新用户名"""
        response = client.put('/api/user/profile',
            headers=auth_headers,
            json={'username': 'newname'}
        )
        assert response.status_code == 200
        assert response.get_json()['user']['username'] == 'newname'
    
    def test_update_username_taken(self, client, auth_headers, app, test_user):
        """TC-PROFILE-004: 更新用户名 - 被占用"""
        with app.app_context():
            user2 = User(username='taken', email='taken@example.com')
            user2.set_password('123456')
            db.session.add(user2)
            db.session.commit()
        
        response = client.put('/api/user/profile',
            headers=auth_headers,
            json={'username': 'taken'}
        )
        assert response.status_code == 409
    
    def test_update_avatar(self, client, auth_headers, app, test_user):
        """TC-PROFILE-005: 更新头像"""
        response = client.put('/api/user/profile',
            headers=auth_headers,
            json={'avatar': '/avatar/custom.png'}
        )
        assert response.status_code == 200
        assert response.get_json()['user']['avatar'] == '/avatar/custom.png'


class TestUserStats:
    """用户统计测试"""
    
    def test_get_user_stats(self, client, auth_headers, app, test_user):
        """TC-PROFILE-006: 获取用户统计"""
        response = client.get('/api/user/stats', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'total_experience' in data
        assert 'tree_count' in data
        assert 'max_streak' in data
        assert 'total_checkins' in data
    
    def test_stats_no_trees(self, client, auth_headers, app, test_user):
        """TC-PROFILE-007: 无树用户统计"""
        with app.app_context():
            Tree.query.filter_by(user_id=test_user).delete()
            db.session.commit()
        
        response = client.get('/api/user/stats', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['total_experience'] == 0
        assert data['tree_count'] == 0
    
    def test_stats_no_habits(self, client, auth_headers, app, test_user):
        """TC-PROFILE-008: 无习惯用户统计"""
        with app.app_context():
            Habit.query.filter_by(user_id=test_user).delete()
            db.session.commit()
        
        response = client.get('/api/user/stats', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['max_streak'] == 0
        assert data['total_checkins'] == 0
