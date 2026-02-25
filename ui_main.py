"""
主界面 - PyQt5实现的现代化写作软件
"""
import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from database import Database
from export import ExportManager
from ui_styles import Styles
from ai_assistant import AIAssistant, AIDialog
from cloud_sync import CloudSync, CloudSyncDialog
from version_control import VersionControl, VersionHistoryDialog
from statistics import StatisticsWidget
from shortcut_manager import ShortcutManager, ShortcutSettingsDialog
from multi_window import WindowManager, WindowMenu

class BookDialog(QDialog):
    """新建/编辑作品对话框"""
    def __init__(self, parent=None, book_data=None):
        super().__init__(parent)
        #  # 初始化新模块
        # self.ai_assistant = AIAssistant()
        # self.cloud_sync = CloudSync()
        # self.version_control = VersionControl()
        # self.shortcut_manager = ShortcutManager()
        # self.window_manager = None  # 主窗口不加入管理器
        
        # # 设置快捷键
        # self.setup_shortcuts()
        self.book_data = book_data
        self.setWindowTitle("新建作品" if not book_data else "编辑作品")
        self.setModal(True)
        self.resize(400, 300)
        self.init_ui()
        
        if book_data:
            self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 作品名称
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("作品名称："))
        self.name_edit = QLineEdit()
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)
        
        # 作者
        author_layout = QHBoxLayout()
        author_layout.addWidget(QLabel("作者："))
        self.author_edit = QLineEdit()
        author_layout.addWidget(self.author_edit)
        layout.addLayout(author_layout)
        
        # 简介
        layout.addWidget(QLabel("作品简介："))
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(100)
        layout.addWidget(self.desc_edit)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def load_data(self):
        """加载已有数据"""
        self.name_edit.setText(self.book_data[1])  # name
        self.author_edit.setText(self.book_data[2])  # author
        self.desc_edit.setText(self.book_data[3])  # description
    
    def get_data(self):
        """获取输入数据"""
        return {
            'name': self.name_edit.text().strip(),
            'author': self.author_edit.text().strip(),
            'description': self.desc_edit.toPlainText().strip()
        }

class CharacterDialog(QDialog):
    """人物设定对话框"""
    def __init__(self, parent=None, char_data=None):
        super().__init__(parent)
        self.char_data = char_data
        self.setWindowTitle("新建人物" if not char_data else "编辑人物")
        self.setModal(True)
        self.resize(500, 600)
        self.init_ui()
        
        if char_data:
            self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 使用选项卡组织内容
        tabs = QTabWidget()
        
        # ===== 基本信息选项卡 =====
        basic_tab = QWidget()
        basic_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        basic_layout.addRow("姓名：", self.name_edit)
        
        self.role_edit = QLineEdit()
        basic_layout.addRow("角色定位：", self.role_edit)
        
        self.age_edit = QLineEdit()
        basic_layout.addRow("年龄：", self.age_edit)
        
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["男", "女", "其他"])
        basic_layout.addRow("性别：", self.gender_combo)
        
        basic_tab.setLayout(basic_layout)
        tabs.addTab(basic_tab, "基本信息")
        
        # ===== 性格外貌选项卡 =====
        appearance_tab = QWidget()
        appearance_layout = QVBoxLayout()
        
        appearance_layout.addWidget(QLabel("性格描述："))
        self.personality_edit = QTextEdit()
        self.personality_edit.setMaximumHeight(100)
        appearance_layout.addWidget(self.personality_edit)
        
        appearance_layout.addWidget(QLabel("外貌特征："))
        self.appearance_edit = QTextEdit()
        self.appearance_edit.setMaximumHeight(100)
        appearance_layout.addWidget(self.appearance_edit)
        
        appearance_tab.setLayout(appearance_layout)
        tabs.addTab(appearance_tab, "性格外貌")
        
        # ===== 背景关系选项卡 =====
        background_tab = QWidget()
        background_layout = QVBoxLayout()
        
        background_layout.addWidget(QLabel("背景故事："))
        self.background_edit = QTextEdit()
        self.background_edit.setMaximumHeight(150)
        background_layout.addWidget(self.background_edit)
        
        background_layout.addWidget(QLabel("人物关系："))
        self.relationships_edit = QTextEdit()
        self.relationships_edit.setMaximumHeight(150)
        background_layout.addWidget(self.relationships_edit)
        
        background_tab.setLayout(background_layout)
        tabs.addTab(background_tab, "背景关系")
        
        # ===== 备注选项卡 =====
        notes_tab = QWidget()
        notes_layout = QVBoxLayout()
        
        self.notes_edit = QTextEdit()
        notes_layout.addWidget(self.notes_edit)
        
        notes_tab.setLayout(notes_layout)
        tabs.addTab(notes_tab, "备注")
        
        layout.addWidget(tabs)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def load_data(self):
        """加载已有数据"""
        # char_data: (id, book_id, name, role, age, gender, personality, appearance, 
        #             background, relationships, notes, create_time, update_time)
        self.name_edit.setText(self.char_data[2])  # name
        self.role_edit.setText(self.char_data[3])  # role
        self.age_edit.setText(self.char_data[4])  # age
        
        index = self.gender_combo.findText(self.char_data[5])
        if index >= 0:
            self.gender_combo.setCurrentIndex(index)
        
        self.personality_edit.setText(self.char_data[6])  # personality
        self.appearance_edit.setText(self.char_data[7])  # appearance
        self.background_edit.setText(self.char_data[8])  # background
        self.relationships_edit.setText(self.char_data[9])  # relationships
        self.notes_edit.setText(self.char_data[10])  # notes
    
    def get_data(self):
        """获取输入数据"""
        return {
            'name': self.name_edit.text().strip(),
            'role': self.role_edit.text().strip(),
            'age': self.age_edit.text().strip(),
            'gender': self.gender_combo.currentText(),
            'personality': self.personality_edit.toPlainText().strip(),
            'appearance': self.appearance_edit.toPlainText().strip(),
            'background': self.background_edit.toPlainText().strip(),
            'relationships': self.relationships_edit.toPlainText().strip(),
            'notes': self.notes_edit.toPlainText().strip()
        }

