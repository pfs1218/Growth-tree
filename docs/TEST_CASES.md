# Growth Tree - 测试用例文档

## 测试覆盖矩阵

| 模块 | 功能点 | 用例数 |
|------|--------|--------|
| 用户认证 | 注册/登录/登出/获取用户 | 15 |
| 成长树 | CRUD/浇水/成长机制 | 20 |
| 目标管理 | CRUD/完成 | 12 |
| 习惯追踪 | CRUD/打卡/统计 | 18 |
| 花园管理 | 获取/布局/背景/位置 | 10 |
| 社交分享 | 发布/点赞/评论/排行 | 15 |
| 天气系统 | 获取/效果 | 8 |
| 用户资料 | 资料/统计 | 8 |
| **总计** | | **106** |

---

## 1. 用户认证模块测试用例

### TC-AUTH-001: 正常注册
- **前置条件**: 无
- **输入**: username="testuser", email="test@example.com", password="123456"
- **预期结果**:
  - HTTP 201
  - 返回 access_token
  - 返回 user 对象包含 id, username, email
  - 自动创建用户花园

### TC-AUTH-002: 注册 - 用户名为空
- **前置条件**: 无
- **输入**: username="", email="test@example.com", password="123456"
- **预期结果**: HTTP 400, error="用户名、邮箱和密码不能为空"

### TC-AUTH-003: 注册 - 邮箱为空
- **前置条件**: 无
- **输入**: username="testuser", email="", password="123456"
- **预期结果**: HTTP 400, error="用户名、邮箱和密码不能为空"

### TC-AUTH-004: 注册 - 密码过短
- **前置条件**: 无
- **输入**: username="testuser", email="test@example.com", password="123"
- **预期结果**: HTTP 400, error="密码长度不能少于6位"

### TC-AUTH-005: 注册 - 用户名已存在
- **前置条件**: 用户名 "existing" 已存在
- **输入**: username="existing", email="new@example.com", password="123456"
- **预期结果**: HTTP 409, error="用户名已存在"

### TC-AUTH-006: 注册 - 邮箱已注册
- **前置条件**: 邮箱 "taken@example.com" 已存在
- **输入**: username="newuser", email="taken@example.com", password="123456"
- **预期结果**: HTTP 409, error="邮箱已被注册"

### TC-AUTH-007: 注册 - 请求体为空
- **前置条件**: 无
- **输入**: {}
- **预期结果**: HTTP 400, error="请求数据不能为空"

### TC-AUTH-008: 正常登录
- **前置条件**: 用户已注册，username="loginuser", password="123456"
- **输入**: username="loginuser", password="123456"
- **预期结果**:
  - HTTP 200
  - 返回 access_token
  - 返回 user 对象

### TC-AUTH-009: 登录 - 用户名不存在
- **前置条件**: 无
- **输入**: username="nonexist", password="123456"
- **预期结果**: HTTP 401, error="用户名或密码错误"

### TC-AUTH-010: 登录 - 密码错误
- **前置条件**: 用户已注册，password="123456"
- **输入**: username="loginuser", password="wrongpass"
- **预期结果**: HTTP 401, error="用户名或密码错误"

### TC-AUTH-011: 登录 - 用户名为空
- **前置条件**: 无
- **输入**: username="", password="123456"
- **预期结果**: HTTP 400, error="用户名和密码不能为空"

### TC-AUTH-012: 登录 - 密码为空
- **前置条件**: 无
- **输入**: username="loginuser", password=""
- **预期结果**: HTTP 400, error="用户名和密码不能为空"

### TC-AUTH-013: 登出
- **前置条件**: 用户已登录，获得有效 token
- **输入**: POST /api/auth/logout (带 Authorization header)
- **预期结果**: HTTP 200, message="登出成功"

### TC-AUTH-014: 获取当前用户
- **前置条件**: 用户已登录
- **输入**: GET /api/auth/me (带 Authorization header)
- **预期结果**:
  - HTTP 200
  - 返回 user 对象

### TC-AUTH-015: 未认证访问受保护接口
- **前置条件**: 无 token
- **输入**: GET /api/auth/me (无 Authorization header)
- **预期结果**: HTTP 401 (Missing Authorization Header)

---

## 2. 成长树模块测试用例

### TC-TREE-001: 创建树 - 正常
- **前置条件**: 用户已登录
- **输入**: {"name": "我的树", "tree_type": "default"}
- **预期结果**:
  - HTTP 201
  - 返回 tree 对象
  - 自动设为主树（第一棵）

