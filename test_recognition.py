#!/usr/bin/env python3
"""
测试识别引擎的功能
"""

from recognition_engine import RecognitionEngine


def test_recognition():
    """测试识别功能"""
    engine = RecognitionEngine()
    
    test_cases = [
        {
            "name": "快递信息",
            "text": "【顺丰速运】亲，您的包裹SF1234567890123已到达人民路301号，请联系王师傅13800138000"
        },
        {
            "name": "数据库信息",
            "text": "MySQL数据库上线：host: 192.168.1.100, port: 3306, 账号admin, 密码888888, database: prod_db"
        },
        {
            "name": "身份证信息",
            "text": "姓名: 张三 身份证: 110101199001011234"
        },
        {
            "name": "银行卡信息",
            "text": "工商银行卡号: 6222021234567890123 持卡人: 李四"
        },
        {
            "name": "WiFi信息",
            "text": "WiFi: CoffeeShop-5G 密码: coffee2024pass WPA2加密"
        },
        {
            "name": "社交账号",
            "text": "微信账号: user123 密码: wechat_pass_456 邮箱: user@example.com 手机: 13912345678"
        },
        {
            "name": "网站账号",
            "text": "https://example.com 用户名: webuser 密码: web_pass_789"
        }
    ]
    
    print("=" * 80)
    print("识别引擎测试")
    print("=" * 80)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {case['name']}")
        print(f"输入文本: {case['text']}")
        print("-" * 80)
        
        info, confidence = engine.recognize(case['text'])
        
        if info:
            print(f"✅ 识别成功！")
            print(f"类型: {info.info_type}")
            print(f"置信度: {confidence:.0%}")
            print(f"提取的字段:")
            
            info_dict = info.to_dict()
            for key, value in info_dict.items():
                if key in ['info_type', 'created_at', 'updated_at', 'tags', 'raw_text', 'notes']:
                    continue
                if value:
                    print(f"  - {key}: {value}")
        else:
            print(f"❌ 识别失败（置信度: {confidence:.0%}）")
        
        print("=" * 80)


if __name__ == "__main__":
    test_recognition()
