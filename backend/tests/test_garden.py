"""花园管理模块测试"""
import pytest
from app import db
from app.models import Garden, Tree, User


class TestGarden:
    """花园测试"""
    
    def test_get_garden(self, client, auth_headers, app, test_user):
        """TC-GARDEN-001: 获取花园"""
        with app.app_context():
            garden = Garden(user_id=test_user, background='meadow')
            db.session.add(garden)
            db.session.commit()
        
        response = client.get('/api/garden', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'garden' in data
        assert 'trees' in data
    
    def test_get_garden_auto_create(self, client, auth_headers, app, test_user):
        """TC-GARDEN-002: 自动创建花园"""
        # 确保用户没有花园
        with app.app_context():
            Garden.query.filter_by(user_id=test_user).delete()
            db.session.commit()
        
        response = client.get('/api/garden', headers=auth_headers)
        assert response.status_code == 200
        
        with app.app_context():
            garden = Garden.query.filter_by(user_id=test_user).first()
            assert garden is not None
    
    def test_update_layout(self, client, auth_headers, app, test_user):
        """TC-GARDEN-003: 更新布局"""
        with app.app_context():
            garden = Garden(user_id=test_user)
            db.session.add(garden)
            db.session.commit()
        
        response = client.put('/api/garden/layout',
            headers=auth_headers,
            json={'layout_json': '{"items":[]}'}
        )
        assert response.status_code == 200
        assert 'items' in response.get_json()['garden']['layout_json']
    
    def test_update_background_valid(self, client, auth_headers, app, test_user):
        """TC-GARDEN-004: 更换背景 - 有效值"""
        with app.app_context():
            garden = Garden(user_id=test_user)
            db.session.add(garden)
            db.session.commit()
        
        response = client.put('/api/garden/background',
            headers=auth_headers,
            json={'background': 'beach'}
        )
        assert response.status_code == 200
        assert response.get_json()['garden']['background'] == 'beach'
    
    def test_update_background_invalid(self, client, auth_headers, app, test_user):
        """TC-GARDEN-005: 更换背景 - 无效值"""
        with app.app_context():
            garden = Garden(user_id=test_user)
            db.session.add(garden)
            db.session.commit()
        
        response = client.put('/api/garden/background',
            headers=auth_headers,
            json={'background': 'invalid'}
        )
        assert response.status_code == 400
        assert '无效' in response.get_json()['error']
    
    def test_get_backgrounds(self, client, auth_headers):
        """TC-GARDEN-006: 获取背景列表"""
        response = client.get('/api/garden/backgrounds', headers=auth_headers)
        assert response.status_code == 200
        backgrounds = response.get_json()['backgrounds']
        assert len(backgrounds) == 5
        assert any(b['id'] == 'meadow' for b in backgrounds)
    
    def test_update_tree_positions(self, client, auth_headers, app, test_user, test_tree):
        """TC-GARDEN-007: 批量更新树位置"""
        response = client.put('/api/garden/positions',
            headers=auth_headers,
            json={'positions': [{'tree_id': test_tree, 'x': 100, 'y': 200}]}
        )
        assert response.status_code == 200
        
        with app.app_context():
            tree = db.session.get(Tree, test_tree)
            assert tree.position_x == 100
            assert tree.position_y == 200
    
    def test_update_positions_empty_data(self, client, auth_headers, app, test_user):
        """TC-GARDEN-008: 批量更新 - 空数据"""
        with app.app_context():
            garden = Garden(user_id=test_user)
            db.session.add(garden)
            db.session.commit()
        
        response = client.put('/api/garden/positions',
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 400
        assert '不能为空' in response.get_json()['error']
    
    def test_garden_tree_count(self, client, auth_headers, app, test_user):
        """TC-GARDEN-010: 花园树数量统计"""
        with app.app_context():
            garden = Garden(user_id=test_user)
            db.session.add(garden)
            
            for i in range(3):
                tree = Tree(user_id=test_user, name=f'树{i}')
                db.session.add(tree)
            db.session.commit()
        
        response = client.get('/api/garden', headers=auth_headers)
        assert response.status_code == 200
        assert response.get_json()['tree_count'] == 3