### TC-TREE-002: 创建树 - 名称为空
- **前置条件**: 用户已登录
- **输入**: {"name": ""}
- **预期结果**: HTTP 400, error="树名称不能为空"

### TC-TREE-003: 创建树 - 无请求体
- **前置条件**: 用户已登录
- **输入**: {}
- **预期结果**: HTTP 400, error="树名称不能为空"

### TC-TREE-004: 创建第二棵树
- **前置条件**: 用户已有主树
- **输入**: {"name": "第二棵树", "is_main": true}
- **预期结果**:
  - HTTP 201
  - 新树为主树
  - 旧主树 is_main=false

### TC-TREE-005: 获取所有树
- **前置条件**: 用户有多棵树
- **输入**: GET /api/trees (已认证)
- **预期结果**:
  - HTTP 200
  - 返回 trees 数组

### TC-TREE-006: 获取单棵树
- **前置条件**: 存在树 ID=1
- **输入**: GET /api/trees/1 (已认证)
- **预期结果**:
  - HTTP 200
  - 返回 tree 对象和 goals 数组

### TC-TREE-007: 获取不存在的树
- **前置条件**: 无
- **输入**: GET /api/trees/9999 (已认证)
- **预期结果**: HTTP 404, error="树不存在"

### TC-TREE-008: 更新树名称
- **前置条件**: 存在树 ID=1
- **输入**: PUT /api/trees/1 {"name": "新名称"}
- **预期结果**:
  - HTTP 200
  - tree.name="新名称"

### TC-TREE-009: 更新树位置
- **前置条件**: 存在树 ID=1
- **输入**: PUT /api/trees/1 {"position_x": 100, "position_y": 200}
- **预期结果**:
  - HTTP 200
  - 位置已更新

### TC-TREE-010: 删除树
- **前置条件**: 存在树 ID=1
- **输入**: DELETE /api/trees/1
- **预期结果**: HTTP 200, message="删除成功"

### TC-TREE-011: 删除他人的树
- **前置条件**: 树属于其他用户
- **输入**: DELETE /api/trees/9999
- **预期结果**: HTTP 404, error="树不存在"

### TC-TREE-012: 浇水 - 正常天气
- **前置条件**: 存在树 ID=1
- **输入**: POST /api/trees/1/water
- **预期结果**:
  - HTTP 200
  - 获得基础经验 10 点
  - energy +10

### TC-TREE-013: 浇水 - 晴天双倍
- **前置条件**: 天气为 sunny
- **输入**: POST /api/trees/1/water
- **预期结果**:
  - HTTP 200
  - 获得经验 20 点 (10×2.0)

### TC-TREE-014: 浇水 - 暴雨天气
- **前置条件**: 天气为 storm
- **输入**: POST /api/trees/1/water
- **预期结果**:
  - HTTP 400
  - error="暴雨天气，无法浇水！"
  - health -5

### TC-TREE-015: 浇水 - 不存在的树
- **前置条件**: 无
- **输入**: POST /api/trees/9999/water
- **预期结果**: HTTP 404, error="树不存在"

### TC-TREE-016: 经验累积升级
- **前置条件**: 树经验 90，等级 1
- **输入**: 浇水获得 20 经验
- **预期结果**: 经验 110，等级 2，状态 sprout

### TC-TREE-017: 等级5状态变化
- **前置条件**: 树等级 4
- **输入**: 获得足够经验升到 5 级
- **预期结果**: 状态变为 "tree"

### TC-TREE-018: 能量上限100
- **前置条件**: 树 energy=95
- **输入**: 浇水 energy+10
- **预期结果**: energy=100 (上限)

### TC-TREE-019: 健康值下限0
- **前置条件**: 树 health=3
- **输入**: 暴雨天气 health-5
- **预期结果**: health=0

### TC-TREE-020: 升级到最高级10
- **前置条件**: 树经验 4400，接近满级
- **输入**: 浇水获得 100 经验
- **预期结果**: 等级 10，状态 fruiting

---

## 3. 目标管理模块测试用例

### TC-GOAL-001: 创建目标 - 正常
- **前置条件**: 存在树 ID=1
- **输入**: {"title": "完成作业", "description": "数学练习册", "priority": 1}
- **预期结果**:
  - HTTP 201
  - 返回 goal 对象
  - priority=1, status=pending

