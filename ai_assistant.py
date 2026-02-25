"""
AI辅助模块 - 提供智能写作建议、续写、润色等功能
"""
import os
import json
import requests
# from PyQt5.QtCore import QThread, pyqtSignal, QObject
from PyQt5.QtCore import QThread, pyqtSignal, QObject, Qt
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QPushButton, QComboBox, QTextEdit, 
    QProgressBar, QMessageBox, QLineEdit, QSlider
)
import time

class AIAssistant(QObject):
    """AI助手主类"""
    
    # 信号
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    progress_update = pyqtSignal(str)
    
    def __init__(self, config_file="data/config.json"):
        super().__init__()
        self.config_file = config_file
        self.api_key = None
        self.api_url = None
        self.model = "deepseek-chat"  # 默认模型
        self.temperature = 0.7
        self.max_tokens = 2000
        self.load_config()
    
    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.api_key = config.get('ai_api_key', '')
                    self.api_url = config.get('ai_api_url', 'https://api.deepseek.com/v1/chat/completions')
                    self.model = config.get('ai_model', 'deepseek-chat')
        except Exception as e:
            print(f"加载AI配置失败：{e}")
    
    def save_config(self, api_key, api_url, model):
        """保存配置"""
        try:
            config = {}
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            config['ai_api_key'] = api_key
            config['ai_api_url'] = api_url
            config['ai_model'] = model
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            self.api_key = api_key
            self.api_url = api_url
            self.model = model
            return True
        except Exception as e:
            self.error_occurred.emit(f"保存配置失败：{e}")
            return False
    
    def generate_continuation(self, text, prompt_type="continuation"):
        """生成续写内容"""
        if not self.api_key:
            self.error_occurred.emit("请先配置API密钥")
            return
        
        # 构建提示词
        prompts = {
            "continuation": "请根据以下内容，继续创作下一段，保持风格一致：\n\n",
            "outline": "请为以下内容生成一个详细的大纲：\n\n",
            "character": "请分析以下人物设定，并补充细节：\n\n",
            "dialogue": "请根据场景生成一段生动的对话：\n\n",
            "description": "请为以下场景添加更多细节描写：\n\n"
        }
        
        prompt_text = prompts.get(prompt_type, prompts["continuation"]) + text
        
        # 创建线程处理请求
        self.worker = AIWorker(self.api_key, self.api_url, self.model, 
                              prompt_text, self.temperature, self.max_tokens)
        self.worker.response_ready.connect(self.response_ready)
        self.worker.error_occurred.connect(self.error_occurred)
        self.worker.start()
    
    def polish_text(self, text, style="normal"):
        """润色文本"""
        if not self.api_key:
            self.error_occurred.emit("请先配置API密钥")
            return
        
        style_prompts = {
            "normal": "请对以下文本进行润色，使其更加流畅自然：\n\n",
            "elegant": "请对以下文本进行润色，使其更加优美典雅：\n\n",
            "concise": "请对以下文本进行精简，保留核心内容：\n\n",
            "detailed": "请对以下文本进行扩写，增加细节描写：\n\n"
        }
        
        prompt_text = style_prompts.get(style, style_prompts["normal"]) + text
        
        self.worker = AIWorker(self.api_key, self.api_url, self.model, 
                              prompt_text, self.temperature, self.max_tokens)
        self.worker.response_ready.connect(self.response_ready)
        self.worker.error_occurred.connect(self.error_occurred)
        self.worker.start()
    
    def brainstorm_ideas(self, keywords, count=5):
        """头脑风暴，生成创意"""
        if not self.api_key:
            self.error_occurred.emit("请先配置API密钥")
            return
        
        prompt = f"请围绕以下关键词，生成{count}个创意点子：{', '.join(keywords)}"
        
        self.worker = AIWorker(self.api_key, self.api_url, self.model, 
                              prompt, self.temperature, self.max_tokens)
        self.worker.response_ready.connect(self.response_ready)
        self.worker.error_occurred.connect(self.error_occurred)
        self.worker.start()

