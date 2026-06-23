# Growth Tree (成长树) - 软件需求规格说明书

## 1. 项目概述

### 1.1 项目名称
Growth Tree (成长树)

### 1.2 项目类型
全栈 Web 应用（Vue.js + Flask）

### 1.3 核心功能概述
一款以"养成树"为核心的习惯追踪应用，用户通过完成每日习惯来培养自己的"成长树"，树会随着经验积累逐渐成长、开花、结果。

### 1.4 目标用户
- 希望通过游戏化方式培养良好习惯的用户
- 喜欢视觉化反馈的自我管理爱好者
- 需要追踪习惯完成情况的个人用户

---

## 2. 功能需求

### 2.1 用户认证模块

#### 2.1.1 用户注册
| 功能点 | 描述 |
|--------|------|
| F-REG-001 | 用户可使用用户名、邮箱、密码进行注册 |
| F-REG-002 | 用户名长度≥1，唯一 |
| F-REG-003 | 邮箱格式正确，唯一 |
| F-REG-004 | 密码长度≥6位 |
| F-REG-005 | 注册成功自动创建用户花园 |
| F-REG-006 | 注册成功返回 JWT token |
| F-REG-007 | 用户名已存在返回 409 冲突 |
| F-REG-008 | 邮箱已注册返回 409 冲突 |

#### 2.1.2 用户登录
| 功能点 | 描述 |
|--------|------|
| F-LOG-001 | 用户可使用用户名/密码登录 |
| F-LOG-002 | 登录成功返回 JWT token |
| F-LOG-003 | 用户名或密码错误返回 401 |
| F-LOG-004 | 用户不存在返回 401 |

#### 2.1.3 用户登出
| 功能点 | 描述 |
|--------|------|
| F-LOGOUT-001 | 登录用户可登出 |
| F-LOGOUT-002 | 前端清除 token |

#### 2.1.4 获取当前用户
| 功能点 | 描述 |
|--------|------|
| F-ME-001 | 获取当前登录用户信息 |

---

### 2.2 成长树模块

#### 2.2.1 树的 CRUD
| 功能点 | 描述 |
|--------|------|
| F-TREE-001 | 创建新树（名称必填） |
| F-TREE-002 | 第一棵树自动设为主树 |
| F-TREE-003 | 可指定某树为主树（同时取消其他主树） |
| F-TREE-004 | 获取用户所有树列表 |
| F-TREE-005 | 获取单棵树详情（含关联目标） |
| F-TREE-006 | 更新树名称、位置、是否主树 |
| F-TREE-007 | 删除树（级联删除关联目标） |

#### 2.2.2 树的成长机制
| 功能点 | 描述 |
|--------|------|
| F-TREE-EXP-001 | 树有经验值（experience）属性 |
| F-TREE-EXP-002 | 树有等级（level）属性，1-10级 |
| F-TREE-EXP-003 | 升级阈值：[0, 100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500] |
| F-TREE-EXP-004 | 树有健康值（health）0-100 |
| F-TREE-EXP-005 | 树有能量值（energy）0-100 |
| F-TREE-EXP-006 | 树有状态：seed→sprout→sapling→tree→flowering→fruiting |
| F-TREE-EXP-007 | 等级决定树的状态（0级=种子，1级=发芽，3级=幼苗，5级=小树，7级=开花，9级=结果） |

#### 2.2.3 浇水功能
| 功能点 | 描述 |
|--------|------|
| F-WATER-001 | 用户可给树浇水增加经验 |
| F-WATER-002 | 基础经验奖励 10 点 |
| F-WATER-003 | 浇水受天气影响 |
| F-WATER-004 | 暴雨天气无法浇水，健康值-5 |
| F-WATER-005 | 浇水增加能量值+10 |

---

### 2.3 目标模块

#### 2.3.1 目标 CRUD
| 功能点 | 描述 |
|--------|------|
| F-GOAL-001 | 创建目标（关联到某棵树） |
| F-GOAL-002 | 目标标题必填 |
| F-GOAL-003 | 获取某棵树的所有目标（按优先级排序） |
| F-GOAL-004 | 目标有状态：pending, in_progress, completed |
| F-GOAL-005 | 目标有优先级：1=高, 2=中, 3=低 |
| F-GOAL-006 | 目标完成后奖励经验值（默认50） |