### TC-GOAL-002: 创建目标 - 标题为空
- **前置条件**: 存在树 ID=1
- **输入**: {"title": ""}
- **预期结果**: HTTP 400, error="目标标题不能为空"

### TC-GOAL-003: 创建目标 - 无标题
- **前置条件**: 存在树 ID=1
- **输入**: {}
- **预期结果**: HTTP 400, error="目标标题不能为空"

### TC-GOAL-004: 创建目标 - 树不存在
- **前置条件**: 无
- **输入**: POST /api/trees/9999/goals {"title": "测试"}
- **预期结果**: HTTP 404, error="树不存在"

### TC-GOAL-005: 获取目标列表
- **前置条件**: 树有多条目标
- **输入**: GET /api/trees/1/goals
- **预期结果**:
  - HTTP 200
  - 按 priority 和 created_at 排序

### TC-GOAL-006: 完成目标 - 正常
- **前置条件**: 存在 pending 目标 ID=1
- **输入**: PUT /api/trees/goals/1/complete
- **预期结果**:
  - HTTP 200
  - status="completed"
  - completed_at 已设置
  - 树获得经验奖励

### TC-GOAL-007: 完成目标 - 已完成
- **前置条件**: 目标状态 completed
- **输入**: PUT /api/trees/goals/1/complete
- **预期结果**: HTTP 400, error="目标已完成"

### TC-GOAL-008: 完成目标 - 目标不存在
- **前置条件**: 无
- **输入**: PUT /api/trees/goals/9999/complete
- **预期结果**: HTTP 404, error="目标不存在"

### TC-GOAL-009: 完成目标 - 增加能量
- **前置条件**: 树 energy=80
- **输入**: 完成目标奖励 20 经验
- **预期结果**: energy=100 (+20 但上限100)

### TC-GOAL-010: 删除目标
- **前置条件**: 存在目标 ID=1
- **输入**: DELETE /api/trees/goals/1
- **预期结果**: HTTP 200, message="目标删除成功"

### TC-GOAL-011: 删除他人的目标
- **前置条件**: 目标属于其他用户
- **输入**: DELETE /api/trees/goals/9999
- **预期结果**: HTTP 404, error="目标不存在"

### TC-GOAL-012: 目标优先级排序
- **前置条件**: 有多个不同优先级目标
- **输入**: GET /api/trees/1/goals
- **预期结果**: 高优先级(1)在前，低优先级(3)在后

---

## 4. 习惯追踪模块测试用例

### TC-HABIT-001: 创建习惯 - 正常
- **前置条件**: 用户已登录
- **输入**: {"title": "早起", "frequency": "daily"}
- **预期结果**:
  - HTTP 201
  - 返回 habit 对象
  - current_streak=0

### TC-HABIT-002: 创建习惯 - 关联树
- **前置条件**: 存在树 ID=1
- **输入**: {"title": "早起", "tree_id": 1}
- **预期结果**:
  - HTTP 201
  - habit.tree_id=1

### TC-HABIT-003: 创建习惯 - 标题为空
- **前置条件**: 无
- **输入**: {"title": ""}
- **预期结果**: HTTP 400, error="习惯名称不能为空"

### TC-HABIT-004: 创建习惯 - 无请求体
- **前置条件**: 无
- **输入**: {}
- **预期结果**: HTTP 400, error="习惯名称不能为空"

### TC-HABIT-005: 获取所有习惯
- **前置条件**: 用户有多个习惯
- **输入**: GET /api/habits
- **预期结果**:
  - HTTP 200
  - 返回 habits 数组

### TC-HABIT-006: 更新习惯
- **前置条件**: 存在习惯 ID=1
- **输入**: PUT /api/habits/1 {"title": "新名称", "frequency": "weekly"}
- **预期结果**:
  - HTTP 200
  - 习惯已更新

### TC-HABIT-007: 删除习惯
- **前置条件**: 存在习惯 ID=1
- **输入**: DELETE /api/habits/1
- **预期结果**: HTTP 200, message="删除成功"

### TC-HABIT-008: 删除不存在的习惯
- **前置条件**: 无
- **输入**: DELETE /api/habits/9999
- **预期结果**: HTTP 404, error="习惯不存在"

