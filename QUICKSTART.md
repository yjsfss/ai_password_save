# 快速开始

## 5分钟上手指南

### 第1步：确认Python环境

```bash
# 检查Python版本（需要3.7+）
python3 --version
```

### 第2步：运行演示

```bash
# 查看识别功能演示
python3 demo.py
```

### 第3步：启动应用

#### Linux/macOS:
```bash
./run.sh
# 或
python3 main.py
```

#### Windows:
```cmd
run.bat
REM 或
python main.py
```

### 第4步：设置主密码

首次启动时，设置一个强密码（至少12位）：
- 示例：`MySecure@Pass2024!`
- ⚠️ 请务必记住此密码，无法找回！

### 第5步：体验智能识别

#### 方法1：粘贴识别（推荐）

1. 复制以下测试文本：
```
【顺丰速运】您的包裹SF1234567890123已到达北京市朝阳区建国路88号，
请联系张师傅18612345678取件。
```

2. 点击"📋 粘贴识别"按钮
3. 查看自动识别结果
4. 确认并保存

#### 方法2：手动输入

1. 点击"✏️ 手动输入"按钮
2. 选择信息类型
3. 填写字段
4. 保存

### 第6步：管理信息

- **查看**：单击列表项，右侧显示详情
- **编辑**：选中后点击"编辑"
- **删除**：选中后点击"删除"
- **搜索**：使用顶部搜索框

## 更多测试数据

### 数据库信息
```
MySQL生产库：
host: db.example.com
port: 3306
用户: prod_admin
密码: Secure@2024!
database: ecommerce
```

### WiFi信息
```
办公室WiFi
名称: Company-5G
密码: Office2024!
加密: WPA2
```

### 网站账号
```
测试网站: https://test.example.com
用户名: testuser
密码: test123456
邮箱: user@example.com
```

## 下一步

- 阅读 [使用指南](USAGE.md) 了解完整功能
- 查看 [架构文档](ARCHITECTURE.md) 了解技术细节
- 查看 [README.md](README.md) 了解系统概览

## 常见问题

### Q: 提示"未找到Tkinter"？
**Windows**: 重新安装Python，勾选"tcl/tk"选项  
**Linux**: `sudo apt-get install python3-tk`  
**macOS**: 已内置

### Q: 识别不准确？
使用"手动输入"功能，或在识别结果页面手动修改字段。

### Q: 如何备份数据？
点击"💾 导出"按钮，导出JSON文件（注意：未加密）。

## 需要帮助？

- 查看文档：[README.md](README.md)
- 运行测试：`python3 test_recognition.py`
- 查看演示：`python3 demo.py`

---

**提示**：建议使用前先用测试数据熟悉功能，确保理解后再存储真实敏感信息。
