# 系统架构设计文档

## 概述

智能敏感信息管理器是一个跨平台的桌面应用，采用分层架构设计，核心特性是智能识别和安全存储。

## 技术栈

- **编程语言**: Python 3.7+
- **GUI 框架**: PyQt5
- **数据库**: SQLite
- **加密库**: cryptography (AES-256)
- **模式匹配**: Python 正则表达式

## 架构分层

### 1. UI 层 (ui/)

负责用户界面展示和交互。

#### 主要组件

- **main_window.py**: 主窗口
  - 工具栏：添加、刷新、锁定按钮
  - 搜索和筛选区域
  - 列表视图：显示所有信息项
  - 详情视图：显示选中项的详细信息
  - 状态栏：显示统计和状态

- **add_dialog.py**: 添加/编辑对话框
  - 智能识别区域（粘贴文本）
  - 基本信息表单
  - 动态字段表单（根据类型变化）
  - 验证逻辑

- **widgets.py**: 自定义控件
  - FieldWidget：字段显示控件（支持复制和显示/隐藏）
  - InfoDetailWidget：信息详情显示控件

#### 设计模式

- **MVC 模式**: UI 层作为 View，通过 Controller 访问数据
- **信号-槽机制**: 使用 PyQt 的信号槽实现组件通信
- **组合模式**: 通过组合自定义控件构建复杂界面

### 2. 控制器层 (core/controller.py)

业务逻辑层，协调 UI、AI 和存储层。

#### 主要职责

- 初始化和管理各个识别器
- 调度文本识别流程
- 协调数据的 CRUD 操作
- 管理锁定/解锁状态
- 提供统计信息

#### 核心方法

```python
recognize_text(text) -> RecognitionResult  # 智能识别
add_item(item) -> int                       # 添加
update_item(item) -> bool                   # 更新
delete_item(id) -> bool                     # 删除
get_all_items(type) -> List[InfoItem]       # 查询
search_items(keyword) -> List[InfoItem]     # 搜索
```

### 3. AI 识别引擎 (ai/)

负责智能识别文本中的敏感信息。

#### 组件结构

- **recognizer.py**: 识别器基类
  - 定义通用识别流程
  - 关键词匹配
  - 模式提取
  - 置信度计算

- **express_recognizer.py**: 快递识别器
  - 识别快递公司（支持10+家快递）
  - 提取快递单号（多种格式）
  - 提取联系人和电话
  - 提取地址信息

- **database_recognizer.py**: 数据库识别器
  - 识别数据库类型（8种主流数据库）
  - 提取主机地址（IP/域名）
  - 提取端口号
  - 提取用户名和密码

- **card_recognizer.py**: 银行卡识别器
  - 识别银行名称
  - 提取16-19位卡号
  - 提取持卡人姓名
  - 提取有效期和CVV

- **account_recognizer.py**: 账号识别器
  - 识别网站名称
  - 提取URL
  - 提取用户名、密码、邮箱

#### 识别算法

**两阶段识别**：

1. **关键词匹配阶段**
   - 检查文本中是否包含特定关键词
   - 计算关键词匹配度
   - 初步判断信息类型

2. **模式提取阶段**
   - 使用正则表达式提取结构化信息
   - 多模式匹配（优先级顺序）
   - 上下文分析（基于关键词定位）

**置信度计算**：

```
置信度 = 基础分(0.5) + 关键词匹配度(0-0.5)
```

- 基础分：找到任何数据给予0.5
- 关键词匹配度：匹配关键词数量 / 总关键词数量 * 0.5

**最佳匹配选择**：

- 对所有识别器运行识别
- 选择置信度最高的结果
- 阈值：置信度 > 0.5 认为有效

### 4. 数据模型层 (core/models.py)

定义数据结构。

#### 核心模型

**InfoItem**: 信息项
```python
- id: 主键
- info_type: 类型（express/database/card/account）
- title: 标题
- data: JSON数据（字段根据类型不同）
- tags: 标签
- notes: 备注
- created_at: 创建时间
- updated_at: 更新时间
```

**RecognitionResult**: 识别结果
```python
- info_type: 识别出的类型
- confidence: 置信度
- data: 提取的数据
- matched_patterns: 匹配的模式列表
```

### 5. 安全层 (core/security.py)

负责加密和安全管理。

#### 加密方案

**密钥派生**：
- 算法：PBKDF2
- 哈希函数：SHA-256
- 迭代次数：100,000
- 盐值长度：16字节（随机生成）
- 密钥长度：32字节（AES-256）

