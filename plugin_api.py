"""
插件API定义 - 提供插件可以使用的接口
"""
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QMenu, QToolBar, QDockWidget
import json
import os

class PluginAPI(QObject):
    """插件API主类 - 提供给插件的接口"""
    
    def __init__(self, main_window, plugin_id):
        super().__init__()
        self.main_window = main_window
        self.plugin_id = plugin_id
        self.menu_actions = []
        self.toolbar_actions = []
        self.dock_widgets = []
    
    # ========== 编辑器操作 ==========
    
    def get_editor_text(self):
        """获取编辑器当前文本"""
        return self.main_window.editor.toPlainText()
    
    def set_editor_text(self, text):
        """设置编辑器文本"""
        self.main_window.editor.setText(text)
    
    def insert_text(self, text):
        """在光标位置插入文本"""
        self.main_window.editor.insertPlainText(text)
    
    def get_selected_text(self):
        """获取选中的文本"""
        cursor = self.main_window.editor.textCursor()
        return cursor.selectedText()
    
    def replace_selected_text(self, text):
        """替换选中的文本"""
        cursor = self.main_window.editor.textCursor()
        cursor.insertText(text)
    
    def get_cursor_position(self):
        """获取光标位置"""
        cursor = self.main_window.editor.textCursor()
        return cursor.position()
    
    def set_cursor_position(self, position):
        """设置光标位置"""
        cursor = self.main_window.editor.textCursor()
        cursor.setPosition(position)
        self.main_window.editor.setTextCursor(cursor)
    
    # ========== 文档操作 ==========
    
    def get_current_book_id(self):
        """获取当前作品ID"""
        return self.main_window.current_book_id
    
    def get_current_chapter_id(self):
        """获取当前章节ID"""
        return self.main_window.current_chapter_id
    
    def get_book_info(self, book_id=None):
        """获取作品信息"""
        if book_id is None:
            book_id = self.get_current_book_id()
        if book_id:
            return self.main_window.db.get_book(book_id)
        return None
    
    def get_chapter_info(self, chapter_id=None):
        """获取章节信息"""
        if chapter_id is None:
            chapter_id = self.get_current_chapter_id()
        if chapter_id:
            return self.main_window.db.get_chapter(chapter_id)
        return None
    
    def get_all_chapters(self, book_id=None):
        """获取所有章节"""
        if book_id is None:
            book_id = self.get_current_book_id()
        if book_id:
            return self.main_window.db.get_chapters(book_id)
        return []
    
    def save_chapter(self):
        """保存当前章节"""
        self.main_window.save_chapter()
    
    # ========== 数据库操作 ==========
    
    def execute_query(self, query, params=None):
        """执行自定义SQL查询"""
        if params is None:
            params = []
        try:
            self.main_window.db.cursor.execute(query, params)
            self.main_window.db.commit()
            return self.main_window.db.cursor.fetchall()
        except Exception as e:
            print(f"插件数据库查询错误：{e}")
            return None
    
    # ========== UI操作 ==========
    
    def add_menu(self, menu_path, menu_title):
        """
        添加菜单
        :param menu_path: 菜单路径，如 "工具/我的插件"
        :param menu_title: 菜单标题
        """
        menu = self._get_or_create_menu(menu_path)
        return menu
    
    def add_menu_action(self, menu_path, action_title, callback, icon=None, shortcut=None):
        """
        添加菜单动作
        :param menu_path: 菜单路径
        :param action_title: 动作标题
        :param callback: 回调函数
        :param icon: 图标路径
        :param shortcut: 快捷键
        """
        menu = self._get_or_create_menu(menu_path)
        
        action = None
        if icon:
            action = menu.addAction(QIcon(icon), action_title, callback)
        else:
            action = menu.addAction(action_title, callback)
        
        if shortcut:
            action.setShortcut(shortcut)
        
        self.menu_actions.append(action)
        return action
    
    def add_toolbar_button(self, toolbar_name, button_title, callback, icon=None, tooltip=None):
        """
        添加工具栏按钮
        :param toolbar_name: 工具栏名称
        :param button_title: 按钮标题
        :param callback: 回调函数
        :param icon: 图标路径
        :param tooltip: 提示文本
        """
        # 查找或创建工具栏
        toolbar = None
        for tb in self.main_window.findChildren(QToolBar):
            if tb.windowTitle() == toolbar_name:
                toolbar = tb
                break
        
        if not toolbar:
            toolbar = QToolBar(toolbar_name)
            self.main_window.addToolBar(toolbar)
        
        if icon:
            action = toolbar.addAction(QIcon(icon), button_title, callback)
        else:
            action = toolbar.addAction(button_title, callback)
        
        if tooltip:
            action.setToolTip(tooltip)
        
        self.toolbar_actions.append(action)
        return action
    
    def add_dock_widget(self, title, widget, area='right'):
        """
        添加停靠窗口
        :param title: 窗口标题
        :param widget: QWidget实例
        :param area: 停靠区域 ('left', 'right', 'top', 'bottom')
        """
        dock = QDockWidget(title, self.main_window)
        dock.setWidget(widget)
        dock.setAllowedAreas(
            Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea |
            Qt.TopDockWidgetArea | Qt.BottomDockWidgetArea
        )
        
        area_map = {
            'left': Qt.LeftDockWidgetArea,
            'right': Qt.RightDockWidgetArea,
            'top': Qt.TopDockWidgetArea,
            'bottom': Qt.BottomDockWidgetArea
        }
        
        self.main_window.addDockWidget(area_map.get(area, Qt.RightDockWidgetArea), dock)
        self.dock_widgets.append(dock)
        return dock
    
    def show_status_message(self, message, timeout=3000):
        """显示状态栏消息"""
        self.main_window.status_bar.showMessage(message, timeout)
    
    def show_message_box(self, title, message, icon='info'):
        """显示消息框"""
        icon_map = {
            'info': QMessageBox.Information,
            'warning': QMessageBox.Warning,
            'error': QMessageBox.Critical,
            'question': QMessageBox.Question
        }
        
        msg_box = QMessageBox(self.main_window)
        msg_box.setIcon(icon_map.get(icon, QMessageBox.Information))
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.exec_()
    
    def show_input_dialog(self, title, label, default_text=''):
        """显示输入对话框"""
        text, ok = QInputDialog.getText(self.main_window, title, label, text=default_text)
        if ok:
            return text
        return None
    
    # ========== 辅助方法 ==========
    
    def _get_or_create_menu(self, menu_path):
        """获取或创建菜单"""
        parts = menu_path.split('/')
        current_menu = self.main_window.menuBar()
        
        for part in parts:
            # 查找子菜单
            found = False
            for action in current_menu.actions():
                if action.menu() and action.text() == part:
                    current_menu = action.menu()
                    found = True
                    break
            
            # 没找到则创建
            if not found:
                new_menu = current_menu.addMenu(part)
                current_menu = new_menu
        
        return current_menu
    
    # ========== 清理方法 ==========
    
    def cleanup(self):
        """清理插件添加的UI元素"""
        # 移除菜单动作
        for action in self.menu_actions:
            action.deleteLater()
        
        # 移除工具栏动作
        for action in self.toolbar_actions:
            action.deleteLater()
        
        # 移除停靠窗口
        for dock in self.dock_widgets:
            dock.deleteLater()
        
        self.menu_actions.clear()
        self.toolbar_actions.clear()
        self.dock_widgets.clear()