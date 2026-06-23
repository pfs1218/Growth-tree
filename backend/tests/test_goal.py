"""目标管理模块测试"""
import pytest
from app import db
from app.models import Goal, Tree, User


class TestGoalCRUD:
    """目标CRUD测试"""
    
    def test_create_goal_success(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-001: 创建目标 - 正常"""
        response = client.post(f'/api/tree/{test_tree}/goals',
            headers=auth_headers,
            json={
                'title': '完成作业',
                'description': '数学练习册',
                'priority': 1
            }
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['goal']['title'] == '完成作业'
        assert data['goal']['priority'] == 1
        assert data['goal']['status'] == 'pending'
    
    def test_create_goal_no_title(self, client, auth_headers, test_tree):
        """TC-GOAL-002: 创建目标 - 标题为空"""
        response = client.post(f'/api/tree/{test_tree}/goals',
            headers=auth_headers,
            json={'title': ''}
        )
        assert response.status_code == 400
        assert '不能为空' in response.get_json()['error']
    
    def test_create_goal_empty_body(self, client, auth_headers, test_tree):
        """TC-GOAL-003: 创建目标 - 无标题"""
        response = client.post(f'/api/tree/{test_tree}/goals',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 400
    
    def test_create_goal_tree_not_exist(self, client, auth_headers):
        """TC-GOAL-004: 创建目标 - 树不存在"""
        response = client.post('/api/tree/9999/goals',
            headers=auth_headers,
            json={'title': '测试'}
        )
        assert response.status_code == 404
    
    def test_get_goals(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-005: 获取目标列表"""
        with app.app_context():
            g1 = Goal(tree_id=test_tree, user_id=test_user, title='目标1', priority=3)
            g2 = Goal(tree_id=test_tree, user_id=test_user, title='目标2', priority=1)
            db.session.add_all([g1, g2])
            db.session.commit()
        
        response = client.get(f'/api/tree/{test_tree}/goals', headers=auth_headers)
        assert response.status_code == 200
        goals = response.get_json()['goals']
        # 按优先级排序，priority=1应该在前面
        assert goals[0]['priority'] == 1
    
    def test_complete_goal(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-006: 完成目标"""
        with app.app_context():
            goal = Goal(tree_id=test_tree, user_id=test_user, title='待完成目标')
            db.session.add(goal)
            db.session.commit()
            goal_id = goal.id
        
        response = client.put(f'/api/tree/goals/{goal_id}/complete', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['goal']['status'] == 'completed'
        assert data['goal']['completed_at'] is not None
    
    def test_complete_already_completed_goal(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-007: 完成目标 - 已完成"""
        from datetime import datetime
        with app.app_context():
            goal = Goal(tree_id=test_tree, user_id=test_user, title='已完成目标', 
                       status='completed', completed_at=datetime.utcnow())
            db.session.add(goal)
            db.session.commit()
            goal_id = goal.id
        
        response = client.put(f'/api/tree/goals/{goal_id}/complete', headers=auth_headers)
        assert response.status_code == 400
        assert '已完成' in response.get_json()['error']
    
    def test_complete_nonexistent_goal(self, client, auth_headers):
        """TC-GOAL-008: 完成目标 - 目标不存在"""
        response = client.put('/api/tree/goals/9999/complete', headers=auth_headers)
        assert response.status_code == 404
    
    def test_complete_goal_tree_energy(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-009: 完成目标 - 增加能量"""
        with app.app_context():
            goal = Goal(tree_id=test_tree, user_id=test_user, title='目标')
            tree = db.session.get(Tree, test_tree)
            tree.energy = 80
            db.session.add(goal)
            db.session.commit()
            goal_id = goal.id
        
        response = client.put(f'/api/tree/goals/{goal_id}/complete', headers=auth_headers)
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.energy == 100  # 80 + 20，上限100
    
    def test_delete_goal(self, client, auth_headers, app, test_user, test_tree):
        """TC-GOAL-010: 删除目标"""
        with app.app_context():
            goal = Goal(tree_id=test_tree, user_id=test_user, title='待删除')
            db.session.add(goal)
            db.session.commit()
            goal_id = goal.id
        
        response = client.delete(f'/api/tree/goals/{goal_id}', headers=auth_headers)
        assert response.status_code == 200
        
        with app.app_context():
            goal = db.session.get(Goal, goal_id)
            assert goal is None
    
    def test_delete_other_user_goal(self, client, auth_headers):
        """TC-GOAL-011: 删除他人的目标"""
        response = client.delete('/api/tree/goals/9999', headers=auth_headers)
        assert response.status_code == 404