class OutlineDialog(QDialog):
    """大纲/笔记对话框"""
    def __init__(self, parent=None, outline_data=None, chapters=None):
        super().__init__(parent)
        self.outline_data = outline_data
        self.chapters = chapters or []
        self.setWindowTitle("新建大纲" if not outline_data else "编辑大纲")
        self.setModal(True)
        self.resize(500, 400)
        self.init_ui()
        
        if outline_data:
            self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 标题
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("标题："))
        self.title_edit = QLineEdit()
        title_layout.addWidget(self.title_edit)
        layout.addLayout(title_layout)
        
        # 类型
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("类型："))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["plot", "note", "idea"])
        self.type_combo.setItemText(0, "情节")
        self.type_combo.setItemText(1, "笔记")
        self.type_combo.setItemText(2, "灵感")
        type_layout.addWidget(self.type_combo)
        
        type_layout.addWidget(QLabel("关联章节："))
        self.chapter_combo = QComboBox()
        self.chapter_combo.addItem("无", None)
        for chapter in self.chapters:
            self.chapter_combo.addItem(chapter[1], chapter[0])  # 显示标题，存储ID
        type_layout.addWidget(self.chapter_combo)
        
        type_layout.addStretch()
        layout.addLayout(type_layout)
        
        # 内容
        layout.addWidget(QLabel("内容："))
        self.content_edit = QTextEdit()
        layout.addWidget(self.content_edit)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def load_data(self):
        """加载已有数据"""
        # outline_data: (id, book_id, title, content, outline_type, chapter_id, ...)
        self.title_edit.setText(self.outline_data[2])  # title
        self.content_edit.setText(self.outline_data[3])  # content
        
        index = self.type_combo.findText(self.outline_data[4])
        if index >= 0:
            self.type_combo.setCurrentIndex(index)
        
        # 选择关联章节
        chapter_id = self.outline_data[5]
        if chapter_id:
            for i in range(self.chapter_combo.count()):
                if self.chapter_combo.itemData(i) == chapter_id:
                    self.chapter_combo.setCurrentIndex(i)
                    break
    
    def get_data(self):
        """获取输入数据"""
        return {
            'title': self.title_edit.text().strip(),
            'content': self.content_edit.toPlainText().strip(),
            'outline_type': self.type_combo.currentText(),
            'chapter_id': self.chapter_combo.currentData()
        }