#### 2.3.2 目标完成
| 功能点 | 描述 |
|--------|------|
| F-GOAL-COMP-001 | 完成目标更新状态为 completed |
| F-GOAL-COMP-002 | 完成目标增加关联树经验 |
| F-GOAL-COMP-003 | 完成目标增加关联树能量+20 |
| F-GOAL-COMP-004 | 已完成目标不能重复完成 |

---

### 2.4 习惯追踪模块

#### 2.4.1 习惯 CRUD
| 功能点 | 描述 |
|--------|------|
| F-HABIT-001 | 创建习惯（标题必填） |
| F-HABIT-002 | 习惯可关联到某棵树 |
| F-HABIT-003 | 习惯有频率：daily, weekly, monthly |
| F-HABIT-004 | 获取用户所有习惯 |
| F-HABIT-005 | 更新习惯属性 |
| F-HABIT-006 | 删除习惯 |

#### 2.4.2 打卡功能
| 功能点 | 描述 |
|--------|------|
| F-CHECKIN-001 | 用户可打卡（记录习惯完成） |
| F-CHECKIN-002 | 打卡计算连续天数 |
| F-CHECKIN-003 | 连续打卡天数累加 |
| F-CHECKIN-004 | 打卡中断连续天数重置为1 |
| F-CHECKIN-005 | 打卡奖励经验（基础值 × 连续加成） |
| F-CHECKIN-006 | 连续加成 = 1 + current_streak × 0.1 |
| F-CHECKIN-007 | 打卡增加关联树能量+5 |
| F-CHECKIN-008 | 获取打卡记录列表（最近30条） |

#### 2.4.3 习惯统计
| 功能点 | 描述 |
|--------|------|
| F-STATS-001 | 获取所有习惯的连续打卡信息 |
| F-STATS-002 | 获取今日应打卡习惯列表 |
| F-STATS-003 | 显示是否已打卡标记 |

---

### 2.5 花园模块

#### 2.5.1 花园管理
| 功能点 | 描述 |
|--------|------|
| F-GARDEN-001 | 获取用户花园信息 |
| F-GARDEN-002 | 获取花园中所有树 |
| F-GARDEN-003 | 花园可更换背景（meadow/beach/mountain/forest/desert） |
| F-GARDEN-004 | 更新花园布局（JSON格式） |

#### 2.5.2 树位置管理
| 功能点 | 描述 |
|--------|------|
| F-POS-001 | 批量更新树在花园中的位置 |
| F-POS-002 | 位置格式 {tree_id, x, y} |

---

### 2.6 社交分享模块

#### 2.6.1 分享动态
| 功能点 | 描述 |
|--------|------|
| F-SHARE-001 | 发布分享（标题必填） |
| F-SHARE-002 | 分享可关联一棵树 |
| F-SHARE-003 | 获取分享列表（分页） |
| F-SHARE-004 | 获取单个分享详情 |
| F-SHARE-005 | 删除自己的分享 |

#### 2.6.2 点赞功能
| 功能点 | 描述 |
|--------|------|
| F-LIKE-001 | 对分享进行点赞/取消点赞 |
| F-LIKE-002 | 点赞数实时更新 |
| F-LIKE-003 | 同一用户对同一分享只能点赞一次 |

#### 2.6.3 评论功能
| 功能点 | 描述 |
|--------|------|
| F-CMT-001 | 对分享进行评论 |
| F-CMT-002 | 评论内容必填 |
| F-CMT-003 | 评论数实时更新 |
| F-CMT-004 | 获取分享的所有评论 |

#### 2.6.4 其他
| 功能点 | 描述 |
|--------|------|
| F-RANK-001 | 获取热门分享排行榜（按点赞数） |
| F-SHARE-MY-001 | 获取我的分享列表 |

---

### 2.7 天气系统模块

#### 2.7.1 天气获取
| 功能点 | 描述 |
|--------|------|
| F-WEATHER-001 | 获取今日天气 |
| F-WEATHER-002 | 天气随机生成：sunny(25%), cloudy(35%), rainy(20%), storm(10%), snow(10%) |
| F-WEATHER-003 | 获取天气预报（未来7天） |

