#!/usr/bin/env python3
"""
项目验证脚本 - 检查所有模块是否正常工作
"""

import sys
import os

def verify_imports():
    """验证所有模块可以正常导入"""
    print("=" * 80)
    print("1. 验证模块导入")
    print("=" * 80)
    
    modules = [
        'config',
        'models',
        'recognition_engine',
        'storage',
        'utils',
    ]
    
    failed = []
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except Exception as e:
            print(f"  ✗ {module}: {e}")
            failed.append(module)
    
    print()
    return len(failed) == 0


def verify_recognition():
    """验证识别引擎"""
    print("=" * 80)
    print("2. 验证识别引擎")
    print("=" * 80)
    
    try:
        from recognition_engine import RecognitionEngine
        engine = RecognitionEngine()
        
        test_text = "【顺丰速运】包裹SF123456已到达，联系王师傅13800138000"
        info, confidence = engine.recognize(test_text)
        
        if info and confidence > 0.5:
            print(f"  ✓ 快递识别成功 (置信度: {confidence:.0%})")
        else:
            print(f"  ✗ 快递识别失败")
            return False
        
        test_text = "MySQL: host: 192.168.1.100, 用户admin, 密码888888"
        info, confidence = engine.recognize(test_text)
        
        if info and confidence > 0.5:
            print(f"  ✓ 数据库识别成功 (置信度: {confidence:.0%})")
        else:
            print(f"  ✗ 数据库识别失败")
            return False
        
        print()
        return True
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        print()
        return False


def verify_storage():
    """验证加密存储"""
    print("=" * 80)
    print("3. 验证加密存储")
    print("=" * 80)
    
    try:
        import tempfile
        from storage import SecureStorage
        
        # 使用临时数据库
        temp_db = tempfile.mktemp(suffix='.db')
        
        try:
            # 创建存储
            storage = SecureStorage(temp_db, "test_password")
            print("  ✓ 存储创建成功")
            
            # 保存数据
            test_info = {
                'info_type': '测试',
                'raw_text': 'test',
                'created_at': '2024-01-30T12:00:00',
                'updated_at': '2024-01-30T12:00:00',
                'tags': [],
                'notes': 'test'
            }
            
            info_id = storage.save_info(test_info)
            print("  ✓ 数据保存成功")
            
            # 读取数据
            loaded_info = storage.get_info(info_id)
            if loaded_info:
                print("  ✓ 数据读取成功")
            else:
                print("  ✗ 数据读取失败")
                return False
            
            # 删除数据
            storage.delete_info(info_id)
            print("  ✓ 数据删除成功")
            
            print()
            return True
        finally:
            # 清理临时文件
            if os.path.exists(temp_db):
                os.remove(temp_db)
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        print()
        return False


def verify_models():
    """验证数据模型"""
    print("=" * 80)
    print("4. 验证数据模型")
    print("=" * 80)
    
    try:
        from models import (
            ExpressInfo, DatabaseInfo, BankCardInfo, IDCardInfo,
            SocialAccountInfo, WiFiInfo, WebsiteAccountInfo
        )
        
        # 测试创建对象
        express = ExpressInfo(
            raw_text="test",
            tracking_number="SF123456",
            courier_company="顺丰"
        )
        print("  ✓ ExpressInfo")
        
        database = DatabaseInfo(
            raw_text="test",
            db_type="MySQL",
            host="localhost"
        )
        print("  ✓ DatabaseInfo")
        
        # 测试序列化
        express_dict = express.to_dict()
        if 'tracking_number' in express_dict:
            print("  ✓ 序列化成功")
        else:
            print("  ✗ 序列化失败")
            return False
        
        print()
        return True
    except Exception as e:
        print(f"  ✗ 错误: {e}")
        print()
        return False


def verify_files():
    """验证必要文件存在"""
    print("=" * 80)
    print("5. 验证项目文件")
    print("=" * 80)
    
    required_files = [
        'main.py',
        'gui.py',
        'recognition_engine.py',
        'models.py',
        'storage.py',
        'config.py',
        'utils.py',
        'README.md',
        'QUICKSTART.md',
        'USAGE.md',
        'LICENSE',
        'requirements.txt',
        '.gitignore',
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} (缺失)")
            missing.append(file)
    
    print()
    return len(missing) == 0


def main():
    """主函数"""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 23 + "项目验证 - 智能敏感信息管理器" + " " * 24 + "║")
    print("╚" + "═" * 78 + "╝")
    print("\n")
    
    results = []
    
    # 执行验证
    results.append(("模块导入", verify_imports()))
    results.append(("识别引擎", verify_recognition()))
    results.append(("加密存储", verify_storage()))
    results.append(("数据模型", verify_models()))
    results.append(("项目文件", verify_files()))
    
    # 汇总结果
    print("=" * 80)
    print("验证结果汇总")
    print("=" * 80)
    
    all_passed = True
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    print()
    
    if all_passed:
        print("╔" + "═" * 78 + "╗")
        print("║" + " " * 30 + "✅ 所有验证通过！" + " " * 31 + "║")
        print("║" + " " * 78 + "║")
        print("║" + " " * 23 + "项目已就绪，可以开始使用。" + " " * 24 + "║")
        print("║" + " " * 78 + "║")
        print("║" + " " * 20 + "运行 'python3 main.py' 启动应用" + " " * 21 + "║")
        print("╚" + "═" * 78 + "╝")
        return 0
    else:
        print("╔" + "═" * 78 + "╗")
        print("║" + " " * 30 + "❌ 验证未通过！" + " " * 31 + "║")
        print("║" + " " * 78 + "║")
        print("║" + " " * 25 + "请检查上述失败项。" + " " * 27 + "║")
        print("╚" + "═" * 78 + "╝")
        return 1


if __name__ == "__main__":
    sys.exit(main())
