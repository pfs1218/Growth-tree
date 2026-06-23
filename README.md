# 🌱 成长之树 (Growth Tree)

> 你的每一次努力，都在让生命之树茁壮成长

一个将个人成长可视化为一棵树的 Flask + Vue 3 全栈应用。

![Growth Tree](https://img.shields.io/badge/Python-3.11-blue) ![Vue](https://img.shields.io/badge/Vue-3.4-green) ![MySQL](https://img.shields.io/badge/MySQL-8.0-orange) ![Redis](https://img.shields.io/badge/Redis-7.0-red)

## ✨ 功能特性

### 🌳 成长树系统
- 创建专属成长树，记录你的目标与习惯
- 完成任务/打卡来"浇水"，让树获得经验值
- 树会随等级提升而变化：种子 → 发芽 → 幼苗 → 小树 → 开花 → 结果

### 🌤️ 天气系统
- 每日随机天气影响浇水效果
- ☀️ 晴天双倍经验 | 🌧️ 小雨加成 | ⛈️ 暴雨无法浇水

### 📋 习惯打卡
- 创建每日/每周习惯
- 追踪连续打卡天数
- 连续打卡获得额外经验加成

### 🌻 我的花园
- 查看你所有的成长树
- 更换花园背景（草地/海滩/山丘/森林/沙漠）
- 自由布局你的植物

### 🏆 成长广场
- 分享你的成就到社区
- 为他人的成就点赞、评论
- 排行榜展示热门成就

## 🛠️ 技术栈

| 前端 | 后端 | 数据库 | 其他 |
|------|------|--------|------|
| Vue 3 | Flask | MySQL 8.0 | Docker |
| Pinia | Flask-JWT | Redis | Nginx |
| Vue Router | Flask-CORS | | |

## 🚀 快速开始

### 使用 Docker（推荐）

```bash
# 克隆项目
git clone <your-repo-url>
cd growth-tree

# 启动所有服务
docker-compose up -d

# 访问应用
# 前端: http://localhost:3000
# 后端 API: http://localhost:5000
```

### 本地开发

**后端：**

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 配置 MySQL 和 Redis

# 运行
python run.py
```

**前端：**

```bash
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev
```

## 📁 项目结构

```
growth-tree/
├── backend/
│   ├── app/
│   │   ├── __init__.py      # Flask 应用工厂
│   │   ├── models.py         # 数据模型
│   │   └── routes/           # API 路由
│   │       ├── auth.py       # 认证
│   │       ├── tree.py       # 成长树
│   │       ├── habit.py      # 习惯打卡
│   │       ├── garden.py     # 花园
│   │       ├── share.py      # 分享广场
│   │       └── weather.py     # 天气
│   ├── config.py             # 配置
│   ├── requirements.txt      # Python 依赖
│   └── run.py                # 入口文件
│
├── frontend/
│   ├── src/
│   │   ├── api/             # API 调用
│   │   ├── components/       # 组件
│   │   ├── views/            # 页面
│   │   ├── stores/           # Pinia 状态管理
│   │   ├── router/           # 路由配置
│   │   └── assets/           # 样式
│   ├── package.json
│   └── vite.config.js
│
├── docker-compose.yml        # Docker 编排
└── README.md
```

## 🌐 API 文档

### 认证
```
POST /api/auth/register    # 注册
POST /api/auth/login       # 登录
POST /api/auth/logout      # 登出
GET  /api/auth/me          # 获取当前用户
```

### 成长树
```
GET    /api/tree           # 获取所有树
POST   /api/tree           # 创建新树
GET    /api/tree/:id       # 获取树详情
POST   /api/tree/:id/water # 浇水
```

### 习惯
```
GET    /api/habit          # 获取所有习惯
POST   /api/habit          # 创建习惯
POST   /api/habit/:id/checkin  # 打卡
```

### 花园
```
GET    /api/garden         # 获取花园
PUT    /api/garden/background  # 更换背景
```

### 分享
```
GET    /api/share          # 获取分享列表
POST   /api/share          # 发布分享
POST   /api/share/:id/like # 点赞
POST   /api/share/:id/comment # 评论
```

### 天气
```
GET    /api/weather        # 获取今日天气
```

## 🎨 界面预览

### 首页仪表盘
- 今日天气展示
- 统计数据概览
- 今日打卡清单
- 快速操作入口

### 我的花园
- 多种背景主题
- 树的动画展示
- 点击查看详情

### 成长广场
- 瀑布流动态
- 点赞评论互动
- 排行榜

## 📝 许可证

MIT License

---

🌱 让每一颗种子都能长成参天大树
