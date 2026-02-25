"""
版本历史模块 - 记录每次修改，支持回滚
"""
import os
import json
import hashlib
import difflib
from datetime import datetime
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton, QComboBox, QTextEdit, QProgressBar, QMessageBox, QLineEdit, QSlider, QTableWidget, QListWidget, QTreeWidget, QCheckBox, QGroupBox, QFileDialog, QInputDialog

import shutil

class VersionControl(QObject):
    """版本控制主类"""
    
    version_created = pyqtSignal(dict)
    version_restored = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, data_folder="data/versions"):
        super().__init__()
        self.data_folder = data_folder
        self.versions_file = os.path.join(data_folder, "versions.json")
        self.versions = []
        self.max_versions_per_file = 50  # 每个文件最多保留50个版本
        self.load_versions()
        
        # 创建版本文件夹
        os.makedirs(data_folder, exist_ok=True)
    
    def load_versions(self):
        """加载版本记录"""
        try:
            if os.path.exists(self.versions_file):
                with open(self.versions_file, 'r', encoding='utf-8') as f:
                    self.versions = json.load(f)
        except Exception as e:
            print(f"加载版本记录失败：{e}")
            self.versions = []
    
    def save_versions(self):
        """保存版本记录"""
        try:
            with open(self.versions_file, 'w', encoding='utf-8') as f:
                json.dump(self.versions, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.error_occurred.emit(f"保存版本记录失败：{e}")
    
    def create_version(self, file_path, content, metadata=None):
        """
        创建新版本
        :param file_path: 文件路径
        :param content: 文件内容
        :param metadata: 元数据（如作者、备注等）
        """
        try:
            # 计算文件哈希
            file_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
            
            # 检查是否与最新版本相同
            versions = self.get_versions(file_path)
            if versions and versions[0]['hash'] == file_hash:
                return None  # 内容无变化，不创建版本
            
            # 生成版本信息
            version_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            version_info = {
                'id': version_id,
                'file_path': file_path,
                'file_name': os.path.basename(file_path),
                'hash': file_hash,
                'timestamp': datetime.now().isoformat(),
                'size': len(content),
                'metadata': metadata or {}
            }
            
            # 保存版本文件
            version_file = os.path.join(self.data_folder, f"{version_id}.txt")
            with open(version_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 添加到版本列表
            self.versions.append(version_info)
            
            # 清理旧版本
            self.cleanup_old_versions(file_path)
            
            # 保存版本记录
            self.save_versions()
            
            self.version_created.emit(version_info)
            return version_info
            
        except Exception as e:
            self.error_occurred.emit(f"创建版本失败：{e}")
            return None
    
    def get_versions(self, file_path):
        """获取文件的所有版本"""
        file_versions = [v for v in self.versions if v['file_path'] == file_path]
        return sorted(file_versions, key=lambda x: x['timestamp'], reverse=True)
    
    def get_version_content(self, version_id):
        """获取特定版本的内容"""
        try:
            version_file = os.path.join(self.data_folder, f"{version_id}.txt")
            if os.path.exists(version_file):
                with open(version_file, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            self.error_occurred.emit(f"读取版本失败：{e}")
        return None
    
    def restore_version(self, version_id):
        """恢复到指定版本"""
        try:
            content = self.get_version_content(version_id)
            if content is not None:
                # 找到版本信息
                version_info = next((v for v in self.versions if v['id'] == version_id), None)
                if version_info:
                    self.version_restored.emit(version_info['file_path'])
                    return content
        except Exception as e:
            self.error_occurred.emit(f"恢复版本失败：{e}")
        return None
    
    def compare_versions(self, version_id1, version_id2):
        """比较两个版本的差异"""
        content1 = self.get_version_content(version_id1) or ""
        content2 = self.get_version_content(version_id2) or ""
        
        # 生成差异
        diff = difflib.unified_diff(
            content1.splitlines(),
            content2.splitlines(),
            fromfile=f'版本{version_id1}',
            tofile=f'版本{version_id2}',
            lineterm=''
        )
        
        return '\n'.join(diff)
    
    def cleanup_old_versions(self, file_path):
        """清理旧版本"""
        versions = self.get_versions(file_path)
        if len(versions) > self.max_versions_per_file:
            # 删除多余的版本
            to_delete = versions[self.max_versions_per_file:]
            for v in to_delete:
                # 从列表移除
                self.versions.remove(v)
                # 删除文件
                try:
                    version_file = os.path.join(self.data_folder, f"{v['id']}.txt")
                    if os.path.exists(version_file):
                        os.remove(version_file)
                except:
                    pass
    
    def delete_version(self, version_id):
        """删除特定版本"""
        try:
            # 从列表移除
            self.versions = [v for v in self.versions if v['id'] != version_id]
            
            # 删除文件
            version_file = os.path.join(self.data_folder, f"{version_id}.txt")
            if os.path.exists(version_file):
                os.remove(version_file)
            
            self.save_versions()
            return True
        except Exception as e:
            self.error_occurred.emit(f"删除版本失败：{e}")
            return False
    
    def export_versions(self, file_path, output_path):
        """导出所有版本"""
        try:
            versions = self.get_versions(file_path)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"版本历史 - {os.path.basename(file_path)}\n")
                f.write("=" * 50 + "\n\n")
                
                for i, v in enumerate(versions, 1):
                    f.write(f"版本 {i}: {v['id']}\n")
                    f.write(f"时间: {v['timestamp']}\n")
                    f.write(f"大小: {v['size']} 字符\n")
                    if v['metadata']:
                        f.write(f"备注: {v['metadata'].get('note', '')}\n")
                    f.write("-" * 30 + "\n")
                    
                    content = self.get_version_content(v['id'])
                    if content:
                        f.write(content[:500])  # 只显示前500字符
                        if len(content) > 500:
                            f.write("...\n")
                    
                    f.write("\n\n" + "=" * 50 + "\n\n")
            
            return True
        except Exception as e:
            self.error_occurred.emit(f"导出版本失败：{e}")
            return False

class VersionHistoryDialog(QDialog):
    """版本历史对话框"""
    
    def __init__(self, parent=None, version_control=None, file_path=None, current_content=None):
        super().__init__(parent)
        self.vc = version_control or VersionControl()
        self.file_path = file_path
        self.current_content = current_content
        self.setWindowTitle(f"版本历史 - {os.path.basename(file_path) if file_path else '未知'}")
        self.setModal(True)
        self.resize(800, 600)
        self.init_ui()
        self.load_versions()
    
    def init_ui(self):
        layout = QHBoxLayout()
        
        # 左侧版本列表
        left_panel = QWidget()
        left_panel.setFixedWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        left_layout.addWidget(QLabel("版本列表："))
        
        self.version_list = QListWidget()
        self.version_list.itemClicked.connect(self.on_version_selected)
        left_layout.addWidget(self.version_list)
        
        # 版本操作按钮
        btn_layout = QHBoxLayout()
        self.compare_btn = QPushButton("比较")
        self.compare_btn.clicked.connect(self.compare_versions)
        btn_layout.addWidget(self.compare_btn)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.clicked.connect(self.delete_version)
        btn_layout.addWidget(self.delete_btn)
        
        self.export_btn = QPushButton("导出")
        self.export_btn.clicked.connect(self.export_versions)
        btn_layout.addWidget(self.export_btn)
        
        left_layout.addLayout(btn_layout)
        
        # 右侧内容显示
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # 版本信息
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel("当前版本："))
        self.version_info = QLabel("未选择")
        info_layout.addWidget(self.version_info)
        info_layout.addStretch()
        
        self.restore_btn = QPushButton("恢复到该版本")
        self.restore_btn.clicked.connect(self.restore_version)
        self.restore_btn.setEnabled(False)
        info_layout.addWidget(self.restore_btn)
        
        right_layout.addLayout(info_layout)
        
        # 版本内容
        right_layout.addWidget(QLabel("版本内容："))
        self.content_display = QTextEdit()
        self.content_display.setReadOnly(True)
        right_layout.addWidget(self.content_display)
        
        # 差异显示（比较模式）
        self.diff_display = QTextEdit()
        self.diff_display.setReadOnly(True)
        self.diff_display.setVisible(False)
        right_layout.addWidget(self.diff_display)
        
        layout.addWidget(left_panel)
        layout.addWidget(right_panel, 1)
        
        self.setLayout(layout)
    
    def load_versions(self):
        """加载版本列表"""
        self.version_list.clear()
        
        if self.file_path:
            versions = self.vc.get_versions(self.file_path)
            
            for v in versions:
                # 格式化显示
                dt = datetime.fromisoformat(v['timestamp'])
                display_text = f"{dt.strftime('%Y-%m-%d %H:%M:%S')} - {v['size']}字"
                if v['metadata'].get('note'):
                    display_text += f" - {v['metadata']['note']}"
                
                item = QListWidgetItem(display_text)
                item.setData(Qt.UserRole, v)
                self.version_list.addItem(item)
    
    def on_version_selected(self, item):
        """选择版本"""
        version_info = item.data(Qt.UserRole)
        self.current_version = version_info
        
        # 显示版本信息
        dt = datetime.fromisoformat(version_info['timestamp'])
        self.version_info.setText(
            f"ID: {version_info['id']} | 时间: {dt.strftime('%Y-%m-%d %H:%M:%S')} | 字数: {version_info['size']}"
        )
        
        # 加载内容
        content = self.vc.get_version_content(version_info['id'])
        if content:
            self.content_display.setText(content)
        
        self.restore_btn.setEnabled(True)
        self.diff_display.setVisible(False)
        self.content_display.setVisible(True)
    
    def restore_version(self):
        """恢复版本"""
        if hasattr(self, 'current_version'):
            reply = QMessageBox.question(
                self, "确认恢复",
                f"确定要恢复到 {self.current_version['timestamp']} 的版本吗？\n当前未保存的修改可能会丢失。",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                content = self.vc.restore_version(self.current_version['id'])
                if content:
                    # 发送信号给主窗口
                    main_window = self.parent()
                    if hasattr(main_window, 'on_version_restored'):
                        main_window.on_version_restored(self.file_path, content)
                    self.accept()
    
    def compare_versions(self):
        """比较版本"""
        selected_items = self.version_list.selectedItems()
        if len(selected_items) != 2:
            QMessageBox.warning(self, "提示", "请选择两个版本进行比较")
            return
        
        v1 = selected_items[0].data(Qt.UserRole)
        v2 = selected_items[1].data(Qt.UserRole)
        
        diff = self.vc.compare_versions(v1['id'], v2['id'])
        
        # 显示差异
        self.diff_display.setText(diff)
        self.diff_display.setVisible(True)
        self.content_display.setVisible(False)
    
    def delete_version(self):
        """删除版本"""
        if hasattr(self, 'current_version'):
            reply = QMessageBox.question(
                self, "确认删除",
                f"确定要删除 {self.current_version['timestamp']} 的版本吗？",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                if self.vc.delete_version(self.current_version['id']):
                    self.load_versions()
                    self.content_display.clear()
                    self.restore_btn.setEnabled(False)
    
    def export_versions(self):
        """导出所有版本"""
        if not self.file_path:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出版本历史", "版本历史.txt", "文本文件 (*.txt)"
        )
        
        if file_path:
            if self.vc.export_versions(self.file_path, file_path):
                QMessageBox.information(self, "成功", f"版本历史已导出到：{file_path}")