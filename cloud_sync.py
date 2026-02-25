"""
云同步模块 - 支持多种云存储服务
"""
import os
import shutil
import json
import hashlib
import time
from datetime import datetime
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QProgressBar, QMessageBox, QLineEdit, QComboBox, QFormLayout, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox, QGroupBox

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import zipfile

class CloudSync(QObject):
    """云同步主类"""
    
    # 信号
    sync_started = pyqtSignal(str)
    sync_progress = pyqtSignal(str, int)
    sync_completed = pyqtSignal(str)
    sync_error = pyqtSignal(str)
    file_changed = pyqtSignal(str)
    
    def __init__(self, sync_folder="data", backup_folder="data/backups"):
        super().__init__()
        self.sync_folder = sync_folder
        self.backup_folder = backup_folder
        self.sync_enabled = False
        self.sync_interval = 300  # 5分钟
        self.cloud_type = "local"  # local, dropbox, onedrive, webdav
        self.cloud_config = {}
        self.observer = None
        self.load_config()
        
        # 创建必要的文件夹
        os.makedirs(backup_folder, exist_ok=True)
    
    def load_config(self):
        """加载配置"""
        config_file = "data/config.json"
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.sync_enabled = config.get('sync_enabled', False)
                    self.cloud_type = config.get('cloud_type', 'local')
                    self.cloud_config = config.get('cloud_config', {})
                    self.sync_interval = config.get('sync_interval', 300)
        except Exception as e:
            print(f"加载同步配置失败：{e}")
    
    def save_config(self):
        """保存配置"""
        config_file = "data/config.json"
        try:
            config = {}
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            config['sync_enabled'] = self.sync_enabled
            config['cloud_type'] = self.cloud_type
            config['cloud_config'] = self.cloud_config
            config['sync_interval'] = self.sync_interval
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            self.sync_error.emit(f"保存配置失败：{e}")
            return False
    
    def start_sync(self):
        """启动同步"""
        if not self.sync_enabled:
            return
        
        self.sync_started.emit("开始同步...")
        
        if self.cloud_type == "local":
            self.sync_local()
        elif self.cloud_type == "dropbox":
            self.sync_dropbox()
        elif self.cloud_type == "onedrive":
            self.sync_onedrive()
        
        # 启动文件监控
        self.start_file_watching()
    
    def stop_sync(self):
        """停止同步"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
    
    def start_file_watching(self):
        """启动文件监控"""
        class ChangeHandler(FileSystemEventHandler):
            def __init__(self, callback):
                self.callback = callback
            
            def on_modified(self, event):
                if not event.is_directory:
                    self.callback(event.src_path)
            
            def on_created(self, event):
                if not event.is_directory:
                    self.callback(event.src_path)
        
        self.observer = Observer()
        handler = ChangeHandler(self.on_file_changed)
        self.observer.schedule(handler, self.sync_folder, recursive=True)
        self.observer.start()
    
    def on_file_changed(self, file_path):
        """文件变化回调"""
        self.file_changed.emit(file_path)
        # 延迟同步，避免频繁触发
        QTimer.singleShot(5000, lambda: self.sync_file(file_path))
    
    def sync_file(self, file_path):
        """同步单个文件"""
        if not self.sync_enabled:
            return
        
        rel_path = os.path.relpath(file_path, self.sync_folder)
        self.sync_progress.emit(f"同步文件：{rel_path}", 0)
        
        # 创建备份
        self.create_backup(file_path)
        
        # 根据云类型同步
        if self.cloud_type == "local":
            self.sync_file_local(file_path, rel_path)
    
    def sync_file_local(self, file_path, rel_path):
        """本地同步（复制到备份文件夹）"""
        try:
            backup_path = os.path.join(self.backup_folder, "sync", rel_path)
            os.makedirs(os.path.dirname(backup_path), exist_ok=True)
            shutil.copy2(file_path, backup_path)
            self.sync_progress.emit(f"已同步：{rel_path}", 100)
        except Exception as e:
            self.sync_error.emit(f"同步失败：{e}")
    
    def sync_local(self):
        """本地同步"""
        try:
            # 创建同步文件夹
            sync_path = os.path.join(self.backup_folder, "sync")
            os.makedirs(sync_path, exist_ok=True)
            
            # 复制所有文件
            total_files = 0
            for root, dirs, files in os.walk(self.sync_folder):
                for file in files:
                    if file.endswith(('.db', '.txt', '.json')):
                        total_files += 1
            
            copied = 0
            for root, dirs, files in os.walk(self.sync_folder):
                for file in files:
                    if file.endswith(('.db', '.txt', '.json')):
                        src = os.path.join(root, file)
                        rel = os.path.relpath(src, self.sync_folder)
                        dst = os.path.join(sync_path, rel)
                        
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        shutil.copy2(src, dst)
                        
                        copied += 1
                        progress = int(copied / total_files * 100)
                        self.sync_progress.emit(f"同步中：{rel}", progress)
            
            self.sync_completed.emit(f"同步完成，共{copied}个文件")
        
        except Exception as e:
            self.sync_error.emit(f"同步失败：{e}")
    
    def sync_dropbox(self):
        """Dropbox同步（需要安装dropbox库）"""
        try:
            import dropbox
            
            # 获取配置
            access_token = self.cloud_config.get('dropbox_token')
            if not access_token:
                self.sync_error.emit("未配置Dropbox令牌")
                return
            
            dbx = dropbox.Dropbox(access_token)
            
            # 上传文件
            for root, dirs, files in os.walk(self.sync_folder):
                for file in files:
                    if file.endswith(('.db', '.txt', '.json')):
                        local_path = os.path.join(root, file)
                        rel_path = os.path.relpath(local_path, self.sync_folder)
                        dropbox_path = f"/{rel_path.replace(os.sep, '/')}"
                        
                        with open(local_path, 'rb') as f:
                            dbx.files_upload(f.read(), dropbox_path, mode=dropbox.files.WriteMode.overwrite)
                        
                        self.sync_progress.emit(f"上传：{rel_path}", 0)
            
            self.sync_completed.emit("Dropbox同步完成")
        
        except ImportError:
            self.sync_error.emit("请安装dropbox库：pip install dropbox")
        except Exception as e:
            self.sync_error.emit(f"Dropbox同步失败：{e}")
    
    def create_backup(self, file_path):
        """创建文件备份"""
        try:
            # 生成备份文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name = os.path.basename(file_path)
            backup_name = f"{file_name}.{timestamp}.bak"
            backup_path = os.path.join(self.backup_folder, backup_name)
            
            # 复制文件
            shutil.copy2(file_path, backup_path)
            
            # 清理旧备份（保留最近30个）
            self.cleanup_old_backups(file_name, keep=30)
            
        except Exception as e:
            print(f"创建备份失败：{e}")
    
    def cleanup_old_backups(self, file_name, keep=30):
        """清理旧备份"""
        try:
            backups = []
            for f in os.listdir(self.backup_folder):
                if f.startswith(file_name) and f.endswith('.bak'):
                    backup_path = os.path.join(self.backup_folder, f)
                    backups.append((os.path.getmtime(backup_path), backup_path))
            
            # 按时间排序
            backups.sort(reverse=True)
            
            # 删除多余的
            for i, (_, path) in enumerate(backups):
                if i >= keep:
                    os.remove(path)
        
        except Exception as e:
            print(f"清理备份失败：{e}")

class CloudSyncDialog(QDialog):
    """云同步配置对话框"""
    
    def __init__(self, parent=None, sync_manager=None):
        super().__init__(parent)
        self.sync = sync_manager or CloudSync()
        self.setWindowTitle("云同步设置")
        self.setModal(True)
        self.resize(500, 400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 启用同步
        self.enable_check = QCheckBox("启用云同步")
        self.enable_check.setChecked(self.sync.sync_enabled)
        layout.addWidget(self.enable_check)
        
        # 云服务类型
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("云服务类型："))
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["本地备份", "Dropbox", "OneDrive", "WebDAV"])
        type_map = {"本地备份": "local", "Dropbox": "dropbox", "OneDrive": "onedrive", "WebDAV": "webdav"}
        current_index = list(type_map.values()).index(self.sync.cloud_type)
        self.type_combo.setCurrentIndex(current_index)
        type_layout.addWidget(self.type_combo)
        type_layout.addStretch()
        layout.addLayout(type_layout)
        
        # 同步间隔
        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("同步间隔（分钟）："))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 60)
        self.interval_spin.setValue(self.sync.sync_interval // 60)
        interval_layout.addWidget(self.interval_spin)
        interval_layout.addStretch()
        layout.addLayout(interval_layout)
        
        # 选项卡：不同云服务的配置
        self.tab_widget = QTabWidget()
        
        # 本地配置
        local_tab = QWidget()
        local_layout = QVBoxLayout(local_tab)
        local_layout.addWidget(QLabel("本地备份路径："))
        self.local_path = QLineEdit()
        self.local_path.setText(self.sync.backup_folder)
        local_layout.addWidget(self.local_path)
        local_layout.addStretch()
        self.tab_widget.addTab(local_tab, "本地")
        
        # Dropbox配置
        dropbox_tab = QWidget()
        dropbox_layout = QFormLayout(dropbox_tab)
        
        self.dropbox_token = QLineEdit()
        self.dropbox_token.setText(self.sync.cloud_config.get('dropbox_token', ''))
        self.dropbox_token.setEchoMode(QLineEdit.Password)
        dropbox_layout.addRow("访问令牌：", self.dropbox_token)
        
        dropbox_layout.addRow(QLabel("获取令牌：https://www.dropbox.com/developers/apps"))
        self.tab_widget.addTab(dropbox_tab, "Dropbox")
        
        # OneDrive配置
        onedrive_tab = QWidget()
        onedrive_layout = QFormLayout(onedrive_tab)
        
        self.onedrive_client = QLineEdit()
        self.onedrive_client.setText(self.sync.cloud_config.get('onedrive_client', ''))
        onedrive_layout.addRow("客户端ID：", self.onedrive_client)
        
        self.onedrive_secret = QLineEdit()
        self.onedrive_secret.setEchoMode(QLineEdit.Password)
        self.onedrive_secret.setText(self.sync.cloud_config.get('onedrive_secret', ''))
        onedrive_layout.addRow("客户端密钥：", self.onedrive_secret)
        
        self.tab_widget.addTab(onedrive_tab, "OneDrive")
        
        layout.addWidget(self.tab_widget)
        
        # 状态显示
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(100)
        self.status_text.setText("就绪")
        layout.addWidget(QLabel("同步状态："))
        layout.addWidget(self.status_text)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.sync_now_btn = QPushButton("立即同步")
        self.sync_now_btn.clicked.connect(self.sync_now)
        btn_layout.addWidget(self.sync_now_btn)
        
        save_btn = QPushButton("保存设置")
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        
        # 连接信号
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        self.sync.sync_progress.connect(self.on_sync_progress)
        self.sync.sync_completed.connect(self.on_sync_completed)
        self.sync.sync_error.connect(self.on_sync_error)
    
    def on_type_changed(self, text):
        """切换云服务类型"""
        self.tab_widget.setCurrentIndex(self.type_combo.currentIndex())
    
    def save_settings(self):
        """保存设置"""
        self.sync.sync_enabled = self.enable_check.isChecked()
        self.sync.sync_interval = self.interval_spin.value() * 60
        
        type_map = {"本地备份": "local", "Dropbox": "dropbox", "OneDrive": "onedrive", "WebDAV": "webdav"}
        self.sync.cloud_type = type_map[self.type_combo.currentText()]
        
        # 保存各云服务的配置
        config = {}
        if self.sync.cloud_type == "dropbox":
            config['dropbox_token'] = self.dropbox_token.text().strip()
        elif self.sync.cloud_type == "onedrive":
            config['onedrive_client'] = self.onedrive_client.text().strip()
            config['onedrive_secret'] = self.onedrive_secret.text().strip()
        
        self.sync.cloud_config = config
        
        if self.sync.save_config():
            QMessageBox.information(self, "成功", "设置已保存")
            
            if self.sync.sync_enabled:
                self.sync.start_sync()
            else:
                self.sync.stop_sync()
            
            self.accept()
    
    def sync_now(self):
        """立即同步"""
        self.status_text.append("开始手动同步...")
        self.sync.start_sync()
    
    def on_sync_progress(self, message, progress):
        """同步进度更新"""
        self.status_text.append(f"📊 {message}")
    
    def on_sync_completed(self, message):
        """同步完成"""
        self.status_text.append(f"✅ {message}")
    
    def on_sync_error(self, message):
        """同步错误"""
        self.status_text.append(f"❌ {message}")