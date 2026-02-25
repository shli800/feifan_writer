"""
界面样式表 - 定义白天/黑夜模式的颜色方案
"""

class Styles:
    # ========== 白天模式 ==========
    LIGHT = {
        "main_bg": "#f5f5f5",
        "sidebar_bg": "#ffffff",
        "editor_bg": "#ffffff",
        "text_color": "#333333",
        "selected_bg": "#e3f2fd",
        "selected_fg": "#1976d2",
        "border_color": "#e0e0e0",
        "button_bg": "#f0f0f0",
        "button_hover": "#e0e0e0",
        "header_bg": "#fafafa",
        "status_bg": "#f0f0f0",
        "scrollbar": "#c1c1c1",
    }
    
    # ========== 黑夜模式 ==========
    DARK = {
        "main_bg": "#1e1e1e",
        "sidebar_bg": "#252526",
        "editor_bg": "#1e1e1e",
        "text_color": "#d4d4d4",
        "selected_bg": "#094771",
        "selected_fg": "#ffffff",
        "border_color": "#3e3e42",
        "button_bg": "#2d2d30",
        "button_hover": "#3e3e42",
        "header_bg": "#252526",
        "status_bg": "#007acc",
        "scrollbar": "#3e3e42",
    }
    
    @staticmethod
    def get_style(mode="light"):
        """获取指定模式的样式表"""
        colors = Styles.LIGHT if mode == "light" else Styles.DARK
        
        return f"""
        /* 主窗口 */
        QMainWindow, QDialog {{
            background-color: {colors['main_bg']};
        }}
        
        /* 侧边栏 */
        QWidget#sidebar {{
            background-color: {colors['sidebar_bg']};
            border-right: 1px solid {colors['border_color']};
        }}
        
        /* 编辑器区域 */
        QTextEdit, QPlainTextEdit {{
            background-color: {colors['editor_bg']};
            color: {colors['text_color']};
            border: 1px solid {colors['border_color']};
            font-family: '微软雅黑';
            font-size: 14px;
        }}
        
        /* 列表控件 */
        QListWidget, QTreeWidget {{
            background-color: {colors['sidebar_bg']};
            color: {colors['text_color']};
            border: none;
            outline: none;
        }}
        
        QListWidget::item:selected, QTreeWidget::item:selected {{
            background-color: {colors['selected_bg']};
            color: {colors['selected_fg']};
        }}
        
        QListWidget::item:hover, QTreeWidget::item:hover {{
            background-color: {colors['selected_bg']};
        }}
        
        /* 按钮 */
        QPushButton {{
            background-color: {colors['button_bg']};
            color: {colors['text_color']};
            border: 1px solid {colors['border_color']};
            padding: 5px 10px;
            border-radius: 3px;
        }}
        
        QPushButton:hover {{
            background-color: {colors['button_hover']};
        }}
        
        QPushButton:pressed {{
            background-color: {colors['selected_bg']};
        }}
        
        /* 标签 */
        QLabel {{
            color: {colors['text_color']};
        }}
        
        /* 输入框 */
        QLineEdit {{
            background-color: {colors['editor_bg']};
            color: {colors['text_color']};
            border: 1px solid {colors['border_color']};
            padding: 3px;
            border-radius: 2px;
        }}
        
        QLineEdit:focus {{
            border: 1px solid {colors['selected_fg']};
        }}
        
        /* 菜单栏 */
        QMenuBar {{
            background-color: {colors['header_bg']};
            color: {colors['text_color']};
            border-bottom: 1px solid {colors['border_color']};
        }}
        
        QMenuBar::item:selected {{
            background-color: {colors['selected_bg']};
        }}
        
        QMenu {{
            background-color: {colors['sidebar_bg']};
            color: {colors['text_color']};
            border: 1px solid {colors['border_color']};
        }}
        
        QMenu::item:selected {{
            background-color: {colors['selected_bg']};
        }}
        
        /* 状态栏 */
        QStatusBar {{
            background-color: {colors['status_bg']};
            color: {colors['text_color']};
            border-top: 1px solid {colors['border_color']};
        }}
        
        /* 滚动条 */
        QScrollBar:vertical {{
            background-color: {colors['sidebar_bg']};
            width: 12px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {colors['scrollbar']};
            border-radius: 6px;
            min-height: 20px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {colors['selected_fg']};
        }}
        
        /* 选项卡 */
        QTabWidget::pane {{
            border: 1px solid {colors['border_color']};
            background-color: {colors['editor_bg']};
        }}
        
        QTabBar::tab {{
            background-color: {colors['button_bg']};
            color: {colors['text_color']};
            padding: 5px 10px;
            border: 1px solid {colors['border_color']};
            border-bottom: none;
        }}
        
        QTabBar::tab:selected {{
            background-color: {colors['editor_bg']};
            border-bottom: 2px solid {colors['selected_fg']};
        }}
        
        QTabBar::tab:hover {{
            background-color: {colors['button_hover']};
        }}
        """