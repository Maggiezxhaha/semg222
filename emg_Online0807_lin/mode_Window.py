from PyQt5 import QtCore,QtWidgets,QtGui
from PyQt5.QtWidgets import QMainWindow, QApplication, QGraphicsScene, QGraphicsPixmapItem,QPushButton
from PyQt5.QtGui import QImage, QPixmap

import os,sys
import pyqtgraph as pg
import threading
import array
import numpy as np
# import read_data  
import threading
from socket import *
import struct
from picture import child
# from Windows import mymain_window
# from Ui_Main_Window import Ui_Specific_Window

from read_data import *
from global_variable import GlobalVariation
from History_Window import History_window
# from mode_Window import Ui_mode_window
from Specific_Window import Specific_window

from Ui_mode_Window import Ui_mode_window


class mode_window(QtWidgets.QMainWindow, QPushButton, QtCore.QTimer):
    #生成测试模式的界面
    def __init__(self):
        QtWidgets.QMainWindow.__init__(self)
        self.ui = Ui_mode_window()
        self.ui.setupUi(self)
        self._apply_cute_style()
        self.ui.pushButton_3.hide()
        self.gv = GlobalVariation()
        self.Read_Data_thread = Read_Data(self.gv)
        self.specific = Specific_window(self.gv)
        self.history = History_window(self.gv)
        self.set_button()
        # self.specific.show()
        self.show()

    #按键功能
    def set_button(self):
        self.ui.pushButton.clicked.connect(self.specific.show)
        self.ui.pushButton_2.clicked.connect(self.history.show)
        self.ui.pushButton_4.clicked.connect(self.exit)

    # 退出系统
    def exit(self):
        self.Read_Data_thread.stop_flag = True
        os.system('%s%s' % ("taskkill /F /IM ", "FetchGForceData64d.exe"))
        # self.timer_stop()
        self.close()  # 关闭训练页面
        sys.exit()
        # self.init_button()
        # self.gv = gv
#         self.demo = child()

    def _apply_cute_style(self):
        self.setStyleSheet(
            "QMainWindow {background:#fff7fb;}"
            "QGroupBox {background:#ffffff; border:1px solid #ffd6e7; border-radius: 12px;}"
            "QPushButton {background:#ffb7d5; border-radius:10px; padding:10px; font-size:18px;}"
            "QPushButton:hover {background:#ffa2c5;}"
            "QLabel {color:#6c4a70; font-size:22px;}"
        )


