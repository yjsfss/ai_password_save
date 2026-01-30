import re

class SmartExtractor:
    """
    智能提取模块：利用正则和启发式规则识别并解析非结构化文本。
    """
    
    PATTERNS = {
        'express': {
            'name': '快递信息',
            'regex': [
                r'(?P<company>顺丰|SF|中通|圆通|申通|韵达|京东|邮政)',
                r'(?P<tracking_number>(?:SF|EMS|No\.?|单号)?\s*[A-Za-z0-9]{10,20})',
                r'(?P<phone>1[3-9]\d{9})',
                r'(?P<address>[\u4e00-\u9fa5]+[路街巷]\d+号|[\u4e00-\u9fa5]+省[\u4e00-\u9fa5]+市[\u4e00-\u9fa5]+)',
            ]
        },
        'database': {
            'name': '数据库账号',
            'regex': [
                r'(?P<host>(?:host[:：]?\s*)(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}|localhost|[\w\.-]+\.[a-z]{2,}))',
                r'(?P<port>(?:port[:：]?\s*)(\d{2,5}))',
                r'(?P<user>(?:user|账号|用户名)[:：]?\s*(\w+))',
                r'(?P<password>(?:password|pwd|密码)[:：]?\s*(\w+))',
                r'(?P<dbname>(?:database|db|数据库)[:：]?\s*(\w+))',
            ]
        },
        'login': {
            'name': '通用登录',
            'regex': [
                r'(?P<url>https?://[\w\.-]+(?:/[\w\.-]*)*)',
                r'(?P<username>(?:账号|用户名|Email|邮箱)[:：]?\s*([\w\.-]+@?[\w\.-]*))',
                r'(?P<password>(?:password|密码|pwd|Secret)[:：]?\s*(\S+))',
            ]
        }
    }

    @staticmethod
    def extract(text):
        """
        核心识别方法：返回识别到的类型和结构化字典。
        """
        results = []
        
        # 尝试匹配每种模式
        for category, config in SmartExtractor.PATTERNS.items():
            extracted_data = {}
            match_count = 0
            
            for pattern in config['regex']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    # 获取捕获组中非None且非完整匹配的值（如果有子组）
                    group_dict = match.groupdict()
                    for key, value in group_dict.items():
                        if value:
                            # 清理前缀
                            clean_value = SmartExtractor._cleanup_value(key, value)
                            extracted_data[key] = clean_value
                            match_count += 1
            
            # 如果匹配到的字段数达到一定阈值，认为匹配成功
            if match_count >= 2:
                results.append({
                    'category': category,
                    'category_name': config['name'],
                    'data': extracted_data,
                    'confidence': match_count
                })
        
        # 按置信度排序
        results.sort(key=lambda x: x['confidence'], reverse=True)
        return results[0] if results else None

    @staticmethod
    def _cleanup_value(key, value):
        """清理提取出的值，去掉提示词"""
        prefixes = ['host', 'port', 'user', '账号', '用户名', 'password', 'pwd', '密码', 'database', 'db', '数据库', 'url', 'Email', '邮箱', 'SF', '：', ':', ' ']
        cleaned = value
        for p in prefixes:
            if cleaned.lower().startswith(p.lower()):
                cleaned = cleaned[len(p):].lstrip(':： ')
        return cleaned.strip()

if __name__ == "__main__":
    # 测试代码
    test_texts = [
        "【顺丰速运】亲，您的包裹SF123456已到达人民路301号，请联系王师傅13800138000",
        "MySQL数据库上线：host: 192.168.1.100, 账号admin, 密码888888, 数据库test_db",
        "登录信息：https://github.com, 账号: example@mail.com, 密码: mysecretpassword"
    ]
    
    extractor = SmartExtractor()
    for t in test_texts:
        print(f"Input: {t}")
        print(f"Extracted: {extractor.extract(t)}")
        print("-" * 20)
