# 项目结构说明

## 目录树

```
smart_info_manager/
├── main.py                 # 应用程序入口
├── gui.py                  # GUI界面层（Tkinter）
├── recognition_engine.py   # 智能识别引擎
├── models.py              # 数据模型定义
├── storage.py             # 加密存储层
├── config.py              # 配置管理
├── utils.py               # 工具函数
│
├── test_recognition.py    # 识别功能测试
├── demo.py                # 功能演示脚本
│
├── run.sh                 # Linux/macOS 启动脚本
├── run.bat                # Windows 启动脚本
│
├── README.md              # 项目说明
├── QUICKSTART.md          # 快速开始
├── USAGE.md               # 使用指南
├── ARCHITECTURE.md        # 架构文档
├── PROJECT_STRUCTURE.md   # 项目结构（本文件）
├── LICENSE                # 许可证
├── requirements.txt       # 依赖列表
└── .gitignore            # Git忽略文件
```

## 核心模块

### main.py (511 字节)
- **作用**: 应用程序入口
- **功能**: 初始化配置，启动GUI
- **依赖**: config.py, gui.py

### gui.py (34,192 字节) ⭐️
- **作用**: 用户界面层
- **主要类**:
  - `LoginWindow`: 登录窗口
  - `MainWindow`: 主窗口
  - `RecognitionDialog`: 识别结果对话框
  - `InputDialog`: 手动输入对话框
  - `EditDialog`: 编辑对话框
  - `DetailDialog`: 详情查看对话框
- **技术**: Tkinter, ttk
- **依赖**: storage.py, recognition_engine.py, models.py, utils.py, config.py

### recognition_engine.py (16,606 字节) ⭐️
- **作用**: 智能识别引擎
- **主要类**:
  - `RecognitionEngine`: 识别引擎主类
- **识别器**:
  - 快递信息识别
  - 数据库账号识别
  - 身份证识别
  - 银行卡识别
  - WiFi信息识别
  - 社交账号识别
  - 网站账号识别
- **技术**: 正则表达式, 关键词匹配, 置信度评分
- **依赖**: models.py

### models.py (5,083 字节)
- **作用**: 数据模型定义
- **主要类**:
  - `BaseInfo`: 基类
  - `ExpressInfo`: 快递信息
  - `DatabaseInfo`: 数据库信息
  - `BankCardInfo`: 银行卡信息
  - `IDCardInfo`: 身份证信息
  - `SocialAccountInfo`: 社交账号
  - `WiFiInfo`: WiFi信息
  - `WebsiteAccountInfo`: 网站账号
  - `CreditCardInfo`: 信用卡信息
- **技术**: dataclass, 序列化/反序列化
- **依赖**: 标准库

### storage.py (12,199 字节) ⭐️
- **作用**: 加密存储和数据持久化
- **主要类**:
  - `CryptoManager`: 加密管理器
  - `SecureStorage`: 存储管理器
- **加密**:
  - 优先：AES-256-CBC (cryptography库)
  - 降级：XOR + PBKDF2 (标准库)
- **数据库**: SQLite3
- **依赖**: sqlite3, json, hashlib, base64, cryptography (可选)

### config.py (1,276 字节)
- **作用**: 配置管理
- **主要类**:
  - `Config`: 配置类
- **配置项**:
  - 应用信息
  - 数据目录路径
  - 窗口配置
  - 颜色主题
  - 支持的信息类型
- **依赖**: pathlib

### utils.py (2,316 字节)
- **作用**: 工具函数集合
- **功能**:
  - 密码哈希
  - 时间格式化
  - 数据遮蔽
  - 剪贴板操作
  - 数据验证（电话、邮箱、身份证）
- **依赖**: hashlib, re, tkinter

## 测试和演示

### test_recognition.py (1,983 字节)
- **作用**: 测试识别引擎
- **功能**: 测试7种信息类型的识别
- **用法**: `python3 test_recognition.py`

### demo.py (4,218 字节)
- **作用**: 功能演示
- **功能**:
  - 识别功能演示
  - 加密存储演示
- **用法**: `python3 demo.py`

## 启动脚本

### run.sh (936 字节)
- **平台**: Linux, macOS
- **功能**:
  - 检查Python版本
  - 检查依赖
  - 启动应用
- **用法**: `./run.sh`