### TC-HABIT-009: 打卡 - 首次打卡
- **前置条件**: 习惯 ID=1，无打卡记录
- **输入**: POST /api/habits/1/checkin
- **预期结果**:
  - HTTP 200
  - current_streak=1
  - longest_streak=1

### TC-HABIT-010: 打卡 - 连续打卡
- **前置条件**: 习惯 current_streak=5
- **输入**: POST /api/habits/1/checkin
- **预期结果**:
  - HTTP 200
  - current_streak=6

### TC-HABIT-011: 打卡 - 连续中断
- **前置条件**: 习惯 last_checkin=3天前
- **输入**: POST /api/habits/1/checkin
- **预期结果**:
  - HTTP 200
  - current_streak=1 (重置)

### TC-HABIT-012: 打卡 - 今日已打卡
- **前置条件**: 习惯 last_checkin=今天
- **输入**: POST /api/habits/1/checkin
- **预期结果**: HTTP 200, current_streak 不变

### TC-HABIT-013: 打卡 - 经验奖励
- **前置条件**: 习惯 experience_per_checkin=10, current_streak=5
- **输入**: 打卡
- **预期结果**:
  - HTTP 200
  - 经验奖励 = 10 × (1 + 5 × 0.1) = 15

### TC-HABIT-014: 打卡 - 关联树获得能量
- **前置条件**: 习惯关联树 energy=90
- **输入**: 打卡
- **预期结果**: tree.energy=95 (+5)

### TC-HABIT-015: 获取打卡记录
- **前置条件**: 习惯有多条打卡记录
- **输入**: GET /api/habits/1/checkins
- **预期结果**:
  - HTTP 200
  - 返回最近30条记录

### TC-HABIT-016: 获取所有连续天数
- **前置条件**: 用户有多个习惯
- **输入**: GET /api/habits/streaks
- **预期结果**:
  - HTTP 200
  - 返回所有习惯的 streak 信息

### TC-HABIT-017: 获取今日习惯
- **前置条件**: 用户有习惯
- **输入**: GET /api/habits/today
- **预期结果**:
  - HTTP 200
  - 返回习惯列表含 checked_today 标记

### TC-HABIT-018: 最长连续记录更新
- **前置条件**: 习惯 longest_streak=5, current_streak=5
- **输入**: 打卡 current_streak=6
- **预期结果**: longest_streak=6

---

## 5. 花园管理模块测试用例

### TC-GARDEN-001: 获取花园
- **前置条件**: 用户已登录
- **输入**: GET /api/garden
- **预期结果**:
  - HTTP 200
  - 返回 garden 和 trees 列表

### TC-GARDEN-002: 自动创建花园
- **前置条件**: 用户无花园
- **输入**: GET /api/garden
- **预期结果**:
  - HTTP 200
  - 自动创建默认花园

### TC-GARDEN-003: 更新布局
- **前置条件**: 用户有花园
- **输入**: PUT /api/garden/layout {"layout_json": "{\"items\":[]}"}
- **预期结果**:
  - HTTP 200
  - layout_json 已更新

### TC-GARDEN-004: 更换背景 - 有效值
- **前置条件**: 用户有花园
- **输入**: PUT /api/garden/background {"background": "beach"}
- **预期结果**:
  - HTTP 200
  - garden.background="beach"

### TC-GARDEN-005: 更换背景 - 无效值
- **前置条件**: 用户有花园
- **输入**: PUT /api/garden/background {"background": "invalid"}
- **预期结果**: HTTP 400, error="无效的背景类型"

### TC-GARDEN-006: 获取背景列表
- **前置条件**: 无
- **输入**: GET /api/garden/backgrounds
- **预期结果**:
  - HTTP 200
  - 返回 5 种背景选项

### TC-GARDEN-007: 批量更新树位置
- **前置条件**: 用户有树
- **输入**: PUT /api/garden/positions {"positions": [{"tree_id": 1, "x": 100, "y": 200}]}
- **预期结果**:
  - HTTP 200
  - 位置已更新

### TC-GARDEN-008: 批量更新 - 空数据
- **前置条件**: 无
- **输入**: PUT /api/garden/positions {}
- **预期结果**: HTTP 400, error="位置数据不能为空"

### TC-GARDEN-009: 批量更新 - 无效tree_id
- **前置条件**: 树 ID=1 属于其他用户
- **输入**: PUT /api/garden/positions {"positions": [{"tree_id": 9999, "x": 100}]}
- **预期结果**: 忽略无效 ID，其他更新成功

