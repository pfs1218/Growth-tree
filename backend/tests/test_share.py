"""社交分享模块测试"""
import pytest
from app import db
from app.models import Share, Like, Comment, User


class TestShare:
    """分享测试"""
    
    def test_create_share_success(self, client, auth_headers):
        """TC-SHARE-001: 发布分享 - 正常"""
        response = client.post('/api/share',
            headers=auth_headers,
            json={
                'title': '我的树长大了！',
                'content': '今天升到3级了'
            }
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data['share']['title'] == '我的树长大了！'
    
    def test_create_share_with_tree(self, client, auth_headers, app, test_user, test_tree):
        """TC-SHARE-002: 发布分享 - 关联树"""
        response = client.post('/api/share',
            headers=auth_headers,
            json={'title': '分享', 'tree_id': test_tree}
        )
        assert response.status_code == 201
        assert response.get_json()['share']['tree_id'] == test_tree
    
    def test_create_share_no_title(self, client, auth_headers):
        """TC-SHARE-003: 发布分享 - 无标题"""
        response = client.post('/api/share',
            headers=auth_headers,
            json={'content': '内容'}
        )
        assert response.status_code == 400
        assert '标题' in response.get_json()['error']
    
    def test_get_shares(self, client, auth_headers, app, test_user):
        """TC-SHARE-004: 获取分享列表"""
        with app.app_context():
            for i in range(5):
                share = Share(user_id=test_user, title=f'分享{i}')
                db.session.add(share)
            db.session.commit()
        
        response = client.get('/api/share', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'shares' in data
        assert 'total' in data
        assert len(data['shares']) == 5
    
    def test_get_share_detail(self, client, auth_headers, app, test_user):
        """TC-SHARE-005: 获取分享详情"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        response = client.get(f'/api/share/{share_id}', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'share' in data
        assert 'comments' in data
        assert 'is_liked' in data
    
    def test_get_nonexistent_share(self, client, auth_headers):
        """TC-SHARE-006: 获取不存在的分享"""
        response = client.get('/api/share/9999', headers=auth_headers)
        assert response.status_code == 404
    
    def test_delete_own_share(self, client, auth_headers, app, test_user):
        """TC-SHARE-007: 删除分享 - 自己的"""
        with app.app_context():
            share = Share(user_id=test_user, title='待删除')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        response = client.delete(f'/api/share/{share_id}', headers=auth_headers)
        assert response.status_code == 200
        
        with app.app_context():
            share = db.session.get(Share, share_id)
            assert share is None
    
    def test_delete_other_share(self, client, auth_headers):
        """TC-SHARE-008: 删除分享 - 他人的"""
        response = client.delete('/api/share/9999', headers=auth_headers)
        assert response.status_code == 404


class TestLike:
    """点赞测试"""
    
    def test_like_share(self, client, auth_headers, app, test_user):
        """TC-SHARE-009: 点赞 - 首次点赞"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        response = client.post(f'/api/share/{share_id}/like', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['liked'] == True
        assert data['like_count'] == 1
    
    def test_unlike_share(self, client, auth_headers, app, test_user):
        """TC-SHARE-010: 点赞 - 取消点赞"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        # 点赞
        client.post(f'/api/share/{share_id}/like', headers=auth_headers)
        
        # 取消点赞
        response = client.post(f'/api/share/{share_id}/like', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['liked'] == False
        assert data['like_count'] == 0


class TestComment:
    """评论测试"""
    
    def test_add_comment(self, client, auth_headers, app, test_user):
        """TC-SHARE-012: 评论 - 正常"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        response = client.post(f'/api/share/{share_id}/comment',
            headers=auth_headers,
            json={'content': '太棒了！'}
        )
        assert response.status_code == 201
        assert response.get_json()['comment']['content'] == '太棒了！'
    
    def test_add_comment_empty_content(self, client, auth_headers, app, test_user):
        """TC-SHARE-013: 评论 - 内容为空"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
        
        response = client.post(f'/api/share/{share_id}/comment',
            headers=auth_headers,
            json={'content': ''}
        )
        assert response.status_code == 400
    
    def test_get_comments(self, client, auth_headers, app, test_user):
        """TC-SHARE-014: 获取评论列表"""
        with app.app_context():
            share = Share(user_id=test_user, title='测试分享')
            db.session.add(share)
            db.session.commit()
            share_id = share.id
            
            for i in range(3):
                comment = Comment(share_id=share_id, user_id=test_user, content=f'评论{i}')
                db.session.add(comment)
            db.session.commit()
        
        response = client.get(f'/api/share/{share_id}/comments', headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()['comments']) == 3


class TestRanking:
    """排行榜测试"""
    
    def test_get_ranking(self, client, auth_headers, app, test_user):
        """TC-SHARE-015: 获取排行榜"""
        with app.app_context():
            for i in range(3):
                share = Share(user_id=test_user, title=f'分享{i}', like_count=i)
                db.session.add(share)
            db.session.commit()
        
        response = client.get('/api/share/ranking', headers=auth_headers)
        assert response.status_code == 200
        ranking = response.get_json()['ranking']
        # 按点赞数降序
        assert ranking[0]['like_count'] >= ranking[1]['like_count']
