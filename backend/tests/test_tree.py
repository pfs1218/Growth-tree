"""成长树模块测试"""
import pytest
from app import db
from app.models import Tree, User, Weather
from datetime import date


class TestTreeCRUD:
    """树的CRUD测试"""
    
    def test_create_tree_success(self, client, auth_headers, app, test_user):
        """TC-TREE-001: 创建树 - 正常"""
        response = client.post('/api/tree', 
            headers=auth_headers,
            json={'name': '我的树', 'tree_type': 'default'}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['tree']['name'] == '我的树'
        assert data['tree']['is_main'] == True  # 第一棵自动设为主树
    
    def test_create_tree_no_name(self, client, auth_headers):
        """TC-TREE-002: 创建树 - 名称为空"""
        response = client.post('/api/tree',
            headers=auth_headers,
            json={'name': ''}
        )
        assert response.status_code == 400
        assert '不能为空' in response.get_json()['error']
    
    def test_create_tree_empty_body(self, client, auth_headers):
        """TC-TREE-003: 创建树 - 无请求体"""
        response = client.post('/api/tree',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 400
    
    def test_create_second_tree_main(self, client, auth_headers, app, test_user):
        """TC-TREE-004: 创建第二棵树"""
        # 创建第一棵
        with app.app_context():
            tree1 = Tree(user_id=test_user, name='第一棵', is_main=True)
            db.session.add(tree1)
            db.session.commit()
            tree1_id = tree1.id
        
        # 创建第二棵，设为主树
        response = client.post('/api/tree',
            headers=auth_headers,
            json={'name': '第二棵', 'is_main': True}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['tree']['is_main'] == True
        
        # 验证第一棵不再是主树
        with app.app_context():
            tree1_updated = db.session.get(Tree, tree1_id)
            assert tree1_updated.is_main == False
    
    def test_get_all_trees(self, client, auth_headers, app, test_user):
        """TC-TREE-005: 获取所有树"""
        with app.app_context():
            tree1 = Tree(user_id=test_user, name='树1')
            tree2 = Tree(user_id=test_user, name='树2')
            db.session.add_all([tree1, tree2])
            db.session.commit()
        
        response = client.get('/api/tree', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['trees']) == 2
    
    def test_get_single_tree(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-006: 获取单棵树"""
        response = client.get(f'/api/tree/{test_tree}', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['tree']['name'] == '测试树'
        assert 'goals' in data
    
    def test_get_nonexistent_tree(self, client, auth_headers):
        """TC-TREE-007: 获取不存在的树"""
        response = client.get('/api/tree/9999', headers=auth_headers)
        assert response.status_code == 404
    
    def test_update_tree_name(self, client, auth_headers, app, test_tree):
        """TC-TREE-008: 更新树名称"""
        response = client.put(f'/api/tree/{test_tree}',
            headers=auth_headers,
            json={'name': '新名称'}
        )
        assert response.status_code == 200
        assert response.get_json()['tree']['name'] == '新名称'
    
    def test_update_tree_position(self, client, auth_headers, app, test_tree):
        """TC-TREE-009: 更新树位置"""
        response = client.put(f'/api/tree/{test_tree}',
            headers=auth_headers,
            json={'position_x': 100, 'position_y': 200}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['tree']['position_x'] == 100
        assert data['tree']['position_y'] == 200
    
    def test_delete_tree(self, client, auth_headers, app, test_tree):
        """TC-TREE-010: 删除树"""
        response = client.delete(f'/api/tree/{test_tree}', headers=auth_headers)
        assert response.status_code == 200
        
        # 验证删除
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree is None
    
    def test_delete_other_user_tree(self, client, auth_headers):
        """TC-TREE-011: 删除他人的树"""
        response = client.delete('/api/tree/9999', headers=auth_headers)
        assert response.status_code == 404


class TestTreeWatering:
    """浇水功能测试"""
    
    def test_water_normal(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-012: 浇水 - 正常天气"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='cloudy', 
                           effect_multiplier=1.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['tree']['energy'] == 10  # 0 + 10
    
    def test_water_sunny(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-013: 浇水 - 晴天双倍"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='sunny',
                           effect_multiplier=2.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        # 10 * 2.0 = 20 经验
        assert '20' in data['message']
    
    def test_water_storm(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-014: 浇水 - 暴雨天气"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='storm',
                           effect_multiplier=0.8, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 400
        assert '暴雨' in response.get_json()['error']
    
    def test_water_nonexistent_tree(self, client, auth_headers):
        """TC-TREE-015: 浇水 - 不存在的树"""
        response = client.post('/api/tree/9999/water', headers=auth_headers)
        assert response.status_code == 404


class TestTreeGrowth:
    """树的成长机制测试"""
    
    def test_experience_level_up(self, client, auth_headers, app, test_tree):
        """TC-TREE-016: 经验累积升级"""
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            tree.experience = 90
            db.session.commit()
        
        # 浇水获得20经验，应该升到2级
        with app.app_context():
            weather = Weather(user_id=1, weather_type='sunny',
                           effect_multiplier=2.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.level >= 2
            assert tree.status in ['seed', 'sprout']
    
    def test_energy_cap_100(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-018: 能量上限100"""
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            tree.energy = 95
            db.session.commit()
            
            weather = Weather(user_id=test_user, weather_type='cloudy',
                           effect_multiplier=1.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.energy == 100
    
    def test_health_min_0(self, client, auth_headers, app, test_user, test_tree):
        """TC-TREE-019: 健康值下限0"""
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            tree.health = 3
            db.session.commit()
            
            weather = Weather(user_id=test_user, weather_type='storm',
                           effect_multiplier=0.8, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.health == 0
