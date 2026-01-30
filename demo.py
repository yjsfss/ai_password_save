#!/usr/bin/env python3
"""
演示脚本 - 展示智能识别功能
"""

from recognition_engine import RecognitionEngine
from storage import SecureStorage
from config import Config
import tempfile
import os


def demo_recognition():
    """演示识别功能"""
    print("=" * 80)
    print("智能敏感信息管理器 - 识别演示")
    print("=" * 80)
    print()
    
    engine = RecognitionEngine()
    
    # 演示文本
    demo_texts = [
        {
            "name": "快递通知短信",
            "text": "【顺丰速运】尊敬的客户，您的快递SF9876543210已到达北京市朝阳区建国路88号，请联系张师傅18612345678取件。"
        },
        {
            "name": "生产数据库配置",
            "text": """
生产环境MySQL数据库配置信息：
host: db.example.com
port: 3306
username: prod_admin
password: SecureP@ssw0rd!2024
database: ecommerce_prod
注意：仅限运维人员使用
            """.strip()
        },
        {
            "name": "会议WiFi信息",
            "text": "会议室WiFi连接信息：网络名称 Conference_Room_A，密码 Meeting2024!，WPA2加密"
        },
        {
            "name": "测试账号",
            "text": "测试环境账号：网站 https://test.example.com，用户名 testuser，密码 test123456"
        }
    ]
    
    for i, demo in enumerate(demo_texts, 1):
        print(f"{i}. {demo['name']}")
        print("-" * 80)
        print(f"原始文本：\n{demo['text']}")
        print()
        
        # 识别
        info, confidence = engine.recognize(demo['text'])
        
        if info:
            print(f"✅ 识别结果：{info.info_type}（置信度：{confidence:.0%}）")
            print()
            print("提取的字段：")
            
            info_dict = info.to_dict()
            for key, value in info_dict.items():
                if key in ['info_type', 'created_at', 'updated_at', 'tags', 'raw_text', 'notes']:
                    continue
                if value:
                    # 敏感信息遮蔽
                    if key in ['password', 'cvv']:
                        value = '*' * len(str(value))
                    print(f"  • {key}: {value}")
        else:
            print(f"❌ 无法识别")
        
        print()
        print("=" * 80)
        print()


def demo_storage():
    """演示加密存储"""
    print("=" * 80)
    print("智能敏感信息管理器 - 加密存储演示")
    print("=" * 80)
    print()
    
    # 使用临时数据库
    temp_db = tempfile.mktemp(suffix='.db')
    master_password = "DemoPassword123!"
    
    try:
        print(f"1. 创建加密存储（密码：{master_password}）")
        storage = SecureStorage(temp_db, master_password)
        print("   ✓ 存储初始化成功")
        print()
        
        # 保存测试数据
        print("2. 保存测试数据")
        test_info = {
            'info_type': '数据库',
            'raw_text': 'test',
            'db_type': 'MySQL',
            'host': '192.168.1.100',
            'port': '3306',
            'username': 'admin',
            'password': 'secret123',
            'database_name': 'test_db',
            'created_at': '2024-01-30T12:00:00',
            'updated_at': '2024-01-30T12:00:00',
            'tags': [],
            'notes': '测试数据库'
        }
        
        info_id = storage.save_info(test_info)
        print(f"   ✓ 数据已加密保存（ID：{info_id}）")
        print()
        
        # 读取数据
        print("3. 读取并解密数据")
        loaded_info = storage.get_info(info_id)
        if loaded_info:
            print("   ✓ 解密成功")
            print(f"   类型：{loaded_info['info_type']}")
            print(f"   主机：{loaded_info['host']}")
            print(f"   密码：{'*' * len(loaded_info['password'])}（已遮蔽）")
        else:
            print("   ✗ 解密失败")
        print()
        
        # 统计
        print("4. 统计信息")
        stats = storage.get_statistics()
        for info_type, count in stats.items():
            print(f"   {info_type}: {count} 条")
        print()
        
        print("✓ 演示完成")
        
    except Exception as e:
        print(f"✗ 错误：{e}")
    finally:
        # 清理临时文件
        if os.path.exists(temp_db):
            os.remove(temp_db)
            print(f"\n临时数据库已删除：{temp_db}")


def main():
    """主函数"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "智能敏感信息管理器 - 功能演示" + " " * 28 + "║")
    print("╚" + "═" * 78 + "╝")
    print("\n")
    
    # 演示识别功能
    demo_recognition()
    
    # 演示存储功能
    demo_storage()
    
    print()
    print("=" * 80)
    print("提示：运行 'python main.py' 启动完整的GUI应用")
    print("=" * 80)


if __name__ == "__main__":
    main()