class MainWindow(QMainWindow):
    """主窗口"""
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_book_id = None
        self.current_chapter_id = None
        self.current_theme = "light"  # light/dark
        
         # 初始化新模块（添加这几行）
        self.ai_assistant = AIAssistant()
        self.cloud_sync = CloudSync()
        self.version_control = VersionControl()
        self.shortcut_manager = ShortcutManager()
        self.window_manager = None        
        self.init_ui()
        self.load_books()
        self.setup_auto_save()
        self.setup_shortcuts()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("梦想家写作 专业版")
        self.setGeometry(100, 100, 1200, 800)
        
        # 设置应用图标（如果有）
        # self.setWindowIcon(QIcon("icons/app.png"))
        
        # 创建菜单栏
        # self.create_menu_bar()
        
        # 创建中心部件（使用分裂器）
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 左侧面板（作品管理）
        self.left_panel = QWidget()
        self.left_panel.setObjectName("sidebar")
        self.left_panel.setFixedWidth(250)
        self.left_panel.setStyleSheet("background-color: #f5f5f5; border-right: 1px solid #ddd;")
        
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)
        
        # 作品选择
        book_layout = QHBoxLayout()
        book_layout.addWidget(QLabel("当前作品："))
        
        self.book_combo = QComboBox()
        self.book_combo.currentIndexChanged.connect(self.on_book_changed)
        book_layout.addWidget(self.book_combo)
        
        left_layout.addLayout(book_layout)
        
        # 选项卡：章节/人物/大纲
        self.left_tabs = QTabWidget()
        
        # === 章节选项卡 ===
        self.chapter_tab = QWidget()
        chapter_layout = QVBoxLayout(self.chapter_tab)
        
        self.chapter_list = QListWidget()
        self.chapter_list.itemClicked.connect(self.on_chapter_clicked)
        chapter_layout.addWidget(self.chapter_list)
        
        chapter_btn_layout = QHBoxLayout()
        
        self.add_chapter_btn = QPushButton("新建章节")
        self.add_chapter_btn.clicked.connect(self.add_chapter)
        chapter_btn_layout.addWidget(self.add_chapter_btn)
        
        self.del_chapter_btn = QPushButton("删除")
        self.del_chapter_btn.clicked.connect(self.delete_chapter)
        chapter_btn_layout.addWidget(self.del_chapter_btn)
        
        chapter_layout.addLayout(chapter_btn_layout)
        self.left_tabs.addTab(self.chapter_tab, "章节")
        
        # === 人物选项卡 ===
        self.character_tab = QWidget()
        character_layout = QVBoxLayout(self.character_tab)
        
        self.character_list = QListWidget()
        self.character_list.itemClicked.connect(self.on_character_clicked)
        character_layout.addWidget(self.character_list)
        
        character_btn_layout = QHBoxLayout()
        
        self.add_character_btn = QPushButton("新建人物")
        self.add_character_btn.clicked.connect(self.add_character)
        character_btn_layout.addWidget(self.add_character_btn)
        
        self.del_character_btn = QPushButton("删除")
        self.del_character_btn.clicked.connect(self.delete_character)
        character_btn_layout.addWidget(self.del_character_btn)
        
        character_layout.addLayout(character_btn_layout)
        self.left_tabs.addTab(self.character_tab, "人物")
        
        # === 大纲选项卡 ===
        self.outline_tab = QWidget()
        outline_layout = QVBoxLayout(self.outline_tab)
        
        # 大纲类型过滤
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("显示："))
        self.outline_filter = QComboBox()
        self.outline_filter.addItems(["全部", "情节", "笔记", "灵感"])
        self.outline_filter.currentIndexChanged.connect(self.load_outlines)
        filter_layout.addWidget(self.outline_filter)
        filter_layout.addStretch()
        outline_layout.addLayout(filter_layout)
        
        self.outline_list = QListWidget()
        self.outline_list.itemClicked.connect(self.on_outline_clicked)
        outline_layout.addWidget(self.outline_list)
        
        outline_btn_layout = QHBoxLayout()
        
        self.add_outline_btn = QPushButton("新建")
        self.add_outline_btn.clicked.connect(self.add_outline)
        outline_btn_layout.addWidget(self.add_outline_btn)
        
        self.del_outline_btn = QPushButton("删除")
        self.del_outline_btn.clicked.connect(self.delete_outline)
        outline_btn_layout.addWidget(self.del_outline_btn)
        
        outline_layout.addLayout(outline_btn_layout)
        self.left_tabs.addTab(self.outline_tab, "大纲")
        
        left_layout.addWidget(self.left_tabs)
        
        # 右侧主编辑区
        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(10, 10, 10, 10)
        
        # 编辑器工具栏
        editor_toolbar = QHBoxLayout()
        
        editor_toolbar.addWidget(QLabel("章节标题："))
        self.chapter_title_edit = QLineEdit()
        self.chapter_title_edit.setFixedWidth(300)
        editor_toolbar.addWidget(self.chapter_title_edit)
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.save_chapter)
        editor_toolbar.addWidget(self.save_btn)
        
        editor_toolbar.addStretch()
        
        # 字体设置
        editor_toolbar.addWidget(QLabel("字体："))
        self.font_combo = QFontComboBox()
        self.font_combo.currentFontChanged.connect(self.change_font)
        editor_toolbar.addWidget(self.font_combo)
        
        self.font_size = QSpinBox()
        self.font_size.setRange(8, 72)
        self.font_size.setValue(14)
        self.font_size.valueChanged.connect(self.change_font_size)
        editor_toolbar.addWidget(self.font_size)
        
        # 主题切换
        self.theme_btn = QPushButton("🌙 黑夜模式")
        self.theme_btn.clicked.connect(self.toggle_theme)
        editor_toolbar.addWidget(self.theme_btn)
        
        right_layout.addLayout(editor_toolbar)
        
        # 字数统计
        self.word_count_label = QLabel("字数：0")
        self.word_count_label.setAlignment(Qt.AlignRight)
        right_layout.addWidget(self.word_count_label)
        
        # 编辑器
        self.editor = QTextEdit()
        self.editor.textChanged.connect(self.update_word_count)
        right_layout.addWidget(self.editor)
        
        # 添加到主布局
        main_layout.addWidget(self.left_panel)
        main_layout.addWidget(self.right_panel, 1)
        
        # 创建状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        
        self.auto_save_label = QLabel("自动保存：已开启")
        self.status_bar.addPermanentWidget(self.auto_save_label)
        
        # 应用默认主题
        self.apply_theme()

        self.create_menu_bar()
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        new_book_action = QAction("新建作品", self)
        new_book_action.triggered.connect(self.new_book)
        file_menu.addAction(new_book_action)
        
        open_book_action = QAction("打开作品", self)
        open_book_action.triggered.connect(self.open_book)
        file_menu.addAction(open_book_action)
        
        file_menu.addSeparator()
        
        export_menu = file_menu.addMenu("导出")
        
        export_word_action = QAction("导出为Word", self)
        export_word_action.triggered.connect(self.export_word)
        export_menu.addAction(export_word_action)
        
        export_txt_action = QAction("导出为TXT", self)
        export_txt_action.triggered.connect(self.export_txt)
        export_menu.addAction(export_txt_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑")
        
        # 视图菜单
        view_menu = menubar.addMenu("视图")
        
        theme_action = QAction("切换主题", self)
        theme_action.triggered.connect(self.toggle_theme)
        view_menu.addAction(theme_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def load_books(self):
        """加载作品列表"""
        self.book_combo.clear()
        books = self.db.get_books()
        for book in books:
            self.book_combo.addItem(book[1], book[0])  # 显示名称，存储ID
    
    def on_book_changed(self, index):
        """切换作品"""
        if index >= 0:
            self.current_book_id = self.book_combo.itemData(index)
            self.load_chapters()
            self.load_characters()
            self.load_outlines()
            self.status_label.setText(f"已打开作品：{self.book_combo.currentText()}")
    
    def load_chapters(self):
        """加载章节列表"""
        self.chapter_list.clear()
        if not self.current_book_id:
            return
        
        chapters = self.db.get_chapters(self.current_book_id)
        for chapter in chapters:
            item = QListWidgetItem(f"{chapter[1]} ({chapter[2]}字)")
            item.setData(Qt.UserRole, chapter[0])  # 存储章节ID
            self.chapter_list.addItem(item)
    
    def load_characters(self):
        """加载人物列表"""
        self.character_list.clear()
        if not self.current_book_id:
            return
        
        characters = self.db.get_characters(self.current_book_id)
        for char in characters:
            item = QListWidgetItem(f"{char[1]} ({char[2]})")
            item.setData(Qt.UserRole, char[0])
            self.character_list.addItem(item)
    
    def load_outlines(self):
        """加载大纲列表"""
        self.outline_list.clear()
        if not self.current_book_id:
            return
        
        # 获取过滤类型
        filter_text = self.outline_filter.currentText()
        if filter_text == "全部":
            outlines = self.db.get_outlines(self.current_book_id)
        else:
            type_map = {"情节": "plot", "笔记": "note", "灵感": "idea"}
            outlines = self.db.get_outlines(self.current_book_id, type_map[filter_text])
        
        for outline in outlines:
            # outline: (id, title, content, type, chapter_id, chapter_title, create_time, update_time)
            type_icon = "📖" if outline[3] == "plot" else "📝" if outline[3] == "note" else "💡"
            display_text = f"{type_icon} {outline[1]}"
            if outline[5]:  # 如果有关联章节
                display_text += f" [关联:{outline[5]}]"
            
            item = QListWidgetItem(display_text)
            item.setData(Qt.UserRole, outline[0])
            self.outline_list.addItem(item)
    
    def on_chapter_clicked(self, item):
        """点击章节"""
        chapter_id = item.data(Qt.UserRole)
        self.current_chapter_id = chapter_id
        
        chapter = self.db.get_chapter(chapter_id)
        if chapter:
            self.chapter_title_edit.setText(chapter[2])  # title
            self.editor.setText(chapter[3] or "")  # content
            self.status_label.setText(f"已打开章节：{chapter[2]}")
    
    def on_character_clicked(self, item):
        """点击人物"""
        char_id = item.data(Qt.UserRole)
        char = self.db.get_character(char_id)
        if char:
            dialog = CharacterDialog(self, char)
            if dialog.exec_() == QDialog.Accepted:
                data = dialog.get_data()
                self.db.update_character(char_id, **data)
                self.load_characters()
    
    def on_outline_clicked(self, item):
        """点击大纲"""
        outline_id = item.data(Qt.UserRole)
        outline = self.db.get_outline(outline_id)
        if outline:
            chapters = self.db.get_chapters(self.current_book_id)
            dialog = OutlineDialog(self, outline, chapters)
            if dialog.exec_() == QDialog.Accepted:
                data = dialog.get_data()
                self.db.update_outline(outline_id, **data)
                self.load_outlines()
    
    # def new_book(self):
    #     """新建作品"""
    #     dialog = BookDialog(self)
    #     if dialog.exec_() == QDialog.Accepted:
    #         data = dialog.get_data()
    #         if data['name']:
    #             book_id = self.db.add_book(data['name'], data['author'], data['description'])
    #             self.load_books()
    #             # 选中新创建的作品
    #             index = self.book_combo.findData(book_id)
    #             if index >= 0:
    #                 self.book_combo.setCurrentIndex(index)
    #             self.status_label.setText(f"已创建作品：{data['name']}")
    def new_book(self):
        """新建作品"""
        dialog = BookDialog(self)
        result = dialog.exec_()
        
        # 如果点击了保存按钮
        if result == QDialog.Accepted:
            data = dialog.get_data()
            if data['name']:
                # 创建作品
                book_id = self.db.add_book(data['name'], data['author'], data['description'])
                # 刷新列表
                self.load_books()
                # 选中新作品
                index = self.book_combo.findData(book_id)
                if index >= 0:
                    self.book_combo.setCurrentIndex(index)
                self.status_label.setText(f"已创建作品：{data['name']}")
        
        # 彻底关闭对话框（关键！）
        dialog.deleteLater()

    
    def open_book(self):
        """打开作品（已在下拉框中，此方法用于刷新）"""
        self.load_books()
    
    def add_chapter(self):
        """新建章节"""
        if not self.current_book_id:
            QMessageBox.warning(self, "警告", "请先选择作品")
            return
        
        title, ok = QInputDialog.getText(self, "新建章节", "请输入章节名称：")
        if ok and title:
            # 获取当前最大顺序
            chapters = self.db.get_chapters(self.current_book_id)
            chapter_order = len(chapters)
            
            chapter_id = self.db.add_chapter(self.current_book_id, title, "", chapter_order)
            self.load_chapters()
            
            # 自动选中新章节
            for i in range(self.chapter_list.count()):
                if self.chapter_list.item(i).data(Qt.UserRole) == chapter_id:
                    self.chapter_list.setCurrentRow(i)
                    self.on_chapter_clicked(self.chapter_list.item(i))
                    break
            
            self.status_label.setText(f"已创建章节：{title}")
    
    def delete_chapter(self):
        """删除章节"""
        current_item = self.chapter_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择要删除的章节")
            return
        
        chapter_id = current_item.data(Qt.UserRole)
        chapter_title = current_item.text()
        
        reply = QMessageBox.question(self, "确认删除", 
                                     f"确定要删除章节「{chapter_title}」吗？",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.db.delete_chapter(chapter_id)
            self.load_chapters()
            
            if chapter_id == self.current_chapter_id:
                self.chapter_title_edit.clear()
                self.editor.clear()
                self.current_chapter_id = None
            
            self.status_label.setText(f"已删除章节")
    
    
    def save_chapter(self):
        """保存章节（带版本控制）"""
        if not self.current_chapter_id:
            QMessageBox.warning(self, "警告", "没有正在编辑的章节")
            return
        
        title = self.chapter_title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "警告", "章节标题不能为空")
            return
        
        content = self.editor.toPlainText()
        self.db.update_chapter(self.current_chapter_id, title, content)
        
        # 更新列表显示
        self.load_chapters()
        self.status_label.setText(f"已保存：{title} ({QDateTime.currentDateTime().toString('hh:mm:ss')})")
        
        # 添加版本记录
        if hasattr(self, 'version_control'):
            file_path = f"data/chapters/{self.current_chapter_id}.txt"
            self.version_control.create_version(file_path, content, {
                'note': '自动保存',
                'chapter_title': title
            })

    
    def add_character(self):
        """新建人物"""
        if not self.current_book_id:
            QMessageBox.warning(self, "警告", "请先选择作品")
            return
        
        dialog = CharacterDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if data['name']:
                self.db.add_character(self.current_book_id, **data)
                self.load_characters()
                self.status_label.setText(f"已创建人物：{data['name']}")
    
    def delete_character(self):
        """删除人物"""
        current_item = self.character_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择要删除的人物")
            return
        
        char_id = current_item.data(Qt.UserRole)
        char_name = current_item.text()
        
        reply = QMessageBox.question(self, "确认删除", 
                                     f"确定要删除人物「{char_name}」吗？",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.db.delete_character(char_id)
            self.load_characters()
            self.status_label.setText(f"已删除人物")
    
    def add_outline(self):
        """新建大纲"""
        if not self.current_book_id:
            QMessageBox.warning(self, "警告", "请先选择作品")
            return
        
        chapters = self.db.get_chapters(self.current_book_id)
        dialog = OutlineDialog(self, None, chapters)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if data['title']:
                self.db.add_outline(self.current_book_id, **data)
                self.load_outlines()
                self.status_label.setText(f"已创建大纲：{data['title']}")
    
    def delete_outline(self):
        """删除大纲"""
        current_item = self.outline_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择要删除的大纲")
            return
        
        outline_id = current_item.data(Qt.UserRole)
        outline_title = current_item.text()
        
        reply = QMessageBox.question(self, "确认删除", 
                                     f"确定要删除「{outline_title}」吗？",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.db.delete_outline(outline_id)
            self.load_outlines()
            self.status_label.setText(f"已删除大纲")
    
    def update_word_count(self):
        """更新字数统计"""
        content = self.editor.toPlainText()
        # 简单统计中文字符
        chinese_chars = [c for c in content if '\u4e00' <= c <= '\u9fff']
        count = len(chinese_chars)
        self.word_count_label.setText(f"字数：{count}")
    
    def change_font(self, font):
        """改变字体"""
        current_font = self.editor.currentFont()
        current_font.setFamily(font.family())
        self.editor.setCurrentFont(current_font)
    
    def change_font_size(self, size):
        """改变字号"""
        self.editor.setFontPointSize(size)
    
    def toggle_theme(self):
        """切换主题"""
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        self.theme_btn.setText("☀️ 白天模式" if self.current_theme == "dark" else "🌙 黑夜模式")
        self.apply_theme()
    
    def apply_theme(self):
        """应用主题"""
        style = Styles.get_style(self.current_theme)
        self.setStyleSheet(style)
    
    def setup_auto_save(self):
        """设置自动保存"""
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save)
        self.auto_save_timer.start(120000)  # 2分钟
    
    def auto_save(self):
        """自动保存"""
        if self.current_chapter_id and self.editor.document().isModified():
            self.save_chapter()
            self.auto_save_label.setText("自动保存：已保存")
        else:
            self.auto_save_label.setText("自动保存：已开启")
    
    def export_word(self):
        """导出为Word"""
        if not self.current_book_id:
            QMessageBox.warning(self, "警告", "请先选择作品")
            return
        
        # 获取作品信息
        book = self.db.get_book(self.current_book_id)
        book_name = book[1]
        
        # 获取所有章节
        chapters_data = self.db.get_chapters(self.current_book_id)
        chapters = []
        for ch in chapters_data:
            chapter = self.db.get_chapter(ch[0])
            chapters.append((chapter[2], chapter[3] or ""))  # (标题, 内容)
        
        if not chapters:
            QMessageBox.warning(self, "警告", "作品还没有章节")
            return
        
        # 获取人物（可选）
        characters_data = self.db.get_characters(self.current_book_id)
        characters = []
        for char_data in characters_data:
            char = self.db.get_character(char_data[0])
            characters.append({
                'name': char[2],
                'role': char[3],
                'age': char[4],
                'gender': char[5],
                'personality': char[6],
                'appearance': char[7],
                'background': char[8],
                'relationships': char[9],
                'notes': char[10]
            })
        
        # 获取大纲（可选）
        outlines_data = self.db.get_outlines(self.current_book_id)
        outlines = [{'title': o[1], 'content': o[2]} for o in outlines_data]
        
        # 选择保存位置
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存Word文档", f"{book_name}.docx", "Word文档 (*.docx)"
        )
        
        if file_path:
            try:
                ExportManager.export_to_word(
                    book_name, chapters, characters, outlines, file_path
                )
                QMessageBox.information(self, "成功", f"导出成功！\n保存位置：{file_path}")
                self.status_label.setText(f"已导出：{os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败：{str(e)}")
    
    def export_txt(self):
        """导出为TXT"""
        if not self.current_book_id:
            QMessageBox.warning(self, "警告", "请先选择作品")
            return
        
        book = self.db.get_book(self.current_book_id)
        book_name = book[1]
        
        chapters_data = self.db.get_chapters(self.current_book_id)
        chapters = []
        for ch in chapters_data:
            chapter = self.db.get_chapter(ch[0])
            chapters.append((chapter[2], chapter[3] or ""))
        
        if not chapters:
            QMessageBox.warning(self, "警告", "作品还没有章节")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存TXT文档", f"{book_name}.txt", "文本文件 (*.txt)"
        )
        
        if file_path:
            try:
                ExportManager.export_to_txt(book_name, chapters, file_path)
                QMessageBox.information(self, "成功", f"导出成功！\n保存位置：{file_path}")
                self.status_label.setText(f"已导出：{os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败：{str(e)}")
    
    def show_about(self):
        """显示关于信息"""
        about_text = """
        <h2>梦想家写作 专业版</h2>
        <p>版本：2.0</p>
        <p>一个为网文作者打造的写作软件</p>
        <br>
        <p><b>主要功能：</b></p>
        <ul>
            <li>作品/章节管理</li>
            <li>人物设定管理</li>
            <li>大纲/笔记管理</li>
            <li>自动保存（2分钟）</li>
            <li>字数统计</li>
            <li>Word/TXT导出</li>
            <li>黑夜模式</li>
            <li>自定义字体</li>
        </ul>
        """
        QMessageBox.about(self, "关于", about_text)
    
    def closeEvent(self, event):
        """关闭事件"""
        self.db.close()
        event.accept()
    def setup_shortcuts(self):
        """设置快捷键"""
        # 文件操作
        shortcut = self.shortcut_manager.get_shortcut("save")
        if shortcut:
            self.save_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.save_shortcut.activated.connect(self.save_chapter)
        
        shortcut = self.shortcut_manager.get_shortcut("new_chapter")
        if shortcut:
            self.new_chapter_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.new_chapter_shortcut.activated.connect(self.add_chapter)
        
        # AI助手
        shortcut = self.shortcut_manager.get_shortcut("ai_assistant")
        if shortcut:
            self.ai_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.ai_shortcut.activated.connect(self.show_ai_assistant)
        
        # 统计分析
        shortcut = self.shortcut_manager.get_shortcut("statistics")
        if shortcut:
            self.stats_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.stats_shortcut.activated.connect(self.show_statistics)
        
        # 版本历史
        shortcut = self.shortcut_manager.get_shortcut("version_history")
        if shortcut:
            self.version_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.version_shortcut.activated.connect(self.show_version_history)
        
        # 云同步
        shortcut = self.shortcut_manager.get_shortcut("cloud_sync")
        if shortcut:
            self.sync_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.sync_shortcut.activated.connect(self.show_cloud_sync)
        
        # 主题切换
        shortcut = self.shortcut_manager.get_shortcut("toggle_theme")
        if shortcut:
            self.theme_shortcut = QShortcut(QKeySequence(shortcut), self)
            self.theme_shortcut.activated.connect(self.toggle_theme)
    
    # def create_menu_bar(self):
    #     """更新菜单栏"""
    #     menubar = self.menuBar()
        
    #     # ... 原有菜单 ...
        
    #     # ===== 工具菜单 =====
    #     tools_menu = menubar.addMenu("工具")
        
    #     ai_action = QAction("🤖 AI写作助手", self)
    #     ai_action.triggered.connect(self.show_ai_assistant)
    #     ai_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("ai_assistant")))
    #     tools_menu.addAction(ai_action)
        
    #     stats_action = QAction("📊 统计分析", self)
    #     stats_action.triggered.connect(self.show_statistics)
    #     stats_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("statistics")))
    #     tools_menu.addAction(stats_action)
        
    #     version_action = QAction("📜 版本历史", self)
    #     version_action.triggered.connect(self.show_version_history)
    #     version_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("version_history")))
    #     tools_menu.addAction(version_action)
        
    #     sync_action = QAction("☁️ 云同步", self)
    #     sync_action.triggered.connect(self.show_cloud_sync)
    #     sync_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("cloud_sync")))
    #     tools_menu.addAction(sync_action)
        
    #     tools_menu.addSeparator()
        
    #     shortcut_action = QAction("⌨️ 快捷键设置", self)
    #     shortcut_action.triggered.connect(self.show_shortcut_settings)
    #     tools_menu.addAction(shortcut_action)
        
    #     # ===== 窗口菜单（如果作为主窗口）=====
    #     if not self.window_manager:  # 只有主窗口才显示窗口菜单
    #         window_menu = WindowMenu("窗口", self)
    #         window_menu.set_manager(self.parent().window_manager if self.parent() else None)
    #         menubar.addMenu(window_menu)
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # ===== 文件菜单 =====
        file_menu = menubar.addMenu("文件")
        
        new_book_action = QAction("新建作品", self)
        new_book_action.triggered.connect(self.new_book)
        file_menu.addAction(new_book_action)
        
        open_book_action = QAction("打开作品", self)
        open_book_action.triggered.connect(self.open_book)
        file_menu.addAction(open_book_action)
        
        file_menu.addSeparator()
        
        export_menu = file_menu.addMenu("导出")
        
        export_word_action = QAction("导出为Word", self)
        export_word_action.triggered.connect(self.export_word)
        export_menu.addAction(export_word_action)
        
        export_txt_action = QAction("导出为TXT", self)
        export_txt_action.triggered.connect(self.export_txt)
        export_menu.addAction(export_txt_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # # ===== 编辑菜单 =====
        # edit_menu = menubar.addMenu("编辑")
        # # 添加一个占位动作，防止菜单为空
        # placeholder_action = QAction("（暂无功能）", self)
        # placeholder_action.setEnabled(False)  # 灰色显示，不能点击
        # edit_menu.addAction(placeholder_action)
         # ===== 编辑菜单 =====
        edit_menu = menubar.addMenu("编辑")
        
        # 撤销
        undo_action = QAction("撤销", self)
        undo_action.setShortcut(QKeySequence("Ctrl+Z"))
        undo_action.triggered.connect(self.editor.undo)
        edit_menu.addAction(undo_action)
        
        # 重做
        redo_action = QAction("重做", self)
        redo_action.setShortcut(QKeySequence("Ctrl+Y"))
        redo_action.triggered.connect(self.editor.redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        # 剪切
        cut_action = QAction("剪切", self)
        cut_action.setShortcut(QKeySequence("Ctrl+X"))
        cut_action.triggered.connect(self.editor.cut)
        edit_menu.addAction(cut_action)
        
        # 复制
        copy_action = QAction("复制", self)
        copy_action.setShortcut(QKeySequence("Ctrl+C"))
        copy_action.triggered.connect(self.editor.copy)
        edit_menu.addAction(copy_action)
        
        # 粘贴
        paste_action = QAction("粘贴", self)
        paste_action.setShortcut(QKeySequence("Ctrl+V"))
        paste_action.triggered.connect(self.editor.paste)
        edit_menu.addAction(paste_action)
        
        edit_menu.addSeparator()
        
        # 全选
        select_all_action = QAction("全选", self)
        select_all_action.setShortcut(QKeySequence("Ctrl+A"))
        select_all_action.triggered.connect(self.editor.selectAll)
        edit_menu.addAction(select_all_action)

        
        # ===== 视图菜单 =====
        view_menu = menubar.addMenu("视图")
        
        theme_action = QAction("切换主题", self)
        theme_action.triggered.connect(self.toggle_theme)
        view_menu.addAction(theme_action)
        
        # ===== 工具菜单 =====
        tools_menu = menubar.addMenu("工具")
        
        ai_action = QAction("🤖 AI写作助手", self)
        ai_action.triggered.connect(self.show_ai_assistant)
        ai_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("ai_assistant")))
        tools_menu.addAction(ai_action)
        
        stats_action = QAction("📊 统计分析", self)
        stats_action.triggered.connect(self.show_statistics)
        stats_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("statistics")))
        tools_menu.addAction(stats_action)
        
        version_action = QAction("📜 版本历史", self)
        version_action.triggered.connect(self.show_version_history)
        version_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("version_history")))
        tools_menu.addAction(version_action)
        
        sync_action = QAction("☁️ 云同步", self)
        sync_action.triggered.connect(self.show_cloud_sync)
        sync_action.setShortcut(QKeySequence(self.shortcut_manager.get_shortcut("cloud_sync")))
        tools_menu.addAction(sync_action)
        
        tools_menu.addSeparator()
        
        shortcut_action = QAction("⌨️ 快捷键设置", self)
        shortcut_action.triggered.connect(self.show_shortcut_settings)
        tools_menu.addAction(shortcut_action)
        
        # ===== 窗口菜单 =====
        if not self.window_manager:
            window_menu = WindowMenu("窗口", self)
            window_menu.set_manager(self.parent().window_manager if self.parent() else None)
            menubar.addMenu(window_menu)
        
        # ===== 帮助菜单 =====
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    
    # ===== 新增功能方法 =====
    
    def show_ai_assistant(self):
        """显示AI助手"""
        dialog = AIDialog(self, self.ai_assistant)
        dialog.show()
    
    def show_statistics(self):
        """显示统计分析"""
        if not hasattr(self, 'stats_widget'):
            self.stats_widget = StatisticsWidget(self, self.db)
        
        dialog = QDialog(self)
        dialog.setWindowTitle("统计分析")
        dialog.resize(900, 700)
        
        layout = QVBoxLayout(dialog)
        layout.addWidget(self.stats_widget)
        
        # 刷新数据
        if self.current_book_id:
            self.stats_widget.set_book(self.current_book_id)
        
        dialog.exec_()
    
    def show_version_history(self):
        """显示版本历史"""
        if not self.current_chapter_id:
            QMessageBox.warning(self, "警告", "请先选择一个章节")
            return
        
        current_content = self.editor.toPlainText()
        chapter = self.db.get_chapter(self.current_chapter_id)
        if not chapter:
            return
        
        # 创建版本记录（如果内容有变化）
        file_path = f"data/chapters/{self.current_chapter_id}.txt"
        self.version_control.create_version(file_path, current_content, {
            'note': '手动保存',
            'chapter_title': chapter[2]
        })
        
        dialog = VersionHistoryDialog(
            self, 
            self.version_control,
            file_path,
            current_content
        )
        dialog.exec_()
    
    def on_version_restored(self, file_path, content):
        """版本恢复回调"""
        self.editor.setText(content)
        self.status_label.setText("已恢复到历史版本")
    
    def show_cloud_sync(self):
        """显示云同步设置"""
        dialog = CloudSyncDialog(self, self.cloud_sync)
        dialog.exec_()
    
    def show_shortcut_settings(self):
        """显示快捷键设置"""
        dialog = ShortcutSettingsDialog(self, self.shortcut_manager)
        dialog.exec_()
        # 重新设置快捷键
        self.setup_shortcuts()
    
    