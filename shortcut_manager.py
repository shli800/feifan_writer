"""
快捷键管理模块 - 自定义快捷键
"""
import json
import os
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QKeySequence

class ShortcutManager(QObject):
    """快捷键管理器"""
    
    shortcuts_changed = pyqtSignal(dict)
    
    def __init__(self, config_file="data/shortcuts.json"):
        super().__init__()
        self.config_file = config_file
        self.shortcuts = self.get_default_shortcuts()
        self.load_shortcuts()
    
    def get_default_shortcuts(self):
        """获取默认快捷键"""
        return {
            # 文件操作
            "new_book": "Ctrl+Shift+N",
            "open_book": "Ctrl+Shift+O",
            "save": "Ctrl+S",
            "save_all": "Ctrl+Shift+S",
            "export": "Ctrl+E",
            
            # 编辑操作
            "new_chapter": "Ctrl+N",
            "delete_chapter": "Ctrl+D",
            "find": "Ctrl+F",
            "replace": "Ctrl+H",
            "undo": "Ctrl+Z",
            "redo": "Ctrl+Y",
            "copy": "Ctrl+C",
            "cut": "Ctrl+X",
            "paste": "Ctrl+V",
            "select_all": "Ctrl+A",
            
            # 导航
            "next_chapter": "Ctrl+PageDown",
            "prev_chapter": "Ctrl+PageUp",
            "goto_chapter": "Ctrl+G",
            
            # 视图
            "toggle_theme": "Ctrl+T",
            "toggle_sidebar": "Ctrl+B",
            "fullscreen": "F11",
            
            # 工具
            "ai_assistant": "Ctrl+Shift+A",
            "statistics": "Ctrl+Shift+S",
            "version_history": "Ctrl+Shift+H",
            "cloud_sync": "Ctrl+Shift+C",
            
            # 写作辅助
            "word_count": "Ctrl+Shift+W",
            "auto_save": "Ctrl+Shift+Alt+S",
            "focus_mode": "F8"
        }
    
    def load_shortcuts(self):
        """加载快捷键配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.shortcuts.update(loaded)
        except Exception as e:
            print(f"加载快捷键失败：{e}")
    
    def save_shortcuts(self):
        """保存快捷键配置"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.shortcuts, f, ensure_ascii=False, indent=2)
            self.shortcuts_changed.emit(self.shortcuts)
            return True
        except Exception as e:
            print(f"保存快捷键失败：{e}")
            return False
    
    def get_shortcut(self, action):
        """获取快捷键"""
        return self.shortcuts.get(action, "")
    
    def set_shortcut(self, action, shortcut):
        """设置快捷键"""
        self.shortcuts[action] = shortcut
        self.save_shortcuts()
    
    def reset_to_defaults(self):
        """重置为默认值"""
        self.shortcuts = self.get_default_shortcuts()
        self.save_shortcuts()

