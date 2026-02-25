"""
梦想家写作 - 主程序入口
"""
import sys
from PyQt5.QtWidgets import QApplication
from ui_main import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("梦想家写作")
    app.setApplicationVersion("2.0")
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()