# 开发指南

## 开发环境设置

### 1. 克隆仓库
```bash
git clone <repository-url>
cd smart-info-manager
```

### 2. 创建虚拟环境
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 运行应用
```bash
python main.py
```

## 项目结构

```
smart-info-manager/
├── ai/                     # AI 识别引擎
│   ├── recognizer.py       # 基类
│   ├── express_recognizer.py
│   ├── database_recognizer.py
│   ├── card_recognizer.py
│   └── account_recognizer.py
├── core/                   # 核心业务逻辑
│   ├── controller.py       # 主控制器
│   ├── models.py          # 数据模型
│   └── security.py        # 安全加密
├── storage/               # 数据存储
│   └── database.py        # SQLite 数据库
├── ui/                    # 用户界面
│   ├── main_window.py     # 主窗口
│   ├── add_dialog.py      # 添加/编辑对话框
│   └── widgets.py         # 自定义控件
├── config.py              # 配置文件
├── main.py                # 应用入口
└── requirements.txt       # 依赖列表
```

## 代码规范

### Python 风格
- 遵循 PEP 8 规范
- 使用 4 空格缩进
- 类名使用大驼峰命名法 (CamelCase)
- 函数和变量使用小写下划线命名法 (snake_case)
- 私有方法以单下划线开头

### 文档字符串
```python
def function_name(param1, param2):
    """
    函数功能简述
    
    Args:
        param1: 参数1说明
        param2: 参数2说明
    
    Returns:
        返回值说明
    """
    pass
```

### 注释
- 只对复杂逻辑添加注释
- 保持代码自解释
- 避免过度注释

## 添加新功能

### 添加新的识别器

1. 在 `ai/` 目录创建新文件 `new_recognizer.py`
2. 继承 `BaseRecognizer` 类
3. 实现识别逻辑

```python
from ai.recognizer import BaseRecognizer
from typing import Dict, Any

class NewRecognizer(BaseRecognizer):
    def __init__(self):
        super().__init__()
        self.info_type = "new_type"
        self.keywords = ["关键词1", "关键词2"]
    
    def _extract_data(self, text: str) -> Dict[str, Any]:
        data = {}
        # 实现提取逻辑
        return data
```

4. 在 `Controller` 中注册识别器

```python
# core/controller.py
from ai.new_recognizer import NewRecognizer

def _init_recognizers(self):
    self.recognizers = [
        # ...existing recognizers...
        NewRecognizer(),
    ]
```

5. 在 `config.py` 中添加类型定义

```python
INFO_TYPES = {
    # ...existing types...
    "new_type": "新类型",
}
```

6. 在 UI 中添加支持（`add_dialog.py` 和 `widgets.py`）

### 添加新的配置项

在 `config.py` 中添加：
```python
NEW_CONFIG_ITEM = "value"
```

### 修改数据库结构

⚠️ 注意：修改数据库结构需要考虑数据迁移！

1. 修改 `storage/database.py` 中的表结构
2. 实现数据迁移逻辑
3. 更新版本号

## 测试

### 手动测试
使用 `TEST_EXAMPLES.md` 中的示例进行测试

### 测试清单
- [ ] 首次设置密码
- [ ] 解锁/锁定功能
- [ ] 添加各类信息
- [ ] 智能识别功能
- [ ] 编辑功能
- [ ] 删除功能
- [ ] 搜索功能
- [ ] 筛选功能
- [ ] 复制字段
- [ ] 显示/隐藏密码
- [ ] 自动锁定
- [ ] 数据加密/解密

### 单元测试
```python
# 创建 tests/ 目录
# 添加测试文件 test_*.py

import unittest
from ai.express_recognizer import ExpressRecognizer

class TestExpressRecognizer(unittest.TestCase):
    def setUp(self):
        self.recognizer = ExpressRecognizer()
    
    def test_recognize_express(self):
        text = "【顺丰速运】SF123456"
        result = self.recognizer.recognize(text)
        self.assertEqual(result.info_type, "express")
        self.assertIn("company", result.data)
```

## 调试

### 启用调试模式
在 `config.py` 中添加：
```python
DEBUG = True
```

### 查看日志
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 常见问题

**Q: 导入错误**
A: 确保在项目根目录运行，或者将项目目录添加到 PYTHONPATH

**Q: 数据库锁定错误**
A: 关闭所有应用实例，删除数据库文件重新开始

**Q: PyQt5 显示问题**
A: 
- Linux: 安装 `python3-pyqt5` 和相关依赖
- 确保显示服务器正常运行

## 打包发布

### Windows
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="SmartInfoManager" main.py
```

### macOS
```bash
pip install py2app
python setup.py py2app
```

### Linux
```bash
pip install pyinstaller
pyinstaller --onefile --name="smart-info-manager" main.py
```

## 贡献指南

### 提交流程

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### Pull Request 要求

- 描述清楚改动内容和原因
- 确保代码符合规范
- 添加必要的测试
- 更新相关文档

### 代码审查

所有 PR 需要经过代码审查才能合并。

## 版本发布

### 版本号规范
遵循 [语义化版本](https://semver.org/lang/zh-CN/)：
- 主版本号：不兼容的 API 修改
- 次版本号：向下兼容的功能性新增
- 修订号：向下兼容的问题修正

### 发布清单
- [ ] 更新版本号
- [ ] 更新 CHANGELOG
- [ ] 运行所有测试
- [ ] 更新文档
- [ ] 创建 Git 标签
- [ ] 构建发布包
- [ ] 发布到平台

## 性能优化建议

1. **数据库查询优化**
   - 使用索引
   - 避免频繁的全表扫描
   - 批量操作

2. **UI 响应优化**
   - 长时间操作使用线程
   - 延迟加载
   - 缓存常用数据

3. **内存优化**
   - 及时释放不用的对象
   - 避免内存泄漏
   - 使用生成器处理大量数据

## 安全注意事项

1. **密码处理**
   - 永远不要明文存储密码
   - 使用强哈希算法
   - 添加盐值

2. **数据加密**
   - 使用成熟的加密库
   - 定期更新依赖
   - 安全地生成密钥

3. **输入验证**
   - 验证所有用户输入
   - 防止 SQL 注入
   - 防止路径遍历

4. **错误处理**
   - 不要在错误消息中泄露敏感信息
   - 记录错误但保护隐私
   - 优雅地处理异常

## 许可证

MIT License - 查看 LICENSE 文件了解详情

## 联系方式

- Issue Tracker: GitHub Issues
- Email: dev@example.com
- Documentation: See README.md

## 相关资源

- [PyQt5 文档](https://www.riverbankcomputing.com/static/Docs/PyQt5/)
- [cryptography 文档](https://cryptography.io/)
- [Python PEP 8](https://www.python.org/dev/peps/pep-0008/)
- [SQLite 文档](https://www.sqlite.org/docs.html)