#### 2.7.2 天气效果
| 功能点 | 描述 |
|--------|------|
| F-WEATHER-EFF-001 | 晴天(sunny)：浇水效果×2.0 |
| F-WEATHER-EFF-002 | 多云(cloudy)：效果×1.0 |
| F-WEATHER-EFF-003 | 小雨(rainy)：效果×1.5 |
| F-WEATHER-EFF-004 | 暴雨(storm)：效果×0.8，无法浇水 |
| F-WEATHER-EFF-005 | 雪天(snow)：效果×0.9 |

---

### 2.8 用户资料模块

#### 2.8.1 个人资料
| 功能点 | 描述 |
|--------|------|
| F-PROFILE-001 | 获取个人资料（含统计数据） |
| F-PROFILE-002 | 统计数据：总树数、主树、总习惯数、活跃习惯数 |
| F-PROFILE-003 | 更新用户名和头像 |
| F-PROFILE-004 | 用户名唯一性检查 |

#### 2.8.2 统计信息
| 功能点 | 描述 |
|--------|------|
| F-STATS-USER-001 | 获取总经验值 |
| F-STATS-USER-002 | 获取最长连续打卡天数 |
| F-STATS-USER-003 | 获取总打卡次数 |

---

## 3. 数据模型

### 3.1 用户表 (users)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| username | String(80) | UNIQUE, NOT NULL |
| email | String(120) | UNIQUE, NOT NULL |
| password_hash | String(255) | NOT NULL |
| avatar | String(255) | DEFAULT '/avatar/default.png' |
| created_at | DateTime | DEFAULT NOW |

### 3.2 树表 (trees)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| user_id | Integer | FK→users, NOT NULL |
| name | String(100) | NOT NULL |
| tree_type | String(50) | DEFAULT 'default' |
| level | Integer | DEFAULT 1 |
| experience | Integer | DEFAULT 0 |
| health | Integer | DEFAULT 100 |
| energy | Integer | DEFAULT 100 |
| status | String(20) | DEFAULT 'seed' |
| is_main | Boolean | DEFAULT False |
| position_x | Integer | DEFAULT 0 |
| position_y | Integer | DEFAULT 0 |
| created_at | DateTime | DEFAULT NOW |
| updated_at | DateTime | AUTO |

### 3.3 目标表 (goals)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| tree_id | Integer | FK→trees, NOT NULL |
| user_id | Integer | FK→users, NOT NULL |
| title | String(200) | NOT NULL |
| description | Text | |
| status | String(20) | DEFAULT 'pending' |
| priority | Integer | DEFAULT 2 |
| experience_reward | Integer | DEFAULT 50 |
| completed_at | DateTime | |
| created_at | DateTime | DEFAULT NOW |

### 3.4 习惯表 (habits)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| user_id | Integer | FK→users, NOT NULL |
| tree_id | Integer | FK→trees |
| title | String(100) | NOT NULL |
| description | Text | |
| frequency | String(20) | DEFAULT 'daily' |
| current_streak | Integer | DEFAULT 0 |
| longest_streak | Integer | DEFAULT 0 |
| last_checkin | Date | |
| experience_per_checkin | Integer | DEFAULT 10 |
| created_at | DateTime | DEFAULT NOW |

### 3.5 打卡记录表 (checkins)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| habit_id | Integer | FK→habits, NOT NULL |
| user_id | Integer | FK→users, NOT NULL |
| note | Text | |
| created_at | DateTime | DEFAULT NOW |

### 3.6 花园表 (gardens)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| user_id | Integer | FK→users, UNIQUE, NOT NULL |
| background | String(50) | DEFAULT 'meadow' |
| layout_json | Text | |
| total_experience | Integer | DEFAULT 0 |
| updated_at | DateTime | AUTO |

### 3.7 分享表 (shares)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| user_id | Integer | FK→users, NOT NULL |
| tree_id | Integer | FK→trees |
| title | String(200) | NOT NULL |
| content | Text | |
| image_url | String(255) | |
| like_count | Integer | DEFAULT 0 |
| comment_count | Integer | DEFAULT 0 |
| created_at | DateTime | DEFAULT NOW |

### 3.8 点赞表 (likes)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| share_id | Integer | FK→shares, NOT NULL |
| user_id | Integer | FK→users, NOT NULL |
| created_at | DateTime | DEFAULT NOW |
| 约束 | | UNIQUE(share_id, user_id) |

### 3.9 评论表 (comments)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| share_id | Integer | FK→shares, NOT NULL |
| user_id | Integer | FK→users, NOT NULL |
| content | Text | NOT NULL |
| created_at | DateTime | DEFAULT NOW |

