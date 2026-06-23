"""天气系统模块测试"""
import pytest
from app import db
from app.models import Weather
from datetime import date


class TestWeather:
    """天气测试"""
    
    def test_get_weather_existing(self, client, auth_headers, app, test_user):
        """TC-WEATHER-001: 获取今日天气 - 已生成"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='sunny',
                           effect_multiplier=2.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.get('/api/weather', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert data['weather']['weather_type'] == 'sunny'
    
    def test_get_weather_new(self, client, auth_headers, app, test_user):
        """TC-WEATHER-002: 获取今日天气 - 新生成"""
        # 确保今天没有天气记录
        with app.app_context():
            Weather.query.filter_by(user_id=test_user, date=date.today()).delete()
            db.session.commit()
        
        response = client.get('/api/weather', headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert 'weather' in data
        assert 'weather_type' in data['weather']
    
    def test_get_forecast(self, client, auth_headers, app, test_user):
        """TC-WEATHER-003: 获取天气预报"""
        with app.app_context():
            for i in range(3):
                weather = Weather(user_id=test_user, weather_type='sunny',
                                effect_multiplier=2.0, 
                                date=date.today() + __import__('datetime').timedelta(days=i))
                db.session.add(weather)
            db.session.commit()
        
        response = client.get('/api/weather/forecast', headers=auth_headers)
        assert response.status_code == 200
        forecasts = response.get_json()['forecasts']
        assert len(forecasts) >= 1


class TestWeatherEffect:
    """天气效果测试"""
    
    def test_weather_sunny_effect(self, client, auth_headers, app, test_user, test_tree):
        """TC-WEATHER-005: 晴天效果"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='sunny',
                           effect_multiplier=2.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        # 10 * 2.0 = 20
        assert '20' in response.get_json()['message']
    
    def test_weather_cloudy_effect(self, client, auth_headers, app, test_user, test_tree):
        """TC-WEATHER-006: 多云效果"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='cloudy',
                           effect_multiplier=1.0, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        # 10 * 1.0 = 10
        assert '10' in response.get_json()['message']
    
    def test_weather_rainy_effect(self, client, auth_headers, app, test_user, test_tree):
        """TC-WEATHER-007: 小雨效果"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='rainy',
                           effect_multiplier=1.5, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 200
        # 10 * 1.5 = 15
        assert '15' in response.get_json()['message']
    
    def test_weather_storm_block(self, client, auth_headers, app, test_user, test_tree):
        """TC-WEATHER-008: 暴雨效果"""
        with app.app_context():
            weather = Weather(user_id=test_user, weather_type='storm',
                           effect_multiplier=0.8, date=date.today())
            db.session.add(weather)
            db.session.commit()
        
        response = client.post(f'/api/tree/{test_tree}/water', headers=auth_headers)
        assert response.status_code == 400
        assert '暴雨' in response.get_json()['error']
