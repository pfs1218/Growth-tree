"""习惯追踪模块测试"""
import pytest
from app import db
from app.models import Habit, Tree, User, Checkin
from datetime import datetime, date, timedelta


class TestHabitCRUD:
    """习惯CRUD测试"""
    
    def test_create_habit_success(self, client, auth_headers):
        """TC-HABIT-001: 创建习惯 - 正常"""
        response = client.post('/api/habit',
            headers=auth_headers,
            json={'title': '早起', 'frequency': 'daily'}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['habit']['title'] == '早起'
        assert data['habit']['current_streak'] == 0
    
    def test_create_habit_with_tree(self, client, auth_headers, app, test_user):
        """TC-HABIT-002: 创建习惯 - 关联树"""
        with app.app_context():
            tree = Tree(user_id=test_user, name='测试树')
            db.session.add(tree)
            db.session.commit()
            tree_id = tree.id
        
        response = client.post('/api/habit',
            headers=auth_headers,
            json={'title': '早起', 'tree_id': tree_id}
        )
        assert response.status_code == 201
        assert response.get_json()['habit']['tree_id'] == tree_id
    
    def test_create_habit_no_title(self, client, auth_headers):
        """TC-HABIT-003: 创建习惯 - 标题为空"""
        response = client.post('/api/habit',
            headers=auth_headers,
            json={'title': ''}
        )
        assert response.status_code == 400
    
    def test_create_habit_empty_body(self, client, auth_headers):
        """TC-HABIT-004: 创建习惯 - 无请求体"""
        response = client.post('/api/habit',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 400
    
    def test_get_all_habits(self, client, auth_headers, app, test_user):
        """TC-HABIT-005: 获取所有习惯"""
        with app.app_context():
            h1 = Habit(user_id=test_user, title='习惯1', frequency='daily')
            h2 = Habit(user_id=test_user, title='习惯2', frequency='weekly')
            db.session.add_all([h1, h2])
            db.session.commit()
        
        response = client.get('/api/habit', headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()['habits']) == 2
    
    def test_update_habit(self, client, auth_headers, app, test_habit):
        """TC-HABIT-006: 更新习惯"""
        response = client.put(f'/api/habit/{test_habit}',
            headers=auth_headers,
            json={'title': '新名称', 'frequency': 'weekly'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['habit']['title'] == '新名称'
        assert data['habit']['frequency'] == 'weekly'
    
    def test_delete_habit(self, client, auth_headers, app, test_habit):
        """TC-HABIT-007: 删除习惯"""
        response = client.delete(f'/api/habit/{test_habit}', headers=auth_headers)
        assert response.status_code == 200
        
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            assert habit is None
    
    def test_delete_nonexistent_habit(self, client, auth_headers):
        """TC-HABIT-008: 删除不存在的习惯"""
        response = client.delete('/api/habit/9999', headers=auth_headers)
        assert response.status_code == 404


class TestHabitCheckin:
    """打卡功能测试"""
    
    def test_checkin_first_time(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-009: 打卡 - 首次打卡"""
        response = client.post(f'/api/habit/{test_habit}/checkin', 
            headers=auth_headers,
            json={'note': '今天完成了'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['habit']['current_streak'] == 1
    
    def test_checkin_consecutive(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-010: 打卡 - 连续打卡"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.current_streak = 5
            habit.last_checkin = date.today() - timedelta(days=1)
            db.session.commit()
        
        # 连续打卡
        response = client.post(f'/api/habit/{test_habit}/checkin', 
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 200
        assert response.get_json()['habit']['current_streak'] == 6
    
    def test_checkin_streak_broken(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-011: 打卡 - 连续中断"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.current_streak = 10
            habit.last_checkin = date.today() - timedelta(days=3)  # 3天前
            db.session.commit()
        
        response = client.post(f'/api/habit/{test_habit}/checkin',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 200
        assert response.get_json()['habit']['current_streak'] == 1
    
    def test_checkin_today_already_checked(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-012: 打卡 - 今日已打卡"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.current_streak = 5
            habit.last_checkin = date.today()  # 今天已打卡
            db.session.commit()
        
        response = client.post(f'/api/habit/{test_habit}/checkin',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 200
        # 连续天数不应增加
        assert response.get_json()['habit']['current_streak'] == 5
    
    def test_checkin_experience_reward(self, client, auth_headers, app, test_user, test_habit, test_tree):
        """TC-HABIT-013: 打卡 - 经验奖励"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.tree_id = test_tree
            habit.experience_per_checkin = 10
            habit.current_streak = 5
            habit.last_checkin = date.today() - timedelta(days=1)
            db.session.commit()
            
            tree = db.session.get(Tree, test_tree)
            tree.experience = 0
            tree.level = 1
            db.session.commit()
        
        response = client.post(f'/api/habit/{test_habit}/checkin',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 200
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            # 打卡后 current_streak 从5变成6，奖励 = 10 * (1 + 6 * 0.1) = 16
            assert tree.experience == 16
    
    def test_checkin_tree_energy(self, client, auth_headers, app, test_user, test_habit, test_tree):
        """TC-HABIT-014: 打卡 - 关联树获得能量"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.tree_id = test_tree
            habit.last_checkin = date.today() - timedelta(days=1)
            db.session.commit()
            
            tree = db.session.get(Tree, test_tree)
            tree.energy = 90
            db.session.commit()
        
        response = client.post(f'/api/habit/{test_habit}/checkin',
            headers=auth_headers,
            json={}
        )
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.energy == 95
    
    def test_get_checkins(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-015: 获取打卡记录"""
        with app.app_context():
            for i in range(5):
                checkin = Checkin(habit_id=test_habit, user_id=test_user, note=f'打卡{i}')
                db.session.add(checkin)
            db.session.commit()
        
        response = client.get(f'/api/habit/{test_habit}/checkins', headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()['checkins']) == 5
    
    def test_longest_streak_update(self, client, auth_headers, app, test_user, test_habit):
        """TC-HABIT-018: 最长连续记录更新"""
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            habit.current_streak = 5
            habit.longest_streak = 5
            habit.last_checkin = date.today() - timedelta(days=1)
            db.session.commit()
        
        response = client.post(f'/api/habit/{test_habit}/checkin',
            headers=auth_headers,
            json={}
        )
        
        with app.app_context():
            habit = db.session.get(Habit, test_habit)
            assert habit.longest_streak == 6


class TestHabitStats:
    """习惯统计测试"""
    
    def test_get_all_streaks(self, client, auth_headers, app, test_user):
        """TC-HABIT-016: 获取所有连续天数"""
        with app.app_context():
            h1 = Habit(user_id=test_user, title='习惯1', current_streak=5, longest_streak=10)
            h2 = Habit(user_id=test_user, title='习惯2', current_streak=3, longest_streak=3)
            db.session.add_all([h1, h2])
            db.session.commit()
        
        response = client.get('/api/habit/streaks', headers=auth_headers)
        assert response.status_code == 200
        streaks = response.get_json()['streaks']
        assert len(streaks) == 2
    
    def test_get_today_habits(self, client, auth_headers, app, test_user):
        """TC-HABIT-017: 获取今日习惯"""
        with app.app_context():
            h1 = Habit(user_id=test_user, title='习惯1')
            h2 = Habit(user_id=test_user, title='习惯2', last_checkin=date.today())
            db.session.add_all([h1, h2])
            db.session.commit()
        
        response = client.get('/api/habit/today', headers=auth_headers)
        assert response.status_code == 200
        habits = response.get_json()['habits']
        # 检查 checked_today 标记
        assert any(h['title'] == '习惯2' and h['checked_today'] == True for h in habits)