class ShortcutSettingsDialog(QDialog):
    """快捷键设置对话框"""
    
    def __init__(self, parent=None, manager=None):
        super().__init__(parent)
        self.manager = manager or ShortcutManager()
        self.setWindowTitle("快捷键设置")
        self.setModal(True)
        self.resize(600, 500)
        self.init_ui()
        self.load_shortcuts()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 说明
        info = QLabel("点击快捷键进行修改，直接按下新的组合键即可")
        info.setStyleSheet("color: #666; padding: 5px; background-color: #f5f5f5;")
        layout.addWidget(info)
        
        # 快捷键列表
        self.shortcut_table = QTableWidget()
        self.shortcut_table.setColumnCount(3)
        self.shortcut_table.setHorizontalHeaderLabels(["功能", "快捷键", "操作"])
        self.shortcut_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.shortcut_table)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        self.reset_btn = QPushButton("重置为默认")
        self.reset_btn.clicked.connect(self.reset_defaults)
        btn_layout.addWidget(self.reset_btn)
        
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_shortcuts(self):
        """加载快捷键列表"""
        actions = [
            ("新建作品", "new_book"),
            ("打开作品", "open_book"),
            ("保存", "save"),
            ("保存全部", "save_all"),
            ("导出", "export"),
            ("新建章节", "new_chapter"),
            ("删除章节", "delete_chapter"),
            ("查找", "find"),
            ("替换", "replace"),
            ("撤销", "undo"),
            ("重做", "redo"),
            ("下一章", "next_chapter"),
            ("上一章", "prev_chapter"),
            ("跳转章节", "goto_chapter"),
            ("切换主题", "toggle_theme"),
            ("切换侧边栏", "toggle_sidebar"),
            ("全屏", "fullscreen"),
            ("AI助手", "ai_assistant"),
            ("统计分析", "statistics"),
            ("版本历史", "version_history"),
            ("云同步", "cloud_sync"),
            ("字数统计", "word_count"),
            ("专注模式", "focus_mode")
        ]
        
        self.shortcut_table.setRowCount(len(actions))
        
        for i, (display_name, action_key) in enumerate(actions):
            # 功能名称
            self.shortcut_table.setItem(i, 0, QTableWidgetItem(display_name))
            self.shortcut_table.item(i, 0).setFlags(Qt.ItemIsEnabled)
            
            # 快捷键显示/编辑
            shortcut_item = QTableWidgetItem(self.manager.get_shortcut(action_key))
            shortcut_item.setData(Qt.UserRole, action_key)
            shortcut_item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            self.shortcut_table.setItem(i, 1, shortcut_item)
            
            # 修改按钮
            edit_btn = QPushButton("修改")
            edit_btn.clicked.connect(lambda checked, row=i: self.edit_shortcut(row))
            self.shortcut_table.setCellWidget(i, 2, edit_btn)
        
        self.shortcut_table.resizeColumnsToContents()
    
    def edit_shortcut(self, row):
        """编辑快捷键"""
        item = self.shortcut_table.item(row, 1)
        action_key = item.data(Qt.UserRole)
        
        dialog = KeyGrabDialog(self, action_key, item.text())
        if dialog.exec_() == QDialog.Accepted:
            new_shortcut = dialog.get_shortcut()
            item.setText(new_shortcut)
    
    def reset_defaults(self):
        """重置为默认值"""
        reply = QMessageBox.question(
            self, "确认重置",
            "确定要恢复所有快捷键为默认值吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.manager.reset_to_defaults()
            self.load_shortcuts()
    
    def save_settings(self):
        """保存设置"""
        # 收集所有修改
        for row in range(self.shortcut_table.rowCount()):
            item = self.shortcut_table.item(row, 1)
            action_key = item.data(Qt.UserRole)
            shortcut = item.text()
            self.manager.set_shortcut(action_key, shortcut)
        
        QMessageBox.information(self, "成功", "快捷键已保存")
        self.accept()

class KeyGrabDialog(QDialog):
    """快捷键捕获对话框"""
    
    def __init__(self, parent=None, action_name="", current_shortcut=""):
        super().__init__(parent)
        self.setWindowTitle("设置快捷键")
        self.setModal(True)
        self.resize(300, 150)
        
        self.key_sequence = QKeySequence(current_shortcut)
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel(f"为「{action_name}」设置快捷键"))
        layout.addWidget(QLabel("请按下新的快捷键组合..."))
        
        self.key_display = QLineEdit()
        self.key_display.setReadOnly(True)
        self.key_display.setPlaceholderText("在此按下快捷键")
        self.key_display.setAlignment(Qt.AlignCenter)
        self.key_display.setStyleSheet("font-size: 16px; padding: 10px;")
        layout.addWidget(self.key_display)
        
        btn_layout = QHBoxLayout()
        
        self.clear_btn = QPushButton("清除")
        self.clear_btn.clicked.connect(self.clear_shortcut)
        btn_layout.addWidget(self.clear_btn)
        
        btn_layout.addStretch()
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.ok_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
        # 设置焦点，捕获按键
        self.key_display.setFocus()
    
    def keyPressEvent(self, event):
        """捕获按键事件"""
        key = event.key()
        modifiers = event.modifiers()
        
        # 忽略单独的修饰键
        if key in (Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_Meta):
            return
        
        # 构建快捷键字符串
        keys = []
        if modifiers & Qt.ControlModifier:
            keys.append("Ctrl")
        if modifiers & Qt.ShiftModifier:
            keys.append("Shift")
        if modifiers & Qt.AltModifier:
            keys.append("Alt")
        if modifiers & Qt.MetaModifier:
            keys.append("Meta")
        
        # 添加主键
        key_text = QKeySequence(key).toString()
        if key_text:
            keys.append(key_text)
        
        if keys:
            self.key_sequence = QKeySequence("+".join(keys))
            self.key_display.setText(self.key_sequence.toString())
    
    def clear_shortcut(self):
        """清除快捷键"""
        self.key_sequence = QKeySequence()
        self.key_display.clear()
    
    def get_shortcut(self):
        """获取设置的快捷键"""
        return self.key_sequence.toString()