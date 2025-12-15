from PyQt5 import QtCore,QtWidgets,QtGui
from PyQt5.QtWidgets import QMainWindow, QApplication, QGraphicsScene, QGraphicsPixmapItem,QPushButton
from PyQt5.QtGui import QImage, QPixmap

import torch
import os,sys
import pyqtgraph as pg
import threading
import array
import numpy as np
import threading
from socket import *
import ResNet
import file_operation

import struct
from picture import child
# from Windows import mymain_window
import Ui_Main_Window
from Ui_History_Window import Ui_history_window
import read_data  


class History_window(QtWidgets.QMainWindow, QPushButton, QtCore.QTimer):
    #生成测试模式的界面
    def __init__(self, gv):
        QtWidgets.QMainWindow.__init__(self)
        self.ui = Ui_history_window()
        self.ui.setupUi(self)
        self.gv = gv
        self.Read_Data_thread = read_data.Read_Data(self.gv)
        self.subject_name = self.ui.lineEdit_name.text()

        self._apply_cute_style()

        self.refresh_saved_models()

        self.set_button()
        self.show_waveform()
        self.timer = QtCore.QTimer()
        self.test_set_button()
        self.show_ceshitext()
        self.timer1 = QtCore.QTimer()


 

    def set_button(self):
        self.ui.pushButton_1.clicked.connect(self.start)
        self.ui.pushButton_2.clicked.connect(self.connect)

        self.ui.pushButton_4.clicked.connect(self.load_model)
        self.ui.pushButton_refresh_models.clicked.connect(self.refresh_saved_models)
        self.ui.pushButton_exit.clicked.connect(self.stop)

        
    
    # 开始读数据
    def start(self):
        print('connect...')
        # os.system('%s ' %('connect...'))
        # global subject_name
        print("subject_name:", self.subject_name)
        self.ui.textBrowser.append("subject_name: "+self.subject_name)
        
        self.Read_Data_thread.stop_flag = False
        self.timer.timeout.connect(self.set_plotdata)
        self.timer.start(10)        
        self.t = threading.Thread(target = self.Read_Data_thread.read_data)
        self.t.start()
        # 连接标志
        if len(self.gv.emg_rawdata[0]) == 1 and self.Read_Data_thread.read_data.connect_flag == 0:
            # print('connect successful!')
            self.ui.textBrowser.append('connect successful!')
        self.t_update = threading.Thread(target = self.Update(self.gv.correct_rate))
        self.t_update.start()
        print("timer_start")
        self.ui.textBrowser.append("timer_start")

        # print("name_update:",self.gv.subject_name)    
    
    # 停止读数据
    def stop(self):
        self.Read_Data_thread.stop_flag = True
        # os.system('%s%s' % ("taskkill /F /IM ", "FetchGForceData64d.exe"))
        # self.timer_stop()
        self.timer.stop()
        self.close()  # 关闭训练页面
        # sys.exit()

    # 开始连接外设
    def connect(self):
        print('connect robot...')
        self.ui.textBrowser.append('connect robot...')
    
        self.gv.ex_IP = self.ui.lineEdit_ip.text()
        self.Read_Data_thread.stop_flag = False
        self.t = threading.Thread(target=self.Read_Data_thread.read_data)
        self.t.start()

    # 界面参数更新
    def Update(self,temp_rate):
        # global subject_name, target_gesture, ex_IP
        if self.gv.cs_flag == 1:
            self.gv.target_gesture = self.ui.comboBox_Gesture.currentText()
            # self.ui.lineEdit.setText(str(temp_rate)) 
    # print("self.subject_name", subject_name )
        # return self.subject_name

    # #加载特定用户模型
    # def load1(self):
    #     print("加载用户1模型")
    #     self.ui.textBrowser.append("加载用户1模型")
    #     clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
    #     # 加载模型
    #     is_exist_subject = self.gv.subjects_list.count(self.gv.model_type)  # 判断模型是否为存在
    #     if is_exist_subject:
    #         clf1.load_state_dict(torch.load('./pretrained_models/{}_model.pkl'.format(self.gv.model_type)))
    #     self.gv.model = clf1
    #     print("model:", self.gv.model)

    # #加载特定用户模型
    # def load2(self):
    #     print("加载用户2模型")
    #     self.ui.textBrowser.append("加载用户2模型")
    #     clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
    #     # 加载模型
    #     is_exist_subject = self.gv.subjects_list.count(self.gv.model_type)  # 判断模型是否为存在
    #     if is_exist_subject:
    #         clf1.load_state_dict(torch.load('./pretrained_models/{}_model.pkl'.format(self.gv.model_type)))
    #     self.gv.model = clf1
    #     print("model:", self.gv.model)

    # #加载特定用户模型
    # def load3(self):
    #     print("加载用户3模型")
    #     self.ui.textBrowser.append("加载用户3模型")
    #     clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
    #     # 加载模型
    #     is_exist_subject = self.gv.subjects_list.count(self.gv.model_type)  # 判断模型是否为存在
    #     if is_exist_subject:
    #         clf1.load_state_dict(torch.load('./pretrained_models/{}_model.pkl'.format(self.gv.model_type)))
    #     self.gv.model = clf1
    #     print("model:", self.gv.model)

    #选择特定用户模型
    def selection_model(self):
        if self.ui.comboBox_model_2.currentText() == "用户1模型":
            print("选择用户1模型")
            self.ui.textBrowser.append("选择用户1模型")
            # clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
        elif self.ui.comboBox_model_2.currentText() == "用户2模型":
            print("选择用户2模型")
            self.ui.textBrowser.append("选择多源域域适应模型")
            # clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
        elif self.ui.comboBox_model_2.currentText() == "用户3模型":
            print("选择用户3模型")
            self.ui.textBrowser.append("选择用户3模型")
        elif self.ui.comboBox_model_2.currentText() == "用户4模型":
            print("选择用户4模型")
            self.ui.textBrowser.append("选择用户4模型")
        elif self.ui.comboBox_model_2.currentText() == "用户5模型":
            print("选择用户5模型")
            self.ui.textBrowser.append("选择用户5模型")
        else:
            print("选择其他用户模型")
            self.ui.textBrowser.append("选择其他用户模型")
            # clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True)
        # self.gv.model = clf1
        # print("model:", self.gv.model)
        # self.ui.textBrowser.append("model:", self.gv.model)


    def load_model(self):
        selected = self.ui.comboBox_model_2.currentText()
        if not selected or selected == '暂无可用模型':
            self.ui.textBrowser.append('请先选择一个可用的模型文件')
            return
        model_path = os.path.join(file_operation.MODEL_ROOT, selected)
        if not os.path.exists(model_path):
            self.ui.textBrowser.append('未找到模型文件：' + selected)
            return
        self.gv.model = torch.load(model_path, map_location=torch.device('cpu'))
        try:
            self.gv.model_type = selected.split('_')[1]
        except IndexError:
            self.gv.model_type = 'LDA'
        self.ui.textBrowser.append('已加载模型：' + selected)

    def refresh_saved_models(self):
        self.ui.comboBox_model_2.clear()
        models = file_operation.list_models(self.ui.lineEdit_name.text())
        if not models:
            self.ui.comboBox_model_2.addItem('暂无可用模型')
        else:
            self.ui.comboBox_model_2.addItems(models)

    def _apply_cute_style(self):
        palette_color = "#f5fbff"
        accent = "#98ddff"
        button_style = (
            "QPushButton {background-color: %s; border-radius: 8px; padding: 6px; font-size:14px;}" % accent +
            "QPushButton:hover {background-color: #7cc9f5;}"
        )
        self.setStyleSheet(
            "QMainWindow {background:%s;}" % palette_color +
            "QGroupBox {border:1px solid #cce8ff; border-radius: 10px; margin-top:10px; background: #ffffff;}" +
            "QGroupBox::title {subcontrol-origin: margin; left: 14px; padding: 2px 6px; color:#3b6fa5;}" +
            button_style
        )
        self.ui.textBrowser.setStyleSheet("background:#f0faff; border-radius:8px; padding:6px;")


    #波形界面
    def show_waveform(self):
        # print("show_wave")
        global curve, horizontal_Layout
        title=['ch-1','ch-2','ch-3','ch-4','ch-5','ch-6','ch-7','ch-8','qua-w','qua-x','qua-y','qua-z']
        p=[[]]*(len(title))
        curve=[[]]*(len(title))
        horizontal_Layout=[self.ui.horizontalLayout,self.ui.horizontalLayout_2,self.ui.horizontalLayout_3,self.ui.horizontalLayout_4,
                         self.ui.horizontalLayout_5,self.ui.horizontalLayout_6,self.ui.horizontalLayout_7,self.ui.horizontalLayout_8,
                         self.ui.horizontalLayout_9,self.ui.horizontalLayout_10,self.ui.horizontalLayout_11,self.ui.horizontalLayout_12]
        for i in range(8):
            p[i] = pg.PlotWidget(title=title[i])
            p[i].setRange(xRange=[0, 650], yRange=[-120, 120])
            curve[i]=p[i].plot(pen='y')
            horizontal_Layout[i].addWidget(p[i])
        for i in range(4):
            p[i+8] = pg.PlotWidget(title=title[i+8])
            p[i+8].setRange(xRange=[0,650], yRange=[-1.2, 1.2])
            curve[i+8]=p[i+8].plot(pen='y')
            horizontal_Layout[i+8].addWidget(p[i+8])

    #训练 开启定时器
    # def timer_start(self):
    #     print("timer_start")
    #     self.timer.timeout.connect(self.set_plotdata)
    #     self.timer.start(10)

    #关闭定时器
    # def timer_stop(self):
        # self.timer.stop()

    #更新波形
    def set_plotdata(self):
        self.gv.lock_plotdata.acquire()
        for i in range(8):
            curve[i].setData(self.gv.emg_plotdata[i])
        for i in range(4):
            curve[8+i].setData(self.gv.qua_plotdata[i])
        self.gv.lock_plotdata.release()


    # 手势测试 按键功能
    def test_set_button(self):
        self.ui.pushButton_11.clicked.connect(self.testing_start)
        # self.ui.pushButton_2.clicked.connect(self.start_transfer)
        # self.ui.pushButton_3.clicked.connect(self.show_graph)
        self.ui.pushButton_6.clicked.connect(self.testing_stop)

    # 开始测试
    def testing_start(self):
        self.gv.target_gesture = self.ui.lineEdit.text()
        self.gv.cs_flag = 1
        self.timer1_start()
        print("开始测试！")
        self.ui.textBrowser.append("开始测试！")

    # 刷新手势指令
    def timer1_start(self):
        print("显示测试！")
        self.ui.textBrowser.append("显示测试！")

        self.timer1.timeout.connect(self.show_ceshitext)
        self.gv.correct_num = 0
        self.gv.total_num = 0
        self.ui.lineEdit.setText(str(0))
        self.timer1.start(20)

    # 停止测试
    def testing_stop(self):
        self.gv.cs_flag = 0
        self.timer1.stop()
        print("测试样本总数：", self.gv.total_num)
        self.ui.textBrowser.append("测试样本总数："+ str(self.gv.total_num))
        print("测试样本正确数：", self.gv.correct_num)
        self.ui.textBrowser.append("测试样本正确数："+ str(self.gv.correct_num))
        print("测试准确率：", ('%.4f' % self.gv.correct_rate))
        self.ui.textBrowser.append("测试准确率："+ str(('%.2f' % (self.gv.correct_num/self.gv.total_num* 100)+"%")))
        print('停止测试')
        self.ui.textBrowser.append('停止测试')


    # 手势测试
    # def testing(self):
    #     # self.ui = Ui_MainWindow()
    #     # self.ui.setupUi(self)
    #     # # # print(1)
    #     # self.gv = gv
    #     feature = []
    #     data_1 = []
    #     data_2 = []
    #     for i in range(10):
    #         data_0 = []
    #         qua_0 = []
    #         for j in range(8):
    #             data_0.append(self.gv.test_data[j][i * 40:(i + 1) * 40])
    #         for k in range(4):
    #             qua_0.append(self.gv.test_qua[k][i * 40:(i + 1) * 40])
    #         # print("data_0):",np.array(data_0).shape,np.array(data_0))
    #         temp1, temp2 = emg_processing.get_PSD(data_0, qua_0)
    #         data_1.append(temp1)
    #         data_2.append(temp2)
    #     # data_1 = np.array(data_1)
    #     data_1 = np.array(data_1)
    #     data_2 = np.array(data_2)
    #     data_3 = np.sum(data_2, 0)
    #     data_4 = data_3.repeat(2)  # sub-ea
    #     data_5 = np.append(data_2, data_4)  # mean-sub-ea + sub-ea
    #     data_6 = np.append(data_1, data_5)  # tdpsd-3 + mean-sub-ea + sub-ea
    #     feature.append(data_1)

    #     feature = np.array(feature)
    #     # print('feature_shape:', feature.shape)
    #     # self.ui.textBrowser.append('feature_shape:' + str(feature.shape))

    #     classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
    #     print("classfication outcome:", classfication)
    #     self.ui.textBrowser.append("classfication outcome: "+ str(classfication))

    #     self.gv.cs = classfication+1

    #     ceshitext = ['静息','握拳', '张手', '伸腕', '屈腕', '拖拽','桡偏', '尺偏']
    #     self.gv.total_num = self.gv.total_num + 1

    #     # print('object:', self.ui.comboBox_Gesture.currentText())
    #     # self.slection_gesture()
        
    #     if self.ui.comboBox_Gesture.currentText() == ceshitext[self.gv.cs]:
    #         self.gv.correct_num = self.gv.correct_num+1
    #     # result = self.gv.correct_num/self.gv.total_num * 100
    #     self.ui.lineEdit.setText(str(('%.2f' % (self.gv.correct_num/self.gv.total_num* 100)+"%")))


    # 显示手势指令
    def show_ceshitext(self):
        # ceshitext = ['指令：静息', '指令：开始', '指令：结束','指令：下翻页', '指令：上翻页',  '指令：放大', '指令：缩小','指令：拖动']
        ceshitext = ['静息','握拳', '张手', '伸腕', '屈腕', '拖拽','桡偏', '尺偏']

        self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow", self.ui.comboBox_Gesture.currentText()))
        # self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow",
        #      "<html><head/><body><p><span style=\" font-size:36pt;\">self.ui.comboBox_Gesture.currentText()</span></p></body></html>"))
        self.ui.lineEdit.setText(('%.4f' % self.gv.correct_rate))
        self.ui.textBrowser.append("classfication: "+ ceshitext[self.gv.cs])

        if self.gv.cs == 99:
            self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[0]))
        else:
            self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[self.gv.cs]))
            if self.gv.cs == 1:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">握拳 </span></p></body></html>"))
            if self.gv.cs == 2:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">张手 </span></p></body></html>"))
            if self.gv.cs == 3:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">伸腕 </span></p></body></html>"))
            if self.gv.cs == 4:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">屈腕 </span></p></body></html>"))
            if self.gv.cs == 5:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">拖拽 </span></p></body></html>"))
            if self.gv.cs == 6:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">桡偏 </span></p></body></html>"))
            if self.gv.cs == 7:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">尺偏 </span></p></body></html>"))


