"""
多窗口管理模块 - 支持同时打开多个作品/章节
"""
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import *
# from ui_main import MainWindow

class WindowManager(QObject):
    """窗口管理器"""
    
    window_opened = pyqtSignal(object)
    window_closed = pyqtSignal(object)
    
    def __init__(self):
        super().__init__()
        self.windows = []  # 所有打开的窗口
        self.active_window = None
    
    def new_window(self, book_id=None):
        from ui_main import MainWindow 
        """打开新窗口"""
        window = MainWindow()
        
        # 如果是独立窗口
        window.setAttribute(Qt.WA_DeleteOnClose)
        window.destroyed.connect(lambda: self.on_window_closed(window))
        
        if book_id:
            # 打开指定作品
            index = window.book_combo.findData(book_id)
            if index >= 0:
                window.book_combo.setCurrentIndex(index)
        
        window.show()
        
        self.windows.append(window)
        self.active_window = window
        self.window_opened.emit(window)
        
        return window
    
    def on_window_closed(self, window):
        """窗口关闭回调"""
        if window in self.windows:
            self.windows.remove(window)
            self.window_closed.emit(window)
        
        if window == self.active_window:
            self.active_window = self.windows[0] if self.windows else None
    
    def get_all_windows(self):
        """获取所有窗口"""
        return self.windows
    
    def close_all(self):
        """关闭所有窗口"""
        for window in self.windows[:]:  # 复制列表避免修改问题
            window.close()
    
    def tile_windows(self):
        """平铺所有窗口"""
        if not self.windows:
            return
        
        screen = QApplication.primaryScreen().geometry()
        count = len(self.windows)
        
        if count == 1:
            self.windows[0].setGeometry(screen)
        elif count == 2:
            # 左右分屏
            w = screen.width() // 2
            self.windows[0].setGeometry(screen.x(), screen.y(), w, screen.height())
            self.windows[1].setGeometry(screen.x() + w, screen.y(), w, screen.height())
        elif count == 3:
            # 左一右二
            w1 = screen.width() // 2
            w2 = screen.width() - w1
            h2 = screen.height() // 2
            
            self.windows[0].setGeometry(screen.x(), screen.y(), w1, screen.height())
            self.windows[1].setGeometry(screen.x() + w1, screen.y(), w2, h2)
            self.windows[2].setGeometry(screen.x() + w1, screen.y() + h2, w2, h2)
        elif count == 4:
            # 四宫格
            w = screen.width() // 2
            h = screen.height() // 2
            
            self.windows[0].setGeometry(screen.x(), screen.y(), w, h)
            self.windows[1].setGeometry(screen.x() + w, screen.y(), w, h)
            self.windows[2].setGeometry(screen.x(), screen.y() + h, w, h)
            self.windows[3].setGeometry(screen.x() + w, screen.y() + h, w, h)
    
    def cascade_windows(self):
        """层叠窗口"""
        offset = 30
        for i, window in enumerate(self.windows):
            window.move(i * offset, i * offset)

class WindowMenu(QMenu):
    """窗口菜单"""
    
    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.manager = None
        self.setup_menu()
    
    def setup_menu(self):
        """设置菜单项"""
        self.new_window_action = QAction("新建窗口", self)
        self.new_window_action.triggered.connect(self.new_window)
        self.addAction(self.new_window_action)
        
        self.addSeparator()
        
        self.tile_action = QAction("平铺窗口", self)
        self.tile_action.triggered.connect(self.tile_windows)
        self.addAction(self.tile_action)
        
        self.cascade_action = QAction("层叠窗口", self)
        self.cascade_action.triggered.connect(self.cascade_windows)
        self.addAction(self.cascade_action)
        
        self.addSeparator()
        
        self.close_all_action = QAction("关闭所有窗口", self)
        self.close_all_action.triggered.connect(self.close_all)
        self.addAction(self.close_all_action)
        
        self.addSeparator()
        
        # 窗口列表会动态添加
    
    def set_manager(self, manager):
        """设置窗口管理器"""
        self.manager = manager
        if manager:
            manager.window_opened.connect(self.update_window_list)
            manager.window_closed.connect(self.update_window_list)
    
    def new_window(self):
        """新建窗口"""
        if self.manager:
            self.manager.new_window()
    
    def tile_windows(self):
        """平铺窗口"""
        if self.manager:
            self.manager.tile_windows()
    
    def cascade_windows(self):
        """层叠窗口"""
        if self.manager:
            self.manager.cascade_windows()
    
    def close_all(self):
        """关闭所有窗口"""
        if self.manager:
            self.manager.close_all()
    
    def update_window_list(self):
        """更新窗口列表"""
        # 移除旧的窗口列表项
        for action in self.actions():
            if action.data() == "window":
                self.removeAction(action)
        
        if not self.manager or not self.manager.windows:
            return
        
        self.addSeparator()
        
        # 添加窗口列表
        for i, window in enumerate(self.manager.windows):
            title = window.windowTitle()
            action = QAction(f"{i+1}. {title}", self)
            action.setData("window")
            action.triggered.connect(lambda checked, w=window: self.activate_window(w))
            self.addAction(action)
    
    def activate_window(self, window):
        """激活窗口"""
        window.raise_()
        window.activateWindow()