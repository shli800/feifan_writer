"""
插件系统核心 - 管理插件的加载、卸载、事件分发
"""
import os
import sys
import importlib
import inspect
import json
import traceback
from PyQt5.QtCore import QObject, pyqtSignal
from plugin_base import PluginBase
from plugin_api import PluginAPI

class PluginSystem(QObject):
    """插件系统核心类"""
    
    # 信号
    plugin_loaded = pyqtSignal(str, str)  # 插件ID, 插件名
    plugin_unloaded = pyqtSignal(str)
    plugin_enabled = pyqtSignal(str)
    plugin_disabled = pyqtSignal(str)
    plugin_error = pyqtSignal(str, str)  # 插件ID, 错误信息
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.plugins = {}  # plugin_id: plugin_instance
        self.plugin_apis = {}  # plugin_id: api_instance
        self.plugin_folders = [
            os.path.join(os.path.dirname(__file__), 'plugins', 'builtin'),  # 内置插件
            os.path.join(os.path.dirname(__file__), 'plugins', 'installed')  # 用户安装
        ]
        self.config_file = os.path.join('data', 'plugins_config.json')
        self.load_config()
        
        # 确保插件文件夹存在
        for folder in self.plugin_folders:
            os.makedirs(folder, exist_ok=True)
    
    def load_config(self):
        """加载插件配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = {
                    'enabled_plugins': [],
                    'disabled_plugins': [],
                    'plugin_settings': {}
                }
        except Exception as e:
            print(f"加载插件配置失败：{e}")
            self.config = {
                'enabled_plugins': [],
                'disabled_plugins': [],
                'plugin_settings': {}
            }
    
    def save_config(self):
        """保存插件配置"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存插件配置失败：{e}")
    
    def scan_plugins(self):
        """扫描插件文件夹"""
        plugins_found = []
        
        for folder in self.plugin_folders:
            if not os.path.exists(folder):
                continue
            
            # 遍历文件夹
            for item in os.listdir(folder):
                plugin_dir = os.path.join(folder, item)
                
                # 检查是否是插件目录
                if os.path.isdir(plugin_dir):
                    plugin_info = self._check_plugin_directory(plugin_dir)
                    if plugin_info:
                        plugins_found.append(plugin_info)
        
        return plugins_found
    
    def _check_plugin_directory(self, plugin_dir):
        """检查目录是否为有效插件"""
        plugin_id = os.path.basename(plugin_dir)
        
        # 检查插件文件
        plugin_file = os.path.join(plugin_dir, 'plugin.py')
        if not os.path.exists(plugin_file):
            return None
        
        # 检查metadata.json
        metadata_file = os.path.join(plugin_dir, 'metadata.json')
        metadata = {
            'id': plugin_id,
            'name': plugin_id,
            'version': '1.0.0',
            'author': '未知',
            'description': '',
            'icon': None,
            'path': plugin_dir
        }
        
        if os.path.exists(metadata_file):
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    custom_metadata = json.load(f)
                    metadata.update(custom_metadata)
            except:
                pass
        
        # 检查是否已加载
        metadata['loaded'] = plugin_id in self.plugins
        
        # 检查启用状态
        metadata['enabled'] = plugin_id in self.config['enabled_plugins']
        
        return metadata
    
    def load_plugin(self, plugin_id, plugin_path):
        """
        加载插件
        :param plugin_id: 插件ID
        :param plugin_path: 插件路径
        :return: 是否成功
        """
        try:
            # 如果插件已加载，先卸载
            if plugin_id in self.plugins:
                self.unload_plugin(plugin_id)
            
            # 添加插件路径到系统路径
            if plugin_path not in sys.path:
                sys.path.insert(0, plugin_path)
            
            # 动态导入插件模块
            spec = importlib.util.spec_from_file_location(
                plugin_id, 
                os.path.join(plugin_path, 'plugin.py')
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # 查找插件类
            plugin_class = None
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, PluginBase) and 
                    obj != PluginBase):
                    plugin_class = obj
                    break
            
            if not plugin_class:
                raise Exception("未找到有效的插件类")
            
            # 创建插件API
            api = PluginAPI(self.main_window, plugin_id)
            
            # 创建插件实例
            plugin_instance = plugin_class(api)
            plugin_instance.plugin_id = plugin_id
            plugin_instance.plugin_path = plugin_path
            
            # 保存实例
            self.plugins[plugin_id] = plugin_instance
            self.plugin_apis[plugin_id] = api
            
            # 检查是否启用
            if plugin_id in self.config['enabled_plugins']:
                self.enable_plugin(plugin_id)
            
            self.plugin_loaded.emit(plugin_id, plugin_instance.name)
            return True
            
        except Exception as e:
            error_msg = f"加载插件 {plugin_id} 失败：{str(e)}\n{traceback.format_exc()}"
            self.plugin_error.emit(plugin_id, error_msg)
            print(error_msg)
            return False
    
    def unload_plugin(self, plugin_id):
        """卸载插件"""
        if plugin_id in self.plugins:
            try:
                # 先禁用
                if self.is_plugin_enabled(plugin_id):
                    self.disable_plugin(plugin_id)
                
                # 调用卸载方法
                plugin = self.plugins[plugin_id]
                plugin.on_uninstall()
                
                # 清理API
                if plugin_id in self.plugin_apis:
                    self.plugin_apis[plugin_id].cleanup()
                    del self.plugin_apis[plugin_id]
                
                # 删除插件实例
                del self.plugins[plugin_id]
                
                self.plugin_unloaded.emit(plugin_id)
                
            except Exception as e:
                self.plugin_error.emit(plugin_id, f"卸载插件失败：{e}")
    
    def enable_plugin(self, plugin_id):
        """启用插件"""
        if plugin_id in self.plugins:
            try:
                plugin = self.plugins[plugin_id]
                plugin.enabled = True
                plugin.initialize()
                plugin.on_enable()
                
                # 更新配置
                if plugin_id not in self.config['enabled_plugins']:
                    self.config['enabled_plugins'].append(plugin_id)
                if plugin_id in self.config['disabled_plugins']:
                    self.config['disabled_plugins'].remove(plugin_id)
                
                self.save_config()
                self.plugin_enabled.emit(plugin_id)
                
            except Exception as e:
                self.plugin_error.emit(plugin_id, f"启用插件失败：{e}")
    
    def disable_plugin(self, plugin_id):
        """禁用插件"""
        if plugin_id in self.plugins:
            try:
                plugin = self.plugins[plugin_id]
                plugin.enabled = False
                plugin.on_disable()
                
                # 清理UI元素
                if plugin_id in self.plugin_apis:
                    self.plugin_apis[plugin_id].cleanup()
                
                # 更新配置
                if plugin_id in self.config['enabled_plugins']:
                    self.config['enabled_plugins'].remove(plugin_id)
                if plugin_id not in self.config['disabled_plugins']:
                    self.config['disabled_plugins'].append(plugin_id)
                
                self.save_config()
                self.plugin_disabled.emit(plugin_id)
                
            except Exception as e:
                self.plugin_error.emit(plugin_id, f"禁用插件失败：{e}")
    
    def is_plugin_enabled(self, plugin_id):
        """检查插件是否启用"""
        return plugin_id in self.config['enabled_plugins']
    
    def get_plugin(self, plugin_id):
        """获取插件实例"""
        return self.plugins.get(plugin_id)
    
    def get_all_plugins(self):
        """获取所有已加载插件"""
        return self.plugins
    
    def get_plugin_settings(self, plugin_id, default=None):
        """获取插件设置"""
        return self.config['plugin_settings'].get(plugin_id, default or {})
    
    def save_plugin_settings(self, plugin_id, settings):
        """保存插件设置"""
        self.config['plugin_settings'][plugin_id] = settings
        self.save_config()
    
    # ========== 事件分发 ==========
    
    def on_app_start(self):
        """应用启动事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_app_start()
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_app_start错误：{e}")
    
    def on_app_close(self):
        """应用关闭事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_app_close()
                except Exception as e:
                    print(f"插件 {plugin.plugin_id} 关闭错误：{e}")
    
    def on_book_open(self, book_id):
        """打开作品事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_book_open(book_id)
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_book_open错误：{e}")
    
    def on_book_close(self, book_id):
        """关闭作品事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_book_close(book_id)
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_book_close错误：{e}")
    
    def on_chapter_open(self, chapter_id):
        """打开章节事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_chapter_open(chapter_id)
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_chapter_open错误：{e}")
    
    def on_chapter_save(self, chapter_id):
        """保存章节事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_chapter_save(chapter_id)
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_chapter_save错误：{e}")
    
    def on_text_changed(self):
        """文本变化事件"""
        for plugin in self.plugins.values():
            if plugin.enabled:
                try:
                    plugin.on_text_changed()
                except Exception as e:
                    self.plugin_error.emit(plugin.plugin_id, f"on_text_changed错误：{e}")