class AIWorker(QThread):
    """AI工作线程"""
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, api_key, api_url, model, prompt, temperature, max_tokens):
        super().__init__()
        self.api_key = api_key
        self.api_url = api_url
        self.model = model
        self.prompt = prompt
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def run(self):
        """执行请求"""
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "你是一个专业的写作助手，擅长网文创作。"},
                    {"role": "user", "content": self.prompt}
                ],
                "temperature": self.temperature,
                "max_tokens": self.max_tokens
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                self.response_ready.emit(content)
            else:
                self.error_occurred.emit(f"API请求失败：{response.status_code}")
        
        except Exception as e:
            self.error_occurred.emit(f"AI请求出错：{str(e)}")

class AIDialog(QDialog):
    """AI辅助对话框"""
    
    def __init__(self, parent=None, ai_assistant=None):
        super().__init__(parent)
        self.ai = ai_assistant or AIAssistant()
        self.setWindowTitle("AI写作助手")
        self.setModal(False)
        self.resize(600, 500)
        self.init_ui()
        self.connect_signals()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 工具栏
        toolbar = QHBoxLayout()
        
        self.action_combo = QComboBox()
        self.action_combo.addItems([
            "续写内容", "润色文本", "生成大纲", 
            "人物设定", "场景描写", "对话生成", "头脑风暴"
        ])
        toolbar.addWidget(QLabel("功能："))
        toolbar.addWidget(self.action_combo)
        
        self.style_combo = QComboBox()
        self.style_combo.addItems(["普通润色", "优雅风格", "精简风格", "详细扩写"])
        self.style_combo.setVisible(False)
        toolbar.addWidget(self.style_combo)
        
        toolbar.addStretch()
        
        self.config_btn = QPushButton("⚙️ 配置")
        self.config_btn.clicked.connect(self.show_config)
        toolbar.addWidget(self.config_btn)
        
        layout.addLayout(toolbar)
        
        # 输入区域
        layout.addWidget(QLabel("输入内容："))
        self.input_text = QTextEdit()
        self.input_text.setMaximumHeight(150)
        layout.addWidget(self.input_text)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.generate_btn = QPushButton("✨ 生成")
        self.generate_btn.clicked.connect(self.generate)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        btn_layout.addWidget(self.generate_btn)
        
        self.insert_btn = QPushButton("📝 插入到编辑器")
        self.insert_btn.clicked.connect(self.insert_to_editor)
        self.insert_btn.setEnabled(False)
        btn_layout.addWidget(self.insert_btn)
        
        layout.addLayout(btn_layout)
        
        # 输出区域
        layout.addWidget(QLabel("生成结果："))
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        layout.addWidget(self.output_text)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)
        
        # 连接功能切换
        self.action_combo.currentTextChanged.connect(self.on_action_changed)
    
    def connect_signals(self):
        """连接信号"""
        self.ai.response_ready.connect(self.on_response_ready)
        self.ai.error_occurred.connect(self.on_error)
        self.ai.progress_update.connect(self.on_progress)
    
    def on_action_changed(self, action):
        """功能切换"""
        self.style_combo.setVisible(action == "润色文本")
        self.input_text.clear()
        self.output_text.clear()
    
    def generate(self):
        """生成内容"""
        text = self.input_text.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "警告", "请输入内容")
            return
        
        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 无限进度条
        
        action = self.action_combo.currentText()
        
        if action == "续写内容":
            self.ai.generate_continuation(text, "continuation")
        elif action == "润色文本":
            style_map = {
                "普通润色": "normal",
                "优雅风格": "elegant",
                "精简风格": "concise",
                "详细扩写": "detailed"
            }
            style = style_map.get(self.style_combo.currentText(), "normal")
            self.ai.polish_text(text, style)
        elif action == "生成大纲":
            self.ai.generate_continuation(text, "outline")
        elif action == "人物设定":
            self.ai.generate_continuation(text, "character")
        elif action == "场景描写":
            self.ai.generate_continuation(text, "description")
        elif action == "对话生成":
            self.ai.generate_continuation(text, "dialogue")
        elif action == "头脑风暴":
            keywords = text.split()
            self.ai.brainstorm_ideas(keywords)
    
    def on_response_ready(self, response):
        """接收AI响应"""
        self.progress_bar.setVisible(False)
        self.generate_btn.setEnabled(True)
        self.output_text.setText(response)
        self.insert_btn.setEnabled(True)
    
    def on_error(self, error):
        """处理错误"""
        self.progress_bar.setVisible(False)
        self.generate_btn.setEnabled(True)
        QMessageBox.critical(self, "错误", error)
    
    def on_progress(self, message):
        """进度更新"""
        self.progress_bar.setFormat(message)
    
    def insert_to_editor(self):
        """插入结果到编辑器"""
        main_window = self.parent()
        if hasattr(main_window, 'editor'):
            main_window.editor.insertPlainText(self.output_text.toPlainText())
            self.close()
    
    def show_config(self):
        """显示配置对话框"""
        dialog = AIConfigDialog(self, self.ai)
        dialog.exec_()

