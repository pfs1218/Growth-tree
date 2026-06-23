from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar = db.Column(db.String(255), default='/avatar/default.png')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联
    trees = db.relationship('Tree', backref='owner', lazy=True, cascade='all, delete-orphan')
    habits = db.relationship('Habit', backref='owner', lazy=True, cascade='all, delete-orphan')
    garden = db.relationship('Garden', backref='owner', uselist=False, cascade='all, delete-orphan')
    shares = db.relationship('Share', backref='author', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatar': self.avatar,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Tree(db.Model):
    __tablename__ = 'trees'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    tree_type = db.Column(db.String(50), default='default')  # default, flower, fruit
    level = db.Column(db.Integer, default=1)
    experience = db.Column(db.Integer, default=0)
    health = db.Column(db.Integer, default=100)  # 健康值 0-100
    energy = db.Column(db.Integer, default=100)  # 能量值 0-100
    status = db.Column(db.String(20), default='seed')  # seed, sprout, sapling, tree, flowering, fruiting
    is_main = db.Column(db.Boolean, default=False)  # 是否为主树
    position_x = db.Column(db.Integer, default=0)
    position_y = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    goals = db.relationship('Goal', backref='tree', lazy=True, cascade='all, delete-orphan')
    
    # 经验值升级配置
    LEVEL_THRESHOLDS = [0, 100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500]
    
    # 状态配置
    STATUS_CONFIG = {
        'seed': {'min_level': 0, 'name': '种子', 'icon': '🌰'},
        'sprout': {'min_level': 1, 'name': '发芽', 'icon': '🌱'},
        'sapling': {'min_level': 3, 'name': '幼苗', 'icon': '🌿'},
        'tree': {'min_level': 5, 'name': '小树', 'icon': '🌳'},
        'flowering': {'min_level': 7, 'name': '开花', 'icon': '🌸'},
        'fruiting': {'min_level': 9, 'name': '结果', 'icon': '🍎'}
    }
    
    def check_level_up(self):
        """检查是否升级"""
        for i, threshold in enumerate(self.LEVEL_THRESHOLDS):
            if self.experience >= threshold and self.level < i + 1:
                self.level = i + 1
        
        # 更新状态
        for status, config in self.STATUS_CONFIG.items():
            if self.level >= config['min_level']:
                self.status = status
    
    def add_experience(self, amount):
        """添加经验值"""
        self.experience += amount
        self.check_level_up()
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'tree_type': self.tree_type,
            'level': self.level,
            'experience': self.experience,
            'health': self.health,
            'energy': self.energy,
            'status': self.status,
            'status_name': self.STATUS_CONFIG.get(self.status, {}).get('name', '未知'),
            'status_icon': self.STATUS_CONFIG.get(self.status, {}).get('icon', '🌰'),
            'is_main': self.is_main,
            'position_x': self.position_x,
            'position_y': self.position_y,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Goal(db.Model):
    __tablename__ = 'goals'
    
    id = db.Column(db.Integer, primary_key=True)
    tree_id = db.Column(db.Integer, db.ForeignKey('trees.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed
    priority = db.Column(db.Integer, default=2)  # 1=高, 2=中, 3=低
    experience_reward = db.Column(db.Integer, default=50)  # 完成后奖励经验
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'tree_id': self.tree_id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'experience_reward': self.experience_reward,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Habit(db.Model):
    __tablename__ = 'habits'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tree_id = db.Column(db.Integer, db.ForeignKey('trees.id'))
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    frequency = db.Column(db.String(20), default='daily')  # daily, weekly, monthly
    current_streak = db.Column(db.Integer, default=0)  # 当前连续天数
    longest_streak = db.Column(db.Integer, default=0)  # 最长连续天数
    last_checkin = db.Column(db.Date)  # 上次打卡日期
    experience_per_checkin = db.Column(db.Integer, default=10)  # 每次打卡奖励
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联
    checkins = db.relationship('Checkin', backref='habit', lazy=True, cascade='all, delete-orphan')
    
    def check_and_update_streak(self):
        """检查并更新连续打卡"""
        today = datetime.utcnow().date()
        
        if self.last_checkin is None:
            self.current_streak = 1
        elif self.last_checkin == today:
            pass  # 今天已打卡
        elif (today - self.last_checkin).days == 1:
            self.current_streak += 1
        else:
            self.current_streak = 1
        
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak
        
        self.last_checkin = today
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'tree_id': self.tree_id,
            'title': self.title,
            'description': self.description,
            'frequency': self.frequency,
            'current_streak': self.current_streak,
            'longest_streak': self.longest_streak,
            'last_checkin': self.last_checkin.isoformat() if self.last_checkin else None,
            'experience_per_checkin': self.experience_per_checkin,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Checkin(db.Model):
    __tablename__ = 'checkins'
    
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'habit_id': self.habit_id,
            'user_id': self.user_id,
            'note': self.note,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Garden(db.Model):
    __tablename__ = 'gardens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    background = db.Column(db.String(50), default='meadow')  # meadow, beach, mountain
    layout_json = db.Column(db.Text)  # JSON格式存储布局信息
    total_experience = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'background': self.background,
            'layout_json': self.layout_json,
            'total_experience': self.total_experience,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Share(db.Model):
    __tablename__ = 'shares'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tree_id = db.Column(db.Integer, db.ForeignKey('trees.id'))
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    image_url = db.Column(db.String(255))
    like_count = db.Column(db.Integer, default=0)
    comment_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联
    tree = db.relationship('Tree', backref='shares')
    likes = db.relationship('Like', backref='share', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='share', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_author=True):
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'tree_id': self.tree_id,
            'title': self.title,
            'content': self.content,
            'image_url': self.image_url,
            'like_count': self.like_count,
            'comment_count': self.comment_count,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        if include_author and self.author:
            result['author'] = {
                'id': self.author.id,
                'username': self.author.username,
                'avatar': self.author.avatar
            }
        if self.tree:
            result['tree'] = self.tree.to_dict()
        return result


class Like(db.Model):
    __tablename__ = 'likes'
    
    id = db.Column(db.Integer, primary_key=True)
    share_id = db.Column(db.Integer, db.ForeignKey('shares.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('share_id', 'user_id', name='unique_like'),)


class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    share_id = db.Column(db.Integer, db.ForeignKey('shares.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联
    user = db.relationship('User', backref='comments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'share_id': self.share_id,
            'user_id': self.user_id,
            'content': self.content,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user': {
                'id': self.user.id,
                'username': self.user.username,
                'avatar': self.user.avatar
            } if self.user else None
        }


class Weather(db.Model):
    __tablename__ = 'weather'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    weather_type = db.Column(db.String(20), default='sunny')
    effect_multiplier = db.Column(db.Float, default=1.0)
    date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='unique_user_weather'),)
    
    WEATHER_CONFIG = {
        'sunny': {'icon': '☀️', 'name': '晴天', 'effect': 2.0, 'description': '双倍浇水效果'},
        'cloudy': {'icon': '🌤️', 'name': '多云', 'effect': 1.0, 'description': '正常效果'},
        'rainy': {'icon': '🌧️', 'name': '小雨', 'effect': 1.5, 'description': '树自动吸收水分'},
        'storm': {'icon': '⛈️', 'name': '暴雨', 'effect': 0.8, 'description': '无法浇水，健康受损'},
        'snow': {'icon': '❄️', 'name': '雪天', 'effect': 0.9, 'description': '需要除雪'}
    }
    
    def to_dict(self):
        config = self.WEATHER_CONFIG.get(self.weather_type, self.WEATHER_CONFIG['cloudy'])
        return {
            'id': self.id,
            'user_id': self.user_id,
            'weather_type': self.weather_type,
            'icon': config['icon'],
            'name': config['name'],
            'effect_multiplier': self.effect_multiplier,
            'description': config['description'],
            'date': self.date.isoformat() if self.date else None
        }
