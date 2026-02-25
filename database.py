"""
数据库管理模块 - 使用SQLite存储作品、章节、大纲、人设
"""
import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_path="data/writer.db"):
        """初始化数据库连接"""
        # 确保data文件夹存在
        os.makedirs("data", exist_ok=True)
        
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """连接数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
    
    def commit(self):
        """提交事务"""
        if self.conn:
            self.conn.commit()
    
    def create_tables(self):
        """创建所有表"""
        
        # 作品表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                author TEXT,
                description TEXT,
                create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                cover_path TEXT
            )
        ''')
        
        # 章节表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS chapters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                word_count INTEGER DEFAULT 0,
                chapter_order INTEGER DEFAULT 0,
                status TEXT DEFAULT 'draft',
                create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE
            )
        ''')
        
        # 人物设定表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS characters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                role TEXT,
                age TEXT,
                gender TEXT,
                personality TEXT,
                appearance TEXT,
                background TEXT,
                relationships TEXT,
                notes TEXT,
                create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE
            )
        ''')
        
        # 大纲表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS outlines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT,
                outline_type TEXT DEFAULT 'plot',  -- plot: 情节, note: 笔记, idea: 灵感
                chapter_id INTEGER,
                create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
                FOREIGN KEY (chapter_id) REFERENCES chapters (id) ON DELETE SET NULL
            )
        ''')
        
        self.commit()
    
    # ========== 作品管理 ==========
    
    def add_book(self, name, author="", description=""):
        """添加新作品"""
        self.cursor.execute('''
            INSERT INTO books (name, author, description, update_time)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (name, author, description))
        self.commit()
        return self.cursor.lastrowid
    
    def get_books(self):
        """获取所有作品"""
        self.cursor.execute('''
            SELECT id, name, author, description, create_time, update_time
            FROM books ORDER BY update_time DESC
        ''')
        return self.cursor.fetchall()
    
    def get_book(self, book_id):
        """获取单个作品"""
        self.cursor.execute('''
            SELECT * FROM books WHERE id = ?
        ''', (book_id,))
        return self.cursor.fetchone()
    
    def update_book(self, book_id, name, author, description):
        """更新作品信息"""
        self.cursor.execute('''
            UPDATE books 
            SET name = ?, author = ?, description = ?, update_time = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (name, author, description, book_id))
        self.commit()
    
    def delete_book(self, book_id):
        """删除作品（会级联删除相关章节、人物、大纲）"""
        self.cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
        self.commit()
    
    # ========== 章节管理 ==========
    
    def add_chapter(self, book_id, title, content="", chapter_order=0):
        """添加新章节"""
        word_count = len(content)
        self.cursor.execute('''
            INSERT INTO chapters (book_id, title, content, word_count, chapter_order, update_time)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (book_id, title, content, word_count, chapter_order))
        self.commit()
        return self.cursor.lastrowid
    
    def get_chapters(self, book_id):
        """获取作品的所有章节"""
        self.cursor.execute('''
            SELECT id, title, word_count, chapter_order, status, create_time, update_time
            FROM chapters 
            WHERE book_id = ? 
            ORDER BY chapter_order, create_time
        ''', (book_id,))
        return self.cursor.fetchall()
    
    def get_chapter(self, chapter_id):
        """获取单个章节（包括内容）"""
        self.cursor.execute('''
            SELECT * FROM chapters WHERE id = ?
        ''', (chapter_id,))
        return self.cursor.fetchone()
    
    def update_chapter(self, chapter_id, title, content):
        """更新章节"""
        word_count = len(content)
        self.cursor.execute('''
            UPDATE chapters 
            SET title = ?, content = ?, word_count = ?, update_time = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, content, word_count, chapter_id))
        self.commit()
    
    def update_chapter_order(self, chapter_id, chapter_order):
        """更新章节顺序"""
        self.cursor.execute('''
            UPDATE chapters SET chapter_order = ? WHERE id = ?
        ''', (chapter_order, chapter_id))
        self.commit()
    
    def delete_chapter(self, chapter_id):
        """删除章节"""
        self.cursor.execute('DELETE FROM chapters WHERE id = ?', (chapter_id,))
        self.commit()
    
    # ========== 人物管理 ==========
    
    def add_character(self, book_id, name, role="", age="", gender="", 
                     personality="", appearance="", background="", relationships="", notes=""):
        """添加新人物"""
        self.cursor.execute('''
            INSERT INTO characters 
            (book_id, name, role, age, gender, personality, appearance, background, relationships, notes, update_time)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (book_id, name, role, age, gender, personality, appearance, background, relationships, notes))
        self.commit()
        return self.cursor.lastrowid
    
    def get_characters(self, book_id):
        """获取作品的所有人物"""
        self.cursor.execute('''
            SELECT id, name, role, age, gender, create_time, update_time
            FROM characters 
            WHERE book_id = ? 
            ORDER BY name
        ''', (book_id,))
        return self.cursor.fetchall()
    
    def get_character(self, character_id):
        """获取单个人物详情"""
        self.cursor.execute('SELECT * FROM characters WHERE id = ?', (character_id,))
        return self.cursor.fetchone()
    
    def update_character(self, character_id, name, role, age, gender, 
                        personality, appearance, background, relationships, notes):
        """更新人物信息"""
        self.cursor.execute('''
            UPDATE characters 
            SET name = ?, role = ?, age = ?, gender = ?, 
                personality = ?, appearance = ?, background = ?, 
                relationships = ?, notes = ?, update_time = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (name, role, age, gender, personality, appearance, background, relationships, notes, character_id))
        self.commit()
    
    def delete_character(self, character_id):
        """删除人物"""
        self.cursor.execute('DELETE FROM characters WHERE id = ?', (character_id,))
        self.commit()
    
    # ========== 大纲管理 ==========
    
    def add_outline(self, book_id, title, content="", outline_type="plot", chapter_id=None):
        """添加大纲/笔记"""
        self.cursor.execute('''
            INSERT INTO outlines (book_id, title, content, outline_type, chapter_id, update_time)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (book_id, title, content, outline_type, chapter_id))
        self.commit()
        return self.cursor.lastrowid
    
    def get_outlines(self, book_id, outline_type=None):
        """获取大纲列表"""
        if outline_type:
            self.cursor.execute('''
                SELECT o.id, o.title, o.content, o.outline_type, o.chapter_id, 
                       c.title as chapter_title, o.create_time, o.update_time
                FROM outlines o
                LEFT JOIN chapters c ON o.chapter_id = c.id
                WHERE o.book_id = ? AND o.outline_type = ?
                ORDER BY o.update_time DESC
            ''', (book_id, outline_type))
        else:
            self.cursor.execute('''
                SELECT o.id, o.title, o.content, o.outline_type, o.chapter_id, 
                       c.title as chapter_title, o.create_time, o.update_time
                FROM outlines o
                LEFT JOIN chapters c ON o.chapter_id = c.id
                WHERE o.book_id = ?
                ORDER BY o.outline_type, o.update_time DESC
            ''', (book_id,))
        return self.cursor.fetchall()
    
    def get_outline(self, outline_id):
        """获取单个大纲"""
        self.cursor.execute('SELECT * FROM outlines WHERE id = ?', (outline_id,))
        return self.cursor.fetchone()
    
    def update_outline(self, outline_id, title, content, outline_type, chapter_id):
        """更新大纲"""
        self.cursor.execute('''
            UPDATE outlines 
            SET title = ?, content = ?, outline_type = ?, chapter_id = ?, update_time = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, content, outline_type, chapter_id, outline_id))
        self.commit()
    
    def delete_outline(self, outline_id):
        """删除大纲"""
        self.cursor.execute('DELETE FROM outlines WHERE id = ?', (outline_id,))
        self.commit()