### TC-GARDEN-010: 花园树数量统计
- **前置条件**: 用户有多棵树
- **输入**: GET /api/garden
- **预期结果**: tree_count 等于实际树数量

---

## 6. 社交分享模块测试用例

### TC-SHARE-001: 发布分享 - 正常
- **前置条件**: 用户已登录
- **输入**: {"title": "我的树长大了！", "content": "今天升到3级了"}
- **预期结果**:
  - HTTP 201
  - 返回 share 对象

### TC-SHARE-002: 发布分享 - 关联树
- **前置条件**: 存在树 ID=1
- **输入**: {"title": "分享", "tree_id": 1}
- **预期结果**:
  - HTTP 201
  - share.tree_id=1

### TC-SHARE-003: 发布分享 - 无标题
- **前置条件**: 无
- **输入**: {"content": "内容"}
- **预期结果**: HTTP 400, error="分享标题不能为空"

### TC-SHARE-004: 获取分享列表
- **前置条件**: 有分享数据
- **输入**: GET /api/shares?page=1&per_page=20
- **预期结果**:
  - HTTP 200
  - 按时间倒序
  - 包含分页信息

### TC-SHARE-005: 获取分享详情
- **前置条件**: 存在分享 ID=1
- **输入**: GET /api/shares/1
- **预期结果**:
  - HTTP 200
  - 包含评论列表
  - is_liked 标记

### TC-SHARE-006: 获取不存在的分享
- **前置条件**: 无
- **输入**: GET /api/shares/9999
- **预期结果**: HTTP 404, error="分享不存在"

### TC-SHARE-007: 删除分享 - 自己的
- **前置条件**: 分享属于当前用户
- **输入**: DELETE /api/shares/1
- **预期结果**: HTTP 200, message="删除成功"

### TC-SHARE-008: 删除分享 - 他人的
- **前置条件**: 分享属于其他用户
- **输入**: DELETE /api/shares/9999
- **预期结果**: HTTP 404, error="分享不存在"

### TC-SHARE-009: 点赞 - 首次点赞
- **前置条件**: 分享 ID=1
- **输入**: POST /api/shares/1/like
- **预期结果**:
  - HTTP 200
  - liked=true
  - like_count+1

### TC-SHARE-010: 点赞 - 取消点赞
- **前置条件**: 用户已点赞
- **输入**: POST /api/shares/1/like
- **预期结果**:
  - HTTP 200
  - liked=false
  - like_count-1

### TC-SHARE-011: 点赞 - 多次点赞
- **前置条件**: 用户尝试重复点赞
- **输入**: POST /api/shares/1/like (再次)
- **预期结果**: toggle 行为（取消点赞）

### TC-SHARE-012: 评论 - 正常
- **前置条件**: 分享 ID=1
- **输入**: {"content": "太棒了！"}
- **预期结果**:
  - HTTP 201
  - 返回 comment 对象
  - comment_count+1

### TC-SHARE-013: 评论 - 内容为空
- **前置条件**: 无
- **输入**: {"content": ""}
- **预期结果**: HTTP 400, error="评论内容不能为空"

### TC-SHARE-014: 获取评论列表
- **前置条件**: 分享有评论
- **输入**: GET /api/shares/1/comments
- **预期结果**:
  - HTTP 200
  - 按时间倒序

### TC-SHARE-015: 获取排行榜
- **前置条件**: 有分享数据
- **输入**: GET /api/shares/ranking?limit=10
- **预期结果**:
  - HTTP 200
  - 按 like_count 降序

---

## 7. 天气系统模块测试用例

### TC-WEATHER-001: 获取今日天气 - 已生成
- **前置条件**: 用户今日天气已存在
- **输入**: GET /api/weather
- **预期结果**:
  - HTTP 200
  - 返回 weather 对象

### TC-WEATHER-002: 获取今日天气 - 新生成
- **前置条件**: 用户今日无天气记录
- **输入**: GET /api/weather
- **预期结果**:
  - HTTP 200
  - 自动生成天气
  - 返回生成的天气

### TC-WEATHER-003: 获取天气预报
- **前置条件**: 有未来天气记录
- **输入**: GET /api/weather/forecast
- **预期结果**:
  - HTTP 200
  - 返回最多7天预报

