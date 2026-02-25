"""
插件管理器 - 管理插件的安装、卸载、启用/禁用
"""
import os
import shutil
import zipfile
import requests
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class PluginManagerDialog(QDialog):
    """插件管理器对话框"""
    
    def __init__(self, parent=None, plugin_system=None):
        super().__init__(parent)
        self.plugin_system = plugin_system
        self.setWindowTitle("插件管理器")
        self.setModal(True)
        self.resize(900, 600)
        self.init_ui()
        self.load_plugins()
        self.connect_signals()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("🔌 插件管理器")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # 选项卡：已安装/插件市场
        self.tab_widget = QTabWidget()
        
        # === 已安装插件选项卡 ===
        self.installed_tab = QWidget()
        installed_layout = QVBoxLayout(self.installed_tab)
        
        # 工具栏
        toolbar = QHBoxLayout()
        
        self.install_btn = QPushButton("📦 安装插件")
        self.install_btn.clicked.connect(self.install_plugin)
        toolbar.addWidget(self.install_btn)
        
        toolbar.addStretch()
        
        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.clicked.connect(self.load_plugins)
        toolbar.addWidget(self.refresh_btn)
        
        installed_layout.addLayout(toolbar)
        
        # 插件列表
        self.plugin_list = QListWidget()
        self.plugin_list.setIconSize(QSize(32, 32))
        self.plugin_list.itemClicked.connect(self.on_plugin_selected)
        installed_layout.addWidget(self.plugin_list)
        
        # 插件详情
        self.detail_group = QGroupBox("插件详情")
        detail_layout = QVBoxLayout()
        
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setMaximumHeight(150)
        detail_layout.addWidget(self.detail_text)
        
        # 插件操作按钮
        btn_layout = QHBoxLayout()
        
        self.enable_btn = QPushButton("启用")
        self.enable_btn.clicked.connect(self.enable_plugin)
        btn_layout.addWidget(self.enable_btn)
        
        self.disable_btn = QPushButton("禁用")
        self.disable_btn.clicked.connect(self.disable_plugin)
        btn_layout.addWidget(self.disable_btn)
        
        self.uninstall_btn = QPushButton("卸载")
        self.uninstall_btn.clicked.connect(self.uninstall_plugin)
        self.uninstall_btn.setStyleSheet("color: red;")
        btn_layout.addWidget(self.uninstall_btn)
        
        self.settings_btn = QPushButton("设置")
        self.settings_btn.clicked.connect(self.plugin_settings)
        btn_layout.addWidget(self.settings_btn)
        
        btn_layout.addStretch()
        detail_layout.addLayout(btn_layout)
        
        self.detail_group.setLayout(detail_layout)
        installed_layout.addWidget(self.detail_group)
        
        self.tab_widget.addTab(self.installed_tab, "已安装插件")
        
        # === 插件市场选项卡 ===
        self.market_tab = QWidget()
        market_layout = QVBoxLayout(self.market_tab)
        
        # 搜索栏
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("搜索："))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入插件名称或关键词...")
        search_layout.addWidget(self.search_edit)
        
        self.search_btn = QPushButton("搜索")
        self.search_btn.clicked.connect(self.search_plugins)
        search_layout.addWidget(self.search_btn)
        
        market_layout.addLayout(search_layout)
        
        # 插件市场列表
        self.market_list = QListWidget()
        self.market_list.setIconSize(QSize(48, 48))
        self.market_list.setViewMode(QListWidget.IconMode)
        self.market_list.setResizeMode(QListWidget.Adjust)
        market_layout.addWidget(self.market_list)
        
        self.tab_widget.addTab(self.market_tab, "插件市场")
        
        layout.addWidget(self.tab_widget)
        
        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def connect_signals(self):
        """连接信号"""
        if self.plugin_system:
            self.plugin_system.plugin_loaded.connect(self.on_plugin_loaded)
            self.plugin_system.plugin_unloaded.connect(self.on_plugin_unloaded)
            self.plugin_system.plugin_enabled.connect(self.on_plugin_enabled)
            self.plugin_system.plugin_disabled.connect(self.on_plugin_disabled)
            self.plugin_system.plugin_error.connect(self.on_plugin_error)
    
    def load_plugins(self):
        """加载插件列表"""
        self.plugin_list.clear()
        
        if not self.plugin_system:
            return
        
        # 扫描所有插件
        plugins = self.plugin_system.scan_plugins()
        
        for plugin in plugins:
            item = QListWidgetItem()
            
            # 设置图标
            if plugin.get('icon') and os.path.exists(plugin['icon']):
                item.setIcon(QIcon(plugin['icon']))
            else:
                item.setIcon(self.style().standardIcon(QStyle.SP_ComputerIcon))
            
            # 设置文本
            status = "✅" if plugin['enabled'] else "⭕"
            item.setText(f"{status} {plugin['name']}  v{plugin['version']}")
            
            # 存储插件数据
            item.setData(Qt.UserRole, plugin)
            
            # 设置颜色
            if plugin['loaded']:
                if plugin['enabled']:
                    item.setForeground(QBrush(QColor("#4CAF50")))
                else:
                    item.setForeground(QBrush(QColor("#FF9800")))
            else:
                item.setForeground(QBrush(QColor("#999999")))
            
            self.plugin_list.addItem(item)
    
    def on_plugin_selected(self, item):
        """选择插件"""
        plugin = item.data(Qt.UserRole)
        
        # 显示详情
        detail = f"【{plugin['name']}】\n\n"
        detail += f"ID: {plugin['id']}\n"
        detail += f"版本: {plugin['version']}\n"
        detail += f"作者: {plugin['author']}\n"
        detail += f"路径: {plugin['path']}\n\n"
        detail += f"描述: {plugin['description']}\n\n"
        
        if plugin['loaded']:
            detail += "状态: " + ("✅ 已启用" if plugin['enabled'] else "⭕ 已禁用")
        else:
            detail += "状态: ❌ 未加载"
        
        self.detail_text.setText(detail)
        
        # 更新按钮状态
        self.enable_btn.setEnabled(plugin['loaded'] and not plugin['enabled'])
        self.disable_btn.setEnabled(plugin['loaded'] and plugin['enabled'])
        self.uninstall_btn.setEnabled(plugin['loaded'])
        self.settings_btn.setEnabled(plugin['loaded'] and plugin['enabled'])
    
    def install_plugin(self):
        """安装插件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择插件包", "", "插件包 (*.zip);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            # 解压到插件目录
            plugin_dir = os.path.join('plugins', 'installed')
            os.makedirs(plugin_dir, exist_ok=True)
            
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                # 检查插件结构
                file_list = zip_ref.namelist()
                if 'plugin.py' not in file_list and not any(f.endswith('/plugin.py') for f in file_list):
                    raise Exception("无效的插件包：缺少 plugin.py")
                
                # 解压
                zip_ref.extractall(plugin_dir)
            
            # 获取插件ID
            extracted_items = os.listdir(plugin_dir)
            plugin_id = None
            for item in extracted_items:
                if os.path.isdir(os.path.join(plugin_dir, item)):
                    plugin_id = item
                    break
            
            if not plugin_id:
                raise Exception("无法识别插件ID")
            
            # 加载插件
            plugin_path = os.path.join(plugin_dir, plugin_id)
            if self.plugin_system:
                self.plugin_system.load_plugin(plugin_id, plugin_path)
            
            QMessageBox.information(self, "成功", f"插件安装成功：{plugin_id}")
            self.load_plugins()
            
        except Exception as e:
            QMessageBox.critical(self, "安装失败", f"安装插件失败：{str(e)}")
    
    def uninstall_plugin(self):
        """卸载插件"""
        current = self.plugin_list.currentItem()
        if not current:
            return
        
        plugin = current.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self, "确认卸载",
            f"确定要卸载插件「{plugin['name']}」吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # 卸载插件
                if self.plugin_system:
                    self.plugin_system.unload_plugin(plugin['id'])
                
                # 删除插件文件夹
                if os.path.exists(plugin['path']):
                    shutil.rmtree(plugin['path'])
                
                QMessageBox.information(self, "成功", f"插件已卸载：{plugin['name']}")
                self.load_plugins()
                self.detail_text.clear()
                
            except Exception as e:
                QMessageBox.critical(self, "卸载失败", f"卸载插件失败：{str(e)}")
    
    def enable_plugin(self):
        """启用插件"""
        current = self.plugin_list.currentItem()
        if not current:
            return
        
        plugin = current.data(Qt.UserRole)
        if self.plugin_system:
            self.plugin_system.enable_plugin(plugin['id'])
    
    def disable_plugin(self):
        """禁用插件"""
        current = self.plugin_list.currentItem()
        if not current:
            return
        
        plugin = current.data(Qt.UserRole)
        if self.plugin_system:
            self.plugin_system.disable_plugin(plugin['id'])
    
    def plugin_settings(self):
        """插件设置"""
        current = self.plugin_list.currentItem()
        if not current:
            return
        
        plugin = current.data(Qt.UserRole)
        plugin_instance = self.plugin_system.get_plugin(plugin['id'])
        
        if plugin_instance and hasattr(plugin_instance, 'show_settings'):
            plugin_instance.show_settings()
    
    def search_plugins(self):
        """搜索插件市场"""
        keyword = self.search_edit.text().strip()
        
        # TODO: 从在线仓库获取插件列表
        # 这里先显示示例数据
        self.market_list.clear()
        
        # 示例插件
        sample_plugins = [
            {
                'name': 'Markdown导出',
                'version': '1.0.0',
                'author': '官方',
                'description': '将作品导出为Markdown格式',
                'downloads': 1234,
                'rating': 4.5
            },
            {
                'name': '写作目标',
                'version': '1.2.0',
                'author': '社区',
                'description': '设置每日写作目标，追踪进度',
                'downloads': 567,
                'rating': 4.8
            },
            {
                'name': '语音输入',
                'version': '0.9.0',
                'author': '第三方',
                'description': '支持语音转文字输入',
                'downloads': 89,
                'rating': 4.2
            }
        ]
        
        for plugin in sample_plugins:
            if keyword.lower() in plugin['name'].lower() or not keyword:
                item = QListWidgetItem()
                item.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
                item.setText(f"{plugin['name']}\nv{plugin['version']}  ⭐{plugin['rating']}")
                item.setData(Qt.UserRole, plugin)
                self.market_list.addItem(item)
    
    def on_plugin_loaded(self, plugin_id, plugin_name):
        """插件加载回调"""
        self.load_plugins()
        self.show_status_message(f"插件已加载：{plugin_name}")
    
    def on_plugin_unloaded(self, plugin_id):
        """插件卸载回调"""
        self.load_plugins()
        self.show_status_message(f"插件已卸载")
    
    def on_plugin_enabled(self, plugin_id):
        """插件启用回调"""
        self.load_plugins()
        self.show_status_message(f"插件已启用")
    
    def on_plugin_disabled(self, plugin_id):
        """插件禁用回调"""
        self.load_plugins()
        self.show_status_message(f"插件已禁用")
    
    def on_plugin_error(self, plugin_id, error):
        """插件错误回调"""
        QMessageBox.warning(self, "插件错误", f"插件 {plugin_id} 错误：{error}")
    
    def show_status_message(self, message):
        """显示状态消息"""
        if self.parent() and hasattr(self.parent(), 'status_bar'):
            self.parent().status_bar.showMessage(message, 3000)