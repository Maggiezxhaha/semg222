# coding:utf-8
from PyQt5 import QtGui,QtWidgets,QtCore
import sys
move_step=40
scale_step=15
x_label=700
y_label=500
x_len = 50
y_len = 50

import os
project_path = os.path.dirname(__file__)

class child(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("实时控制") # 设置窗口标题
        self.resize(1600,1200) # 规定窗口大小
        self.main_widget = QtWidgets.QWidget() # 创建一个widget部件
        self.label = QtWidgets.QLabel(self.main_widget) # 创建一个文本标签部件用于显示小人
        self.label.setGeometry(x_label,y_label,50,50) # 设置小人位置
        self.png = QtGui.QPixmap()  # 创建一个绘图类
        self.png.load(r"C:\Users\NMC_gaoge\Desktop\aoyi_Project\demo_photo\red.jpg")  # 从png中加载一个图片
        self.label.setPixmap(self.png)  # 设置文本标签的图形
        self.label.setScaledContents(True) # 图片随文本部件的大小变动

        self.setCentralWidget(self.main_widget)
    # start
    def move_1(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.png = QtGui.QPixmap()  # 创建一个绘图类
        self.png.load(r"C:\Users\NMC_gaoge\Desktop\aoyi_Project\demo_photo\red.jpg")  # 从png中加载一个图片
        self.label.setPixmap(self.png)  # 设置文本标签的图形
        self.label.setScaledContents(True)  # 图片随文本部件的大小变动
    # stop
    def move_2(self):
        global move_step, scale_step, x_label, y_label, x_len, y_len
        self.png = QtGui.QPixmap()  # 创建一个绘图类
        self.png.load(r"C:\Users\NMC_gaoge\Desktop\aoyi_Project\demo_photo\white.jpg")  # 从png中加载一个图片
        self.label.setPixmap(self.png)  # 设置文本标签的图形
        self.label.setScaledContents(True)  # 图片随文本部件的大小变动
    # next
    def move_3(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.png = QtGui.QPixmap()  # 创建一个绘图类
        self.png.load(r"C:\NMC_LAB\aoyi\aoyiProject1.3\demo_photo\bule.jpg")  # 从png中加载一个图片
        self.label.setPixmap(self.png)  # 设置文本标签的图形
        self.label.setScaledContents(True)  # 图片随文本部件的大小变动
    # pervious
    def move_4(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.png = QtGui.QPixmap()  # 创建一个绘图类
        self.png.load(r"C:\NMC_LAB\aoyi\aoyiProject1.3\demo_photo\yellow.jpg")  # 从png中加载一个图片
        self.label.setPixmap(self.png)  # 设置文本标签的图形
        self.label.setScaledContents(True)  # 图片随文本部件的大小变动
    # fangda
    def move_5(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        x_len+=scale_step
        y_len+=scale_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 
    # suoxiao
    def move_6(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        x_len-=scale_step
        y_len-=scale_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 
    # up
    def move_7(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        y_label-=move_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 
    # down
    def move_8(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        y_label+=move_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 
    # left
    def move_9(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        x_label-=move_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 
    # right
    def move_10(self):
        global move_step,scale_step,x_label,y_label,x_len,y_len
        self.anim = QtCore.QPropertyAnimation(self.label,b'geometry') # 设置动画的对象及其属性
        self.anim.setDuration(50) # 设置动画间隔时间
        self.anim.setStartValue(QtCore.QRect(x_label,y_label,x_len,y_len)) # 设置动画对象的起始属性
        x_label+=move_step
        self.anim.setEndValue(QtCore.QRect(x_label, y_label, x_len, y_len)) # 设置动画对象的结束属性
        self.anim.start() # 启动动画 


# import sys
# from PyQt5 import QtWidgets, QtCore, QtGui
# from PyQt5.QtGui import *
# from PyQt5.QtWidgets import *
# from PyQt5.QtCore import *
# class picture(QWidget):
    # def __init__(self):
        # super(picture, self).__init__()

        # self.resize(600, 400)
        # self.setWindowTitle("label显示图片")

        # self.label = QLabel(self)
        # self.label.setText("   显示图片")
        # self.label.setFixedSize(300, 200)
        # self.label.move(160, 160)

        # self.label.setStyleSheet("QLabel{background:white;}"
                                 # "QLabel{color:rgb(300,300,300,120);font-size:10px;font-weight:bold;font-family:宋体;}"
                                 # )

        # btn = QPushButton(self)
        # btn.setText("打开图片")
        # btn.move(10, 30)
        # btn.clicked.connect(self.openimage)
    # def openimage(self):
        # imgName, imgType = QFileDialog.getOpenFileName(self, "打开图片", "", "F:\桌面和文档\Desktop\实验室工作\科技部项目\support mouse control\cjml.jpg;;*.png;;All Files(*)")
        # jpg = QtGui.QPixmap(imgName).scaled(self.label.width(), self.label.height())
        # self.label.setPixmap(jpg)


# if __name__ == "__main__":
#     app = QtWidgets.QApplication(sys.argv)
#     ch = child()
#     ch.show()
#
#     sys.exit(app.exec_())
        