### TC-WEATHER-004: 天气概率分布
- **前置条件**: 大量用户获取天气
- **输入**: 统计 1000 次天气生成
- **预期结果**:
  - sunny ≈ 25%
  - cloudy ≈ 35%
  - rainy ≈ 20%
  - storm ≈ 10%
  - snow ≈ 10%

### TC-WEATHER-005: 晴天效果
- **前置条件**: 天气 sunny
- **输入**: 浇水
- **预期结果**: 经验 = 10 × 2.0 = 20

### TC-WEATHER-006: 多云效果
- **前置条件**: 天气 cloudy
- **输入**: 浇水
- **预期结果**: 经验 = 10 × 1.0 = 10

### TC-WEATHER-007: 小雨效果
- **前置条件**: 天气 rainy
- **输入**: 浇水
- **预期结果**: 经验 = 10 × 1.5 = 15

### TC-WEATHER-008: 暴雨效果
- **前置条件**: 天气 storm
- **输入**: 浇水
- **预期结果**: HTTP 400, health-5

---

## 8. 用户资料模块测试用例

### TC-PROFILE-001: 获取个人资料
- **前置条件**: 用户已登录
- **输入**: GET /api/user/profile
- **预期结果**:
  - HTTP 200
  - 包含 user 和 stats

### TC-PROFILE-002: 统计数据准确性
- **前置条件**: 用户有树和习惯
- **输入**: GET /api/user/profile
- **预期结果**: stats.total_trees 正确

### TC-PROFILE-003: 更新用户名 - 正常
- **前置条件**: 用户已登录
- **输入**: PUT /api/user/profile {"username": "newname"}
- **预期结果**:
  - HTTP 200
  - username="newname"

### TC-PROFILE-004: 更新用户名 - 被占用
- **前置条件**: 用户名 "taken" 已被使用
- **输入**: PUT /api/user/profile {"username": "taken"}
- **预期结果**: HTTP 409, error="用户名已被使用"

### TC-PROFILE-005: 更新头像
- **前置条件**: 用户已登录
- **输入**: PUT /api/user/profile {"avatar": "/avatar/custom.png"}
- **预期结果**:
  - HTTP 200
  - avatar 已更新

### TC-PROFILE-006: 获取用户统计
- **前置条件**: 用户有活动记录
- **输入**: GET /api/user/stats
- **预期结果**:
  - HTTP 200
  - 包含 total_experience, tree_count, max_streak, total_checkins

### TC-PROFILE-007: 无树用户统计
- **前置条件**: 用户无树
- **输入**: GET /api/user/stats
- **预期结果**:
  - HTTP 200
  - total_experience=0, tree_count=0

### TC-PROFILE-008: 无习惯用户统计
- **前置条件**: 用户无习惯
- **输入**: GET /api/user/stats
- **预期结果**: max_streak=0, total_checkins=0

---

## 9. 测试数据准备

### 9.1 测试用户
| username | email | password |
|----------|-------|----------|
| testuser1 | test1@example.com | pass123456 |
| testuser2 | test2@example.com | pass123456 |

### 9.2 测试树
| name | tree_type | level |
|------|-----------|-------|
| 测试树1 | default | 3 |
| 测试树2 | flower | 1 |

### 9.3 测试习惯
| title | frequency | current_streak |
|-------|-----------|----------------|
| 早起 | daily | 5 |
| 读书 | weekly | 2 |

---

## 10. 边界测试用例

| ID | 场景 | 输入 | 预期 |
|----|------|------|------|
| BT-001 | 空字符串 | username="" | 400 错误 |
| BT-002 | 超长字符串 | username="a"*100 | 正常或截断 |
| BT-003 | SQL注入 | username="'; DROP TABLE users;--" | 正常处理 |
| BT-004 | XSS | username="<script>alert(1)</script>" | 转义存储 |
| BT-005 | 负数ID | GET /api/trees/-1 | 404 错误 |
| BT-006 | 超大ID | GET /api/trees/999999999 | 404 错误 |
| BT-007 | 空数组 | positions=[] | 200 成功 |
| BT-008 | 分页超限 | per_page=1000 | 限制在100以内 |

---

## 11. 性能测试用例

| ID | 场景 | 指标 |
|----|------|------|
| PT-001 | 100条树列表查询 | < 200ms |
| PT-002 | 1000条分享分页 | < 500ms |
| PT-003 | 30天打卡记录查询 | < 300ms |
| PT-004 | 并发浇水10请求 | 无数据竞争 |