class AIConfigDialog(QDialog):
    """AI配置对话框"""
    
    def __init__(self, parent=None, ai_assistant=None):
        super().__init__(parent)
        self.ai = ai_assistant
        self.setWindowTitle("AI配置")
        self.setModal(True)
        self.resize(500, 300)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 说明文字
        info_label = QLabel(
            "请配置AI API信息。支持OpenAI兼容的API（如DeepSeek、智谱等）\n"
            "获取API密钥：https://platform.deepseek.com/ 或 https://openai.com/"
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #666; padding: 10px; background-color: #f5f5f5;")
        layout.addWidget(info_label)
        
        # 表单
        form_layout = QFormLayout()
        
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setText(self.ai.api_key or "")
        self.api_key_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow("API密钥：", self.api_key_edit)
        
        self.api_url_edit = QLineEdit()
        self.api_url_edit.setText(self.ai.api_url or "https://api.deepseek.com/v1/chat/completions")
        form_layout.addRow("API地址：", self.api_url_edit)
        
        self.model_edit = QLineEdit()
        self.model_edit.setText(self.ai.model or "deepseek-chat")
        form_layout.addRow("模型名称：", self.model_edit)
        
        # 温度滑块
        temp_layout = QHBoxLayout()
        self.temperature_slider = QSlider(Qt.Horizontal)
        self.temperature_slider.setRange(0, 100)
        self.temperature_slider.setValue(int(self.ai.temperature * 100))
        self.temperature_label = QLabel(f"{self.ai.temperature:.1f}")
        self.temperature_slider.valueChanged.connect(
            lambda v: self.temperature_label.setText(f"{v/100:.1f}")
        )
        temp_layout.addWidget(self.temperature_slider)
        temp_layout.addWidget(self.temperature_label)
        form_layout.addRow("创意温度：", temp_layout)
        
        layout.addLayout(form_layout)
        
        # 测试按钮
        test_btn = QPushButton("测试连接")
        test_btn.clicked.connect(self.test_connection)
        layout.addWidget(test_btn)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_config)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def save_config(self):
        """保存配置"""
        api_key = self.api_key_edit.text().strip()
        api_url = self.api_url_edit.text().strip()
        model = self.model_edit.text().strip()
        
        if not api_key:
            QMessageBox.warning(self, "警告", "请输入API密钥")
            return
        
        self.ai.temperature = self.temperature_slider.value() / 100
        
        if self.ai.save_config(api_key, api_url, model):
            QMessageBox.information(self, "成功", "配置已保存")
            self.accept()
    
    def test_connection(self):
        """测试连接"""
        api_key = self.api_key_edit.text().strip()
        api_url = self.api_url_edit.text().strip()
        model = self.model_edit.text().strip()
        
        if not api_key:
            QMessageBox.warning(self, "警告", "请输入API密钥")
            return
        
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": "Hello"}
                ],
                "max_tokens": 10
            }
            
            response = requests.post(api_url, headers=headers, json=data, timeout=10)
            
            if response.status_code == 200:
                QMessageBox.information(self, "成功", "连接成功！API工作正常。")
            else:
                QMessageBox.warning(self, "失败", f"连接失败：{response.status_code}\n{response.text}")
        
        except Exception as e:
            QMessageBox.critical(self, "错误", f"连接出错：{str(e)}")