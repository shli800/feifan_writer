"""
统计分析模块 - 写作数据分析和可视化
"""
import os
import json
from datetime import datetime, timedelta
from collections import defaultdict
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import *
from PyQt5.QtChart import *
from PyQt5.QtGui import *

class Statistics(QObject):
    """统计分析主类"""
    
    stats_updated = pyqtSignal(dict)
    
    def __init__(self, db):
        super().__init__()
        self.db = db
    
    def get_book_stats(self, book_id):
        """获取作品统计信息"""
        stats = {
            'book_id': book_id,
            'total_chapters': 0,
            'total_words': 0,
            'avg_chapter_words': 0,
            'max_chapter_words': 0,
            'min_chapter_words': 0,
            'chapter_word_counts': [],
            'daily_words': defaultdict(int),
            'weekly_words': defaultdict(int),
            'monthly_words': defaultdict(int),
            'writing_speed': 0,  # 平均每天字数
            'estimated_completion': None,  # 预计完成时间
            'last_update': None,
            'first_update': None
        }
        
        # 获取所有章节
        chapters = self.db.get_chapters(book_id)
        stats['total_chapters'] = len(chapters)
        
        word_counts = []
        for chapter in chapters:
            # 获取完整章节内容
            full_chapter = self.db.get_chapter(chapter[0])
            if full_chapter:
                content = full_chapter[3] or ""
                # 统计中文字符
                chinese_chars = [c for c in content if '\u4e00' <= c <= '\u9fff']
                word_count = len(chinese_chars)
                word_counts.append(word_count)
                
                # 按时间统计
                update_time = datetime.fromisoformat(full_chapter[6])  # update_time
                date_key = update_time.strftime('%Y-%m-%d')
                stats['daily_words'][date_key] += word_count
                
                week_key = update_time.strftime('%Y-%W')
                stats['weekly_words'][week_key] += word_count
                
                month_key = update_time.strftime('%Y-%m')
                stats['monthly_words'][month_key] += word_count
                
                # 更新时间范围
                if not stats['first_update'] or update_time < stats['first_update']:
                    stats['first_update'] = update_time
                if not stats['last_update'] or update_time > stats['last_update']:
                    stats['last_update'] = update_time
        
        if word_counts:
            stats['total_words'] = sum(word_counts)
            stats['avg_chapter_words'] = stats['total_words'] / len(word_counts)
            stats['max_chapter_words'] = max(word_counts)
            stats['min_chapter_words'] = min(word_counts)
            stats['chapter_word_counts'] = word_counts
            
            # 计算写作速度
            if stats['first_update'] and stats['last_update']:
                days = max((stats['last_update'] - stats['first_update']).days, 1)
                stats['writing_speed'] = stats['total_words'] / days
                
                # 估算完成时间（假设目标字数）
                target_words = 100000  # 假设目标10万字
                if stats['writing_speed'] > 0:
                    remaining_words = max(target_words - stats['total_words'], 0)
                    remaining_days = remaining_words / stats['writing_speed']
                    stats['estimated_completion'] = datetime.now() + timedelta(days=remaining_days)
        
        self.stats_updated.emit(stats)
        return stats
    
    def get_character_stats(self, book_id):
        """获取人物统计"""
        characters = self.db.get_characters(book_id)
        
        stats = {
            'total_characters': len(characters),
            'by_gender': defaultdict(int),
            'by_role': defaultdict(int),
            'characters': []
        }
        
        for char in characters:
            full_char = self.db.get_character(char[0])
            if full_char:
                stats['by_gender'][full_char[5]] += 1  # gender
                stats['by_role'][full_char[3]] += 1     # role
                stats['characters'].append({
                    'name': full_char[2],
                    'role': full_char[3],
                    'gender': full_char[5]
                })
        
        return stats
    
    def get_writing_heatmap(self, book_id, year=None):
        """获取写作热力图数据"""
        if not year:
            year = datetime.now().year
        
        chapters = self.db.get_chapters(book_id)
        heatmap = defaultdict(lambda: defaultdict(int))
        
        for chapter in chapters:
            full_chapter = self.db.get_chapter(chapter[0])
            if full_chapter:
                update_time = datetime.fromisoformat(full_chapter[6])
                if update_time.year == year:
                    week = update_time.isocalendar()[1]
                    weekday = update_time.weekday()
                    
                    content = full_chapter[3] or ""
                    chinese_chars = [c for c in content if '\u4e00' <= c <= '\u9fff']
                    word_count = len(chinese_chars)
                    
                    heatmap[week][weekday] += word_count
        
        return heatmap