### run.bat (590 字节)
- **平台**: Windows
- **功能**: 同 run.sh
- **用法**: `run.bat` 或双击运行

## 文档

### README.md (2,931 字节)
- 项目概览
- 系统架构流程图
- 核心模块说明
- 安装和运行
- 技术栈

### QUICKSTART.md (1,436 字节)
- 5分钟快速上手
- 测试数据示例
- 常见问题

### USAGE.md (2,377 字节)
- 详细使用指南
- 功能说明
- 支持的信息类型
- 安全建议
- 常见问题

### ARCHITECTURE.md (8,806 字节)
- 系统架构设计
- 模块详解
- 数据流
- 安全设计
- 扩展性设计

### PROJECT_STRUCTURE.md (本文件)
- 项目结构说明
- 模块功能介绍
- 文件大小统计

## 配置文件

### requirements.txt (170 字节)
- 可选依赖：cryptography
- 说明：标准库足以运行基本功能

### .gitignore (387 字节)
- Python 忽略项
- 虚拟环境
- IDE 配置
- 应用数据
- 临时文件

### LICENSE (1,492 字节)
- MIT License
- 免责声明
- 使用条款

## 代码统计

| 模块 | 行数（约） | 文件大小 | 复杂度 |
|------|----------|---------|--------|
| gui.py | 1,100 | 34 KB | ⭐️⭐️⭐️⭐️⭐️ |
| recognition_engine.py | 550 | 17 KB | ⭐️⭐️⭐️⭐️ |
| storage.py | 400 | 12 KB | ⭐️⭐️⭐️⭐️ |
| models.py | 180 | 5 KB | ⭐️⭐️ |
| utils.py | 90 | 2 KB | ⭐️⭐️ |
| config.py | 50 | 1 KB | ⭐️ |
| main.py | 20 | 0.5 KB | ⭐️ |
| **总计** | **~2,400** | **~72 KB** | - |

## 运行时数据

### 数据存储位置

- **Linux**: `~/.smart_info_manager/`
- **macOS**: `~/.smart_info_manager/`
- **Windows**: `C:\Users\<用户名>\.smart_info_manager\`

### 数据库结构

```sql
-- 信息表
CREATE TABLE information (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    info_type TEXT NOT NULL,
    encrypted_data TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    tags TEXT,
    search_index TEXT
);

-- 配置表
CREATE TABLE config (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- 索引
CREATE INDEX idx_info_type ON information(info_type);
CREATE INDEX idx_created_at ON information(created_at);
```

## 依赖关系图

```
main.py
 └─> gui.py
      ├─> storage.py
      │    └─> models.py
      ├─> recognition_engine.py
      │    └─> models.py
      ├─> utils.py
      └─> config.py
```

## 扩展点

### 添加新的信息类型
1. `models.py`: 添加新的数据类
2. `recognition_engine.py`: 添加识别器
3. `config.py`: 更新INFO_TYPES列表

### 添加新的加密算法
1. `storage.py`: 在CryptoManager中实现

### 添加新的识别算法
1. `recognition_engine.py`: 添加新的识别方法

## 开发建议

### 代码规范
- Python风格：PEP 8
- 命名：snake_case (函数/变量), PascalCase (类)
- 注释：中文注释，英文docstring
- 类型提示：关键函数添加

### 测试流程
1. 运行 `python3 test_recognition.py` 测试识别
2. 运行 `python3 demo.py` 测试存储
3. 手动测试GUI功能

### 部署建议
1. 打包：使用 PyInstaller
2. 分发：提供源码和可执行文件
3. 更新：版本号管理

## 性能指标

- **启动时间**: < 2秒
- **识别速度**: < 100ms
- **加密/解密**: < 50ms
- **数据库查询**: < 10ms
- **内存占用**: < 50MB

## 兼容性

- **Python**: 3.7+
- **操作系统**: Windows 7+, macOS 10.12+, Linux
- **屏幕分辨率**: 最低 1024x768
- **依赖**: Tkinter (标准库), SQLite3 (标准库)

## 待优化项

1. 识别准确率提升（机器学习）
2. GUI美化（主题支持）
3. 多语言支持（i18n）
4. 云同步功能（端到端加密）
5. 浏览器插件集成

---

**最后更新**: 2024-01-30