### 3.10 天气表 (weather)
| 字段 | 类型 | 约束 |
|------|------|------|
| id | Integer | PK |
| user_id | Integer | FK→users, NOT NULL |
| weather_type | String(20) | DEFAULT 'sunny' |
| effect_multiplier | Float | DEFAULT 1.0 |
| date | Date | NOT NULL |
| created_at | DateTime | DEFAULT NOW |
| 约束 | | UNIQUE(user_id, date) |

---

## 4. API 端点汇总

### 4.1 认证模块 `/api/auth`
| 方法 | 端点 | 功能 |
|------|------|------|
| POST | /register | 用户注册 |
| POST | /login | 用户登录 |
| POST | /logout | 用户登出 |
| GET | /me | 获取当前用户 |

### 4.2 树模块 `/api/trees`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取所有树 |
| POST | / | 创建树 |
| GET | /<id> | 获取单棵树 |
| PUT | /<id> | 更新树 |
| DELETE | /<id> | 删除树 |
| POST | /<id>/water | 浇水 |

### 4.3 目标模块 `/api/trees/<id>/goals`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取目标列表 |
| POST | / | 创建目标 |
| PUT | /goals/<id>/complete | 完成目标 |
| DELETE | /goals/<id> | 删除目标 |

### 4.4 习惯模块 `/api/habits`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取所有习惯 |
| POST | / | 创建习惯 |
| PUT | /<id> | 更新习惯 |
| DELETE | /<id> | 删除习惯 |
| POST | /<id>/checkin | 打卡 |
| GET | /<id>/checkins | 获取打卡记录 |
| GET | /streaks | 获取所有连续天数 |
| GET | /today | 获取今日习惯 |

### 4.5 花园模块 `/api/garden`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取花园 |
| PUT | /layout | 更新布局 |
| PUT | /background | 更换背景 |
| PUT | /positions | 批量更新位置 |
| GET | /backgrounds | 获取背景列表 |

### 4.6 分享模块 `/api/shares`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取分享列表 |
| POST | / | 发布分享 |
| GET | /<id> | 获取分享详情 |
| DELETE | /<id> | 删除分享 |
| POST | /<id>/like | 点赞/取消点赞 |
| POST | /<id>/comment | 添加评论 |
| GET | /<id>/comments | 获取评论列表 |
| GET | /ranking | 排行榜 |
| GET | /my | 我的分享 |

### 4.7 天气模块 `/api/weather`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | / | 获取今日天气 |
| GET | /forecast | 天气预报 |

### 4.8 用户模块 `/api/user`
| 方法 | 端点 | 功能 |
|------|------|------|
| GET | /profile | 获取资料 |
| PUT | /profile | 更新资料 |
| GET | /stats | 统计数据 |

---

## 5. 非功能性需求

### 5.1 安全性
- 所有用户数据接口需要 JWT 认证
- 密码使用 werkzeug 安全加密存储
- 用户只能操作自己的数据

### 5.2 性能
- 分页查询限制单页最大 100 条
- 默认分页每页 20 条

### 5.3 错误处理
- 所有接口返回统一 JSON 格式
- 错误响应包含 error 字段
- 成功响应包含 message 或对应数据字段

---

## 6. 附录

### 6.1 树状态配置
| 状态 | 最低等级 | 图标 |
|------|----------|------|
| seed | 0 | 🌰 |
| sprout | 1 | 🌱 |
| sapling | 3 | 🌿 |
| tree | 5 | 🌳 |
| flowering | 7 | 🌸 |
| fruiting | 9 | 🍎 |

### 6.2 天气配置
| 天气 | 图标 | 效果倍率 | 概率 |
|------|------|----------|------|
| sunny | ☀️ | ×2.0 | 25% |
| cloudy | 🌤️ | ×1.0 | 35% |
| rainy | 🌧️ | ×1.5 | 20% |
| storm | ⛈️ | ×0.8 | 10% |
| snow | ❄️ | ×0.9 | 10% |

### 6.3 升级经验阈值
| 等级 | 所需经验 |
|------|----------|
| 1 | 0 |
| 2 | 100 |
| 3 | 300 |
| 4 | 600 |
| 5 | 1000 |
| 6 | 1500 |
| 7 | 2100 |
| 8 | 2800 |
| 9 | 3600 |
| 10 | 4500 |
