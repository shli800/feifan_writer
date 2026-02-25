"""
插件基类 - 所有插件必须继承这个类
"""
from PyQt5.QtCore import QObject

class PluginBase(QObject):
    """插件基类"""
    
    def __init__(self, api):
        super().__init__()
        self.api = api  # PluginAPI实例
        self.name = "未命名插件"
        self.version = "1.0.0"
        self.author = "未知作者"
        self.description = ""
        self.icon = None
        self.enabled = True
    
    def initialize(self):
        """
        插件初始化方法
        在这里添加菜单、工具栏等
        """
        pass
    
    def on_enable(self):
        """插件启用时调用"""
        pass
    
    def on_disable(self):
        """插件禁用时调用"""
        pass
    
    def on_uninstall(self):
        """插件卸载时调用"""
        pass
    
    def on_app_start(self):
        """应用启动时调用"""
        pass
    
    def on_app_close(self):
        """应用关闭时调用"""
        pass
    
    def on_book_open(self, book_id):
        """打开作品时调用"""
        pass
    
    def on_book_close(self, book_id):
        """关闭作品时调用"""
        pass
    
    def on_chapter_open(self, chapter_id):
        """打开章节时调用"""
        pass
    
    def on_chapter_save(self, chapter_id):
        """保存章节时调用"""
        pass
    
    def on_text_changed(self):
        """文本变化时调用"""
        pass
    
    def get_metadata(self):
        """获取插件元数据"""
        return {
            'name': self.name,
            'version': self.version,
            'author': self.author,
            'description': self.description,
            'icon': self.icon
        }