class StatisticsWidget(QWidget):
    """统计分析界面组件"""
    
    def __init__(self, parent=None, db=None):
        super().__init__(parent)
        self.db = db
        self.current_book_id = None
        self.stats = Statistics(db) if db else None
        self.init_ui()
        
        if self.stats:
            self.stats.stats_updated.connect(self.update_display)
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 标题
        title = QLabel("📊 写作统计分析")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # 创建选项卡
        self.tab_widget = QTabWidget()
        
        # 1. 概览选项卡
        self.overview_tab = QWidget()
        self.setup_overview_tab()
        self.tab_widget.addTab(self.overview_tab, "概览")
        
        # 2. 趋势图表
        self.trend_tab = QWidget()
        self.setup_trend_tab()
        self.tab_widget.addTab(self.trend_tab, "写作趋势")
        
        # 3. 章节分析
        self.chapter_tab = QWidget()
        self.setup_chapter_tab()
        self.tab_widget.addTab(self.chapter_tab, "章节分析")
        
        # 4. 人物统计
        self.character_tab = QWidget()
        self.setup_character_tab()
        self.tab_widget.addTab(self.character_tab, "人物统计")
        
        # 5. 热力图
        self.heatmap_tab = QWidget()
        self.setup_heatmap_tab()
        self.tab_widget.addTab(self.heatmap_tab, "写作热力图")
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
    
    def setup_overview_tab(self):
        """设置概览选项卡"""
        layout = QVBoxLayout()
        
        # 统计卡片网格
        grid = QGridLayout()
        
        # 总字数
        self.total_words_card = self.create_stat_card("总字数", "0", "#4CAF50")
        grid.addWidget(self.total_words_card, 0, 0)
        
        # 总章节
        self.total_chapters_card = self.create_stat_card("总章节", "0", "#2196F3")
        grid.addWidget(self.total_chapters_card, 0, 1)
        
        # 平均每章字数
        self.avg_words_card = self.create_stat_card("平均每章字数", "0", "#FF9800")
        grid.addWidget(self.avg_words_card, 1, 0)
        
        # 最长章节
        self.max_words_card = self.create_stat_card("最长章节", "0", "#9C27B0")
        grid.addWidget(self.max_words_card, 1, 1)
        
        # 写作速度
        self.speed_card = self.create_stat_card("日均写作", "0字/天", "#F44336")
        grid.addWidget(self.speed_card, 2, 0)
        
        # 预计完成
        self.estimate_card = self.create_stat_card("预计完成", "计算中...", "#607D8B")
        grid.addWidget(self.estimate_card, 2, 1)
        
        layout.addLayout(grid)
        
        # 最近更新
        layout.addWidget(QLabel("最近更新："))
        self.recent_updates = QTextEdit()
        self.recent_updates.setReadOnly(True)
        self.recent_updates.setMaximumHeight(100)
        layout.addWidget(self.recent_updates)
        
        self.overview_tab.setLayout(layout)
    
    def setup_trend_tab(self):
        """设置趋势选项卡"""
        layout = QVBoxLayout()
        
        # 时间范围选择
        range_layout = QHBoxLayout()
        range_layout.addWidget(QLabel("时间范围："))
        
        self.trend_range = QComboBox()
        self.trend_range.addItems(["最近7天", "最近30天", "最近90天", "全部"])
        range_layout.addWidget(self.trend_range)
        
        self.trend_type = QComboBox()
        self.trend_type.addItems(["日更字数", "累计字数"])
        range_layout.addWidget(self.trend_type)
        
        self.refresh_trend_btn = QPushButton("刷新")
        self.refresh_trend_btn.clicked.connect(self.refresh_trend)
        range_layout.addWidget(self.refresh_trend_btn)
        
        range_layout.addStretch()
        layout.addLayout(range_layout)
        
        # 图表视图
        self.trend_chart_view = QChartView()
        self.trend_chart_view.setRenderHint(QPainter.Antialiasing)
        layout.addWidget(self.trend_chart_view)
        
        self.trend_tab.setLayout(layout)
    
    def setup_chapter_tab(self):
        """设置章节分析选项卡"""
        layout = QVBoxLayout()
        
        # 章节字数分布图
        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        layout.addWidget(self.chart_view)
        
        # 章节列表
        self.chapter_stats_table = QTableWidget()
        self.chapter_stats_table.setColumnCount(3)
        self.chapter_stats_table.setHorizontalHeaderLabels(["章节", "字数", "占比"])
        layout.addWidget(self.chapter_stats_table)
        
        self.chapter_tab.setLayout(layout)
    
    def setup_character_tab(self):
        """设置人物统计选项卡"""
        layout = QVBoxLayout()
        
        # 人物统计信息
        self.character_stats = QTextEdit()
        self.character_stats.setReadOnly(True)
        layout.addWidget(self.character_stats)
        
        # 人物列表
        self.character_table = QTableWidget()
        self.character_table.setColumnCount(3)
        self.character_table.setHorizontalHeaderLabels(["姓名", "角色定位", "性别"])
        layout.addWidget(self.character_table)
        
        self.character_tab.setLayout(layout)
    
    def setup_heatmap_tab(self):
        """设置热力图选项卡"""
        layout = QVBoxLayout()
        
        # 年份选择
        year_layout = QHBoxLayout()
        year_layout.addWidget(QLabel("选择年份："))
        
        self.heatmap_year = QSpinBox()
        self.heatmap_year.setRange(2020, 2030)
        self.heatmap_year.setValue(datetime.now().year)
        year_layout.addWidget(self.heatmap_year)
        
        self.refresh_heatmap_btn = QPushButton("生成热力图")
        self.refresh_heatmap_btn.clicked.connect(self.refresh_heatmap)
        year_layout.addWidget(self.refresh_heatmap_btn)
        
        year_layout.addStretch()
        layout.addLayout(year_layout)
        
        # 热力图说明
        info = QLabel("颜色越深表示当天写作字数越多")
        info.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(info)
        
        # 热力图
        self.heatmap_view = QTextEdit()
        self.heatmap_view.setReadOnly(True)
        self.heatmap_view.setFont(QFont("Courier New", 10))
        layout.addWidget(self.heatmap_view)
        
        self.heatmap_tab.setLayout(layout)
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.StyledPanel)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 5px;
                border-left: 5px solid {color};
                padding: 10px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #666; font-size: 12px;")
        layout.addWidget(title_label)
        
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: bold;")
        layout.addWidget(self.value_label)
        
        return card
    
    def set_book(self, book_id):
        """设置当前作品"""
        self.current_book_id = book_id
        if self.stats and book_id:
            self.stats.get_book_stats(book_id)
            self.load_character_stats(book_id)
    
    def update_display(self, stats):
        """更新显示"""
        if not stats:
            return
        
        # 更新概览卡片
        self.total_words_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(f"{stats['total_words']:,}")
        self.total_chapters_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(str(stats['total_chapters']))
        self.avg_words_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(f"{stats['avg_chapter_words']:.0f}")
        self.max_words_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(str(stats['max_chapter_words']))
        self.speed_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(f"{stats['writing_speed']:.0f}字/天")
        
        if stats['estimated_completion']:
            estimate = stats['estimated_completion'].strftime('%Y-%m-%d')
            self.estimate_card.findChild(QLabel, "", Qt.FindChildrenRecursively)[1].setText(estimate)
        
        # 更新最近更新
        if stats['last_update']:
            self.recent_updates.setText(f"最后更新：{stats['last_update'].strftime('%Y-%m-%d %H:%M')}\n")
            self.recent_updates.append(f"首次更新：{stats['first_update'].strftime('%Y-%m-%d %H:%M') if stats['first_update'] else '未知'}")
        
        # 更新图表
        self.update_chapter_chart(stats)
        self.update_trend_chart(stats)
    
    def update_chapter_chart(self, stats):
        """更新章节分布图"""
        if not stats or 'chapter_word_counts' not in stats:
            return
        
        # 创建柱状图
        series = QBarSeries()
        
        for i, count in enumerate(stats['chapter_word_counts']):
            bar_set = QBarSet(f"第{i+1}章")
            bar_set.append(count)
            series.append(bar_set)
        
        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("章节字数分布")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 设置坐标轴
        axisX = QBarCategoryAxis()
        axisX.setTitleText("章节")
        chart.addAxis(axisX, Qt.AlignBottom)
        series.attachAxis(axisX)
        
        axisY = QValueAxis()
        axisY.setTitleText("字数")
        chart.addAxis(axisY, Qt.AlignLeft)
        series.attachAxis(axisY)
        
        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignBottom)
        
        self.chart_view.setChart(chart)
    
    def update_trend_chart(self, stats):
        """更新趋势图"""
        if not stats or 'daily_words' not in stats:
            return
        
        # 获取时间范围
        range_type = self.trend_range.currentText()
        trend_type = self.trend_type.currentText()
        
        # 准备数据
        dates = sorted(stats['daily_words'].keys())
        if range_type == "最近7天":
            dates = dates[-7:]
        elif range_type == "最近30天":
            dates = dates[-30:]
        elif range_type == "最近90天":
            dates = dates[-90:]
        
        series = QLineSeries()
        series.setName("每日字数" if trend_type == "日更字数" else "累计字数")
        
        cumulative = 0
        for i, date in enumerate(dates):
            words = stats['daily_words'][date]
            if trend_type == "累计字数":
                cumulative += words
                series.append(i, cumulative)
            else:
                series.append(i, words)
        
        chart = QChart()
        chart.addSeries(series)
        chart.setTitle(f"写作趋势 - {trend_type}")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 设置坐标轴
        axisX = QValueAxis()
        axisX.setTitleText("天数")
        chart.addAxis(axisX, Qt.AlignBottom)
        series.attachAxis(axisX)
        
        axisY = QValueAxis()
        axisY.setTitleText("字数")
        chart.addAxis(axisY, Qt.AlignLeft)
        series.attachAxis(axisY)
        
        self.trend_chart_view.setChart(chart)
    
    def load_character_stats(self, book_id):
        """加载人物统计"""
        if not self.stats or not book_id:
            return
        
        stats = self.stats.get_character_stats(book_id)
        
        # 显示统计信息
        text = f"总人物数：{stats['total_characters']}\n\n"
        text += "性别分布：\n"
        for gender, count in stats['by_gender'].items():
            if gender:
                text += f"  {gender}: {count}人\n"
        
        text += "\n角色分布：\n"
        for role, count in stats['by_role'].items():
            if role:
                text += f"  {role}: {count}人\n"
        
        self.character_stats.setText(text)
        
        # 填充表格
        self.character_table.setRowCount(len(stats['characters']))
        for i, char in enumerate(stats['characters']):
            self.character_table.setItem(i, 0, QTableWidgetItem(char['name']))
            self.character_table.setItem(i, 1, QTableWidgetItem(char['role']))
            self.character_table.setItem(i, 2, QTableWidgetItem(char['gender']))
    
    def refresh_trend(self):
        """刷新趋势图"""
        if self.current_book_id and self.stats:
            stats = self.stats.get_book_stats(self.current_book_id)
            self.update_trend_chart(stats)
    
    def refresh_heatmap(self):
        """刷新热力图"""
        if not self.current_book_id or not self.stats:
            return
        
        year = self.heatmap_year.value()
        heatmap = self.stats.get_writing_heatmap(self.current_book_id, year)
        
        # 生成ASCII热力图
        output = f"📅 {year}年写作热力图\n\n"
        output += "     "
        for w in range(7):
            output += f" {['一','二','三','四','五','六','日'][w]} "
        output += "\n"
        
        max_words = 0
        for week_data in heatmap.values():
            if week_data:
                max_words = max(max_words, max(week_data.values()))
        
        for week in range(1, 54):
            if week in heatmap:
                output += f"{week:3}周 "
                for day in range(7):
                    words = heatmap[week].get(day, 0)
                    if words == 0:
                        output += " . "
                    else:
                        # 根据字数多少使用不同颜色深浅
                        intensity = min(8, int(words / max_words * 8) + 1)
                        symbols = ["○", "◔", "◑", "◕", "●", "█", "▓", "▒", "░"]
                        output += f" {symbols[intensity]} "
                output += "\n"
        
        self.heatmap_view.setText(output)