from PyQt5 import QtCore,QtWidgets,QtGui
from PyQt5.QtWidgets import QMainWindow, QApplication, QGraphicsScene, QGraphicsPixmapItem,QPushButton
from PyQt5.QtGui import QImage, QPixmap

import os,sys
import pyqtgraph as pg
import threading
import array
import numpy as np
import threading
from socket import *
import struct

from emg_Online0807_lin.emg_algorithm import get_emg_imu_feature, get_act
from picture import child

from Ui_Main_Window import Ui_Specific_window

import read_data
from read_data import *
import file_operation

import torch
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.neighbors import KNeighborsClassifier
from sklearn import svm
import ResNet
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")


class Specific_window(QtWidgets.QMainWindow, QtCore.QTimer, QtCore.QThread):
    #训练界面初始化
    def __init__(self, gv):
        super(Specific_window,self).__init__()
        QtWidgets.QMainWindow.__init__(self)
        self.ui = Ui_Specific_window()
        self.ui.setupUi(self)
        self.gv = gv
        # global subjet_name
        self.gv.subject_name = self.ui.lineEdit_name.text()
        gv.subject_name = self.ui.lineEdit_name.text()
        # self.set_button()
        self.Read_Data_thread = read_data.Read_Data(self.gv)

        self._apply_cute_style()
        
        # self.linEdit_name_thread = GlobalVariation()
        self.train_set_button()
        self.show_waveform()
        self.timer = QtCore.QTimer()

        self.test_set_button()
        # self.show_ceshitext()
        self.timer1 = QtCore.QTimer()
        self._setup_model_shortcuts()

    #按键功能
    # def set_button(self):

    
    # 开始读数据
    def start(self):
        print('connect...')
        self.ui.textBrowser.append('connect...')

        # os.system('%s ' %('connect...'))
        # global subject_name
        self.gv.subject_name = self.ui.lineEdit_name.text()
        print("subject_name:", self.gv.subject_name)
        self.ui.textBrowser.append("subject_name:" + self.gv.subject_name)

        self.Read_Data_thread.stop_flag = False
        self.t = threading.Thread(target = self.Read_Data_thread.read_data)
        self.t.start()
        # 连接标志
        if len(self.gv.emg_rawdata[0]) == 1 and self.Read_Data_thread.read_data.connect_flag == 0:
            # print('connect successful!')
            self.ui.textBrowser.append('connect successful!')
        self.t_update = threading.Thread(target = self.Update(self.gv.correct_rate))
        self.t_update.start()
        print("t_update start")
        self.ui.textBrowser.append("t_update start")
        # print("name_update:",self.gv.subject_name)    
    
    # 停止读数据
    def stop(self):
        self.Read_Data_thread.stop_flag = True
        # os.system('%s%s' % ("taskkill /F /IM ", "FetchGForceData64d.exe"))
        self.timer_stop()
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

    #手势训练按键功能
    def train_set_button(self):
        self.ui.pushButton_1.clicked.connect(self.start)
        self.ui.pushButton_2.clicked.connect(self.connect)
        self.ui.pushButton_3.clicked.connect(self.create_model)
        self.ui.pushButton_load_saved.clicked.connect(self.load_saved_model)
        self.ui.pushButton_refresh_models.clicked.connect(self.refresh_saved_models)
        self.ui.pushButton_exit.clicked.connect(self.stop)

        gesture = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
        self.ui.pushButton_15.clicked.connect(self.timer_start)
        self.ui.pushButton_16.clicked.connect(self.training_stop)
        self.ui.pushButton_17.clicked.connect(lambda: self.training(gesture[0]))
        self.ui.pushButton_18.clicked.connect(lambda: self.training(gesture[1]))
        self.ui.pushButton_19.clicked.connect(lambda: self.training(gesture[2]))
        self.ui.pushButton_20.clicked.connect(lambda: self.training(gesture[3]))
        self.ui.pushButton_21.clicked.connect(lambda: self.training(gesture[4]))
        self.ui.pushButton_22.clicked.connect(lambda: self.training(gesture[5]))
        self.ui.pushButton_23.clicked.connect(lambda: self.training(gesture[6]))
        self.ui.pushButton_24.clicked.connect(lambda: self.training(gesture[7]))
        self.ui.pushButton_25.clicked.connect(lambda: self.training(gesture[8]))
        self.ui.pushButton_26.clicked.connect(lambda: self.training(gesture[9]))
        self.ui.pushButton_27.clicked.connect(lambda: self.training(gesture[10]))
        self.ui.pushButton_28.clicked.connect(lambda: self.training(gesture[11]))
        self.ui.pushButton_29.clicked.connect(lambda: self.training(gesture[12]))
        self.ui.pushButton_30.clicked.connect(lambda: self.training(gesture[13]))
        self.ui.pushButton_31.clicked.connect(lambda: self.training(gesture[14]))
        self.ui.pushButton_32.clicked.connect(lambda: self.training(gesture[15]))
        # self.ui.pushButton_12.clicked.connect(self.close_training)

    # def get_name_function(self):
    #     name = self.ui.lineEdit_name.text()
    #     subject_name='-'+str(name)
    #     print("subject_name:",subject_name)
    #     return subject_name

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
    def timer_start(self):
        print("timer_start")
        self.ui.textBrowser.append('timer_start')
        self.timer.timeout.connect(self.set_plotdata)
        self.timer.start(10)

    #关闭定时器
    def timer_stop(self):
        self.timer.stop()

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
        self.gv.target_gesture = self.ui.comboBox_Gesture.currentText()
        self.gv.cs_flag = 1
        self.timer1_start()
        print("开始测试！")
        self.ui.textBrowser.append('开始测试!')


    # 刷新手势指令
    def timer1_start(self):
        print("显示测试!")
        self.ui.textBrowser.append('显示测试!')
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
        print("测试准确率：", '%.4f' % float(self.gv.correct_rate))
        self.ui.textBrowser.append("测试准确率："+ str(('%.2f' % (float(self.gv.correct_rate)* 100)))+"%")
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
    #     if self.gv.model_type == 'CNN' or self.gv.model_type == 'DSAN':
    #         classfication = self.gv.model.predict(feature)
    #     else:
    #         classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
    #     print("classfication:", classfication)
    #     # classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
    #     self.ui.textBrowser.append("classfication outcome: "+ str(classfication))
        # self.gv.cs = classfication+1
        # ceshitext = ['静息','握拳', '张手', '伸腕', '屈腕', '拖拽','桡偏', '尺偏']
        # self.gv.total_num = self.gv.total_num + 1

        # # print('object:', self.ui.comboBox_Gesture.currentText())
        # # self.slection_gesture()
        
        # if self.ui.comboBox_Gesture.currentText() == ceshitext[self.gv.cs]:
        #     self.gv.correct_num = self.gv.correct_num+1
        # result = self.gv.correct_num/self.gv.total_num * 100

    # 显示手势指令
    def show_ceshitext(self):
        # ceshitext = ['指令：静息', '指令：开始', '指令：结束','指令：下翻页', '指令：上翻页',  '指令：放大', '指令：缩小','指令：拖动']
        ceshitext = ['静息','握拳', '张手', '伸腕', '屈腕', '拖拽','桡偏', '尺偏']
        # self.testing()
        self.ui.lineEdit.setText('%.4f' % float(self.gv.correct_rate))
        self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow", self.ui.comboBox_Gesture.currentText()))
        # self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow",
        #      "<html><head/><body><p><span style=\" font-size:36pt;\">self.ui.comboBox_Gesture.currentText()</span></p></body></html>"))
        self.ui.textBrowser.append("classfication: "+ ceshitext[self.gv.cs])

        if self.gv.cs == 99:
            self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[0]))
        else:
            self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[self.gv.cs]))
            if self.gv.cs == 1:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">握拳</span></p></body></html>"))
            if self.gv.cs == 2:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">张手</span></p></body></html>"))
            if self.gv.cs == 3:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">伸腕</span></p></body></html>"))
            if self.gv.cs == 4:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">屈腕</span></p></body></html>"))
            if self.gv.cs == 5:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                     "<html><head/><body><p><span style=\" font-size:36pt;\">拖拽</span></p></body></html>"))
            if self.gv.cs == 6:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">桡偏</span></p></body></html>"))
            if self.gv.cs == 7:
                self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
                      "<html><head/><body><p><span style=\" font-size:36pt;\">尺偏</span></p></body></html>"))



 


    #清空当前数据，开始一轮训练
    def training(self, gesture):
        self.gv.training_flag = 1
        self.gv.lock_traindata.acquire()
        for i in range(8):
            self.gv.emg_rawdata[i] = []
        for i in range(4):
            self.gv.quaternion[i] = []
        self.gv.lock_traindata.release()
        self.gv.gesture_flag = gesture
        print('手势', gesture, '训练开始：')
        self.ui.textBrowser.append('手势'+ str(gesture)+', 训练开始：')

    #停止当前一轮训练
    def training_stop(self):
        self.gv.training_flag=0
        self.gv.lock_traindata.acquire()
        if len(self.gv.emg_rawdata[0]) == len(self.gv.quaternion[0]):
            semg = self.gv.emg_rawdata
            qua = self.gv.quaternion
        else:
            for i in range(4):
                del (self.gv.quaternion[i][-14:-1])
            semg = self.gv.emg_rawdata
            qua = self.gv.quaternion
        print('semg_len:', len(self.gv.emg_rawdata[0]))
        self.ui.textBrowser.append('semg_len:'+str(len(self.gv.emg_rawdata[0])))

        print('qua_len:', len(self.gv.quaternion[0]))
        self.ui.textBrowser.append('qua_len:'+str(len(self.gv.quaternion[0])))

        self.gv.lock_traindata.release()
        my_thread3 = threading.Thread(target=self.save_training_data(semg, qua))
        my_thread3.start()
        print('stop')
        self.ui.textBrowser.append('stop')


    # 保存数据
    def save_training_data(self, semg, qua):
        self.save_data = file_operation.save_rawdata(self.gv)
        act_data, sample_num, qua_data = get_act(semg, qua)
        self.save_data.save_emg(self.gv.gesture_flag, semg) # 存raw_data
        self.save_data.save_qua(self.gv.gesture_flag, qua) # 存qua
        self.save_data.save_feature(self.gv.gesture_flag, act_data) # 存act_data
        # self.gv.window_num_list[self.gv.gesture_flag] = sample_num
        # self.save_data.save_window_num_list(self.gv.window_num_list)
        # feature = self.load_feature(act_data)
        # angle_mean=emg_processing.get_angle_mean(act_angle_data)
        # self.save_data.save_feature(self.gv.gesture_flag, feature)

    # 加载数据
    def load_data(self, subject_name):
        print("name:", self.ui.lineEdit_name.text())
        self.ui.textBrowser.append("name:" + str(self.ui.lineEdit_name.text()))

        lf = file_operation.load_file(subject_name)
        raw_data, qua_data = lf.load_rawdata_file()
        if not raw_data or not qua_data:
            self.ui.textBrowser.append('未找到可用于训练的数据，请先采集并保存。')
            return None, None, None, None
        feature1, feature2, feature3, label = get_emg_imu_feature(raw_data, qua_data)
        print(np.array(feature1).shape, np.array(label).shape)
        # act_emg = []
        # act_qua = []
        # for i in range(5):
        #     data1, data2, data3 = emg_processing.get_act(raw_data[i], qua_data[i])
        #     act_emg.append(data1)
        #     act_qua.append(data3)
        # print(len(act_emg[0][0]), len(act_qua[0][0]))
        #
        # feature1, feature2, feature3, label = emg_processing.data_normalization(act_emg, act_qua, 10)
        return feature1, feature2, feature3, label

    def model(self, x_train, y_train, model_type):
        if model_type == 'KNN':
            clf1 = KNeighborsClassifier()
        elif model_type == 'LDA':
            clf1 = LinearDiscriminantAnalysis()
        elif model_type == 'SVM':
            clf1 = svm.SVC(kernel='linear')
        elif model_type == 'CNN':
            clf1 = ResNet.CNN(num_classes=len(self.gv.gesture_name), pretrained=True).to(device)
        else:
            clf1 = LinearDiscriminantAnalysis()

        if model_type != 'CNN':
            x_train = x_train.reshape(x_train.shape[0], -1)

        clf1.fit(x_train, y_train)
        model_path = os.path.join(sys.path[0], 'pretrained_models', '{}_{}_{}.pkl'.format(self.gv.subject_name, model_type, file_operation.TIMESTAMP_TAG))
        torch.save(clf1, model_path)
        self.ui.textBrowser.append('模型已保存：' + os.path.basename(model_path))
        self.gv.model = clf1
        print("model:", self.gv.model)
        self.refresh_saved_models()

    def refresh_saved_models(self):
        self.ui.comboBox_saved_models.clear()
        models = file_operation.list_models(self.ui.lineEdit_name.text())
        if not models:
            self.ui.comboBox_saved_models.addItem('暂无可用模型')
        else:
            self.ui.comboBox_saved_models.addItems(models)

    def load_saved_model(self):
        selected = self.ui.comboBox_saved_models.currentText()
        if not selected or selected == '暂无可用模型':
            self.ui.textBrowser.append('请先选择一个可用的模型文件')
            return
        model_path = os.path.join(file_operation.MODEL_ROOT, selected)
        if not os.path.exists(model_path):
            self.ui.textBrowser.append('未找到模型文件：' + selected)
            return
        self.gv.model = torch.load(model_path, map_location=device)
        try:
            self.gv.model_type = selected.split('_')[1]
        except IndexError:
            self.gv.model_type = 'LDA'
        self.ui.textBrowser.append('已加载模型：' + selected)

    def _apply_cute_style(self):
        palette_color = "#f8f5ff"
        accent = "#ffb6c1"
        button_style = (
            "QPushButton {background-color: %s; border-radius: 8px; padding: 6px; font-size:14px;}" % accent +
            "QPushButton:hover {background-color: #ff9eb3;}"
        )
        self.setStyleSheet(
            "QMainWindow {background:%s;}" % palette_color +
            "QGroupBox {border:1px solid #e8d5ff; border-radius: 10px; margin-top:10px; background: #ffffff;}" +
            "QGroupBox::title {subcontrol-origin: margin; left: 14px; padding: 2px 6px; color:#7b5ba9;}" +
            button_style
        )
        self.ui.textBrowser.setStyleSheet("background:#fff8fb; border-radius:8px; padding:6px;")

    def _setup_model_shortcuts(self):
        self.refresh_saved_models()

    # 训练模型
    def create_model(self):
        print('devcie: ', device)
        self.gv.subject_name = str(self.ui.lineEdit_name.text())
        x_train, feature2, feature3, y_train = self.load_data(self.gv.subject_name)
        if x_train is None:
            return
        y_train = np.array(y_train).reshape(-1, 1)
        print(x_train.shape)
        print(y_train.shape)
        # lda
        self.gv.model_type = self.ui.comboBox_model.currentText()
        print("model_type:", self.gv.model_type)
        self.model(x_train, y_train, self.gv.model_type)

    #退出训练
    # def close_training(self):
    #     self.timer_stop()#关闭定时器
        # self.close()#关闭训练页面