**数据加密**：
- 算法：AES-256
- 模式：CBC（密码块链接）
- IV：16字节（每次加密随机生成）
- 填充：PKCS7

**加密流程**：
```
1. 用户输入密码
2. PBKDF2 派生 32 字节密钥
3. 生成随机 IV
4. 使用 AES-256-CBC 加密数据
5. 存储：Base64(IV + 密文)
```

**解密流程**：
```
1. Base64 解码
2. 提取 IV（前16字节）
3. 提取密文（剩余部分）
4. 使用密钥和 IV 解密
5. 移除填充
```

#### 安全特性

- **密码不存储**: 仅存储密码哈希用于验证
- **盐值随机**: 每个数据库独立盐值
- **自动锁定**: 5分钟无操作自动锁定
- **内存清理**: 锁定时清除密钥

### 6. 存储层 (storage/database.py)

负责数据持久化。

#### 数据库设计

**config 表**: 配置信息
```sql
CREATE TABLE config (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
)
```
存储：salt（盐值）、password_hash（密码哈希）

**info_items 表**: 信息项
```sql
CREATE TABLE info_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    info_type TEXT NOT NULL,
    title TEXT NOT NULL,
    data TEXT NOT NULL,           -- 加密的JSON数据
    tags TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
```

**索引**：
- idx_info_type: 按类型查询
- idx_title: 按标题搜索

#### 数据流

**写入流程**：
```
InfoItem -> 序列化 -> 加密 -> Base64 -> SQLite
```

**读取流程**：
```
SQLite -> Base64解码 -> 解密 -> 反序列化 -> InfoItem
```

## 数据流图

```
┌──────────┐
│   用户   │
└────┬─────┘
     │ 粘贴文本
     ▼
┌─────────────────┐
│   UI Layer      │
│  (add_dialog)   │
└────┬────────────┘
     │ 调用识别
     ▼
┌─────────────────┐
│  Controller     │
│  (recognize)    │
└────┬────────────┘
     │
     ├─────────┬─────────┬─────────┐
     ▼         ▼         ▼         ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│Express │ │Database│ │  Card  │ │Account │
│Recogn. │ │Recogn. │ │Recogn. │ │Recogn. │
└────┬───┘ └───┬────┘ └───┬────┘ └───┬────┘
     │         │          │          │
     └─────────┴──────────┴──────────┘
               │ 返回最佳结果
               ▼
     ┌─────────────────┐
     │   Controller    │
     │  (add_item)     │
     └────┬────────────┘
          │
          ▼
     ┌─────────────────┐
     │ Security Layer  │
     │   (encrypt)     │
     └────┬────────────┘
          │
          ▼
     ┌─────────────────┐
     │ Storage Layer   │
     │   (SQLite)      │
     └─────────────────┘
```

## 扩展点

### 添加新的识别器

1. 在 `ai/` 目录创建新文件
2. 继承 `BaseRecognizer`
3. 实现 `_extract_data()` 方法
4. 在 `Controller._init_recognizers()` 中注册

示例：
```python
class CustomRecognizer(BaseRecognizer):
    def __init__(self):
        super().__init__()
        self.info_type = "custom"
        self.keywords = ["关键词1", "关键词2"]
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        data = {}
        # 提取逻辑
        return data
```

### 添加新的字段

修改对应的 `_create_*_fields()` 方法和 `_display_*_fields()` 方法。

### 自定义加密算法

修改 `core/security.py` 中的 `encrypt()` 和 `decrypt()` 方法。

## 性能优化

1. **延迟加载**: 列表仅显示摘要，详情按需加载
2. **索引优化**: 在常用查询字段上创建索引
3. **内存管理**: 及时清理不用的数据
4. **数据库连接**: 使用上下文管理器自动关闭连接

## 安全考虑

1. **密码强度**: 建议至少6位，支持配置
2. **会话超时**: 5分钟自动锁定，可配置
3. **密钥存储**: 仅在内存中，不持久化
4. **输入验证**: 所有用户输入都进行验证
5. **错误处理**: 避免泄露敏感信息

## 跨平台支持

- **Windows**: 完全支持
- **macOS**: 完全支持
- **Linux**: 完全支持（需要安装 PyQt5 依赖）

## 未来改进

1. **导出功能**: 支持导出为加密的JSON/CSV
2. **密码生成器**: 内置强密码生成工具
3. **分类管理**: 自定义分类和标签
4. **多语言支持**: 国际化
5. **云同步**: 可选的加密云同步
6. **插件系统**: 支持第三方识别器插件
7. **批量导入**: 从文件批量导入
8. **审计日志**: 记录操作历史
