"""
控制器模块 - 业务逻辑层
"""
from typing import List, Optional
from core.models import InfoItem, RecognitionResult
from storage.database import DatabaseManager
from ai.express_recognizer import ExpressRecognizer
from ai.database_recognizer import DatabaseRecognizer
from ai.card_recognizer import CardRecognizer
from ai.account_recognizer import AccountRecognizer


class Controller:
    """主控制器"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self._init_recognizers()
    
    def _init_recognizers(self):
        """初始化识别器"""
        self.recognizers = [
            ExpressRecognizer(),
            DatabaseRecognizer(),
            CardRecognizer(),
            AccountRecognizer(),
        ]
    
    def is_first_run(self) -> bool:
        """检查是否首次运行"""
        return self.db.is_first_run()
    
    def setup_password(self, password: str) -> bool:
        """设置主密码"""
        return self.db.setup_password(password)
    
    def unlock(self, password: str) -> bool:
        """解锁"""
        return self.db.unlock(password)
    
    def lock(self):
        """锁定"""
        self.db.lock()
    
    def is_locked(self) -> bool:
        """检查是否锁定"""
        return self.db.is_locked()
    
    def recognize_text(self, text: str) -> RecognitionResult:
        """
        智能识别文本
        返回最佳匹配结果
        """
        best_result = RecognitionResult()
        best_result.confidence = 0.0
        
        for recognizer in self.recognizers:
            result = recognizer.recognize(text)
            if result.confidence > best_result.confidence:
                best_result = result
        
        return best_result
    
    def add_item(self, item: InfoItem) -> Optional[int]:
        """添加信息项"""
        return self.db.add_item(item)
    
    def update_item(self, item: InfoItem) -> bool:
        """更新信息项"""
        return self.db.update_item(item)
    
    def delete_item(self, item_id: int) -> bool:
        """删除信息项"""
        return self.db.delete_item(item_id)
    
    def get_item(self, item_id: int) -> Optional[InfoItem]:
        """获取信息项"""
        return self.db.get_item(item_id)
    
    def get_all_items(self, info_type: str = None) -> List[InfoItem]:
        """获取所有信息项"""
        return self.db.get_all_items(info_type)
    
    def search_items(self, keyword: str) -> List[InfoItem]:
        """搜索信息项"""
        return self.db.search_items(keyword)
    
    def get_statistics(self) -> dict:
        """获取统计信息"""
        all_items = self.get_all_items()
        
        stats = {
            'total': len(all_items),
            'express': 0,
            'database': 0,
            'card': 0,
            'account': 0
        }
        
        for item in all_items:
            if item.info_type in stats:
                stats[item.info_type] += 1
        
        return stats
