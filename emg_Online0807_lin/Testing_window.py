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
import Ui_Main_Window
from Ui_Main_Window import Ui_MainWindow


# class myTesting_window(QtWidgets.QMainWindow, QPushButton, QtCore.QTimer):
#     #生成测试模式的界面
#     def __init__(self, gv):
#         QtWidgets.QMainWindow.__init__(self)
#         self.ui = Ui_MainWindow()
#         self.ui.setupUi(self)
#         # self.init_button()
#         self.gv = gv
#         self.demo = child()
 
#             # 手势测试
#     def testing(self):
#         # self.ui = Ui_MainWindow()
#         # self.ui.setupUi(self)
#         # # # print(1)
#         # self.gv = gv
#         feature = []
#         data_1 = []
#         data_2 = []
#         for i in range(10):
#             data_0 = []
#             qua_0 = []
#             for j in range(8):
#                 data_0.append(self.gv.test_data[j][i * 40:(i + 1) * 40])
#             for k in range(4):
#                 qua_0.append(self.gv.test_qua[k][i * 40:(i + 1) * 40])
#             # print("data_0):",np.array(data_0).shape,np.array(data_0))
#             temp1, temp2 = emg_processing.get_PSD(data_0, qua_0)
#             data_1.append(temp1)
#             data_2.append(temp2)
#         # data_1 = np.array(data_1)
#         data_1 = np.array(data_1)
#         data_2 = np.array(data_2)
#         data_3 = np.sum(data_2, 0)
#         data_4 = data_3.repeat(2)  # sub-ea
#         data_5 = np.append(data_2, data_4)  # mean-sub-ea + sub-ea
#         data_6 = np.append(data_1, data_5)  # tdpsd-3 + mean-sub-ea + sub-ea
#         feature.append(data_1)

#         feature = np.array(feature)
#         print('feature_shape:', feature.shape)

#         classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
#         print("classfication:", classfication)
#         self.gv.cs = classfication+1

#         ceshitext = ['静息', '桡偏', '尺偏', '伸腕', '屈腕',  '握拳', '张手', '拖拽']
#         self.gv.total_num = self.gv.total_num + 1
#         print("测试样本总数：", self.gv.total_num)
        # self.testing()
        # print('object:', self.ui.comboBox_Gesture.currentText())
        # self.slection_gesture()
        
        # if self.ui.comboBox_Gesture.currentText() == ceshitext[self.gv.cs]:
        #     self.gv.correct_num = self.gv.correct_num+1
        # result = self.gv.correct_num/self.gv.total_num * 100
        # self.ui.lineEdit.setText(str(result))

    # #按键功能
    # def init_button(self):
    #     self.ui.pushButton_11.clicked.connect(self.testing_start)
    #     # self.ui.pushButton_2.clicked.connect(self.start_transfer)
    #     # self.ui.pushButton_3.clicked.connect(self.show_graph)
    #     self.ui.pushButton_6.clicked.connect(self.testing_stop)

    # # 按键功能
    # def test_set_button(self):
    #     self.ui.pushButton_11.clicked.connect(self.test.testing_start)
    #     # self.ui.pushButton_2.clicked.connect(self.start_transfer)
    #     # self.ui.pushButton_3.clicked.connect(self.show_graph)
    #     self.ui.pushButton_6.clicked.connect(self.test.testing_stop)
    #
    # # 刷新手势指令
    # def timer1_start(self):
    #     print("显示测试！")
    #     self.timer1.timeout.connect(self.show_ceshitext)
    #     self.correct_num = 0
    #     self.total_num = 0
    #     self.timer1.start(20)
    #
    # # 显示手势指令
    # def show_ceshitext(self):
    #     # ceshitext = ['指令：静息', '指令：开始', '指令：结束','指令：下翻页', '指令：上翻页',  '指令：放大', '指令：缩小','指令：拖动']
    #     ceshitext = ['静息', '桡偏', '尺偏', '伸腕', '屈腕', '握拳', '张手', '拖拽']
    #
    #     self.ui.label_16.setText(
    #         QtCore.QCoreApplication.translate("MainWindow", self.ui.comboBox_Gesture.currentText()))
    #     self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow",
    #          "<html><head/><body><p><span style=\" font-size:36pt;\"></span></p></body></html>"))
    #
    #     if self.gv.cs == 99:
    #         self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[0]))
    #     else:
    #         self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[self.gv.cs]))
    #         if self.gv.cs == 1:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                   "<html><head/><body><p><span style=\" font-size:36pt;\">桡偏 </span></p></body></html>"))
    #         if self.gv.cs == 2:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                  "<html><head/><body><p><span style=\" font-size:36pt;\">尺偏 </span></p></body></html>"))
    #         if self.gv.cs == 3:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                  "<html><head/><body><p><span style=\" font-size:36pt;\">伸腕 </span></p></body></html>"))
    #         if self.gv.cs == 4:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                  "<html><head/><body><p><span style=\" font-size:36pt;\">屈腕 </span></p></body></html>"))
    #         if self.gv.cs == 5:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                  "<html><head/><body><p><span style=\" font-size:36pt;\">张手 </span></p></body></html>"))
    #         if self.gv.cs == 6:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                   "<html><head/><body><p><span style=\" font-size:36pt;\">握拳 </span></p></body></html>"))
    #         if self.gv.cs == 7:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #                   "<html><head/><body><p><span style=\" font-size:36pt;\">拖拽 </span></p></body></html>"))
    #
    # # 开始测试
    # def testing_start(self):
    #     self.gv.cs_flag = 1
    #     self.timer1_start()
    #     print("开始测试！")
    #
    # # 停止测试
    # def testing_stop(self):
    #     self.gv.cs_flag = 0
    #     self.timer1.stop()
    #     print('停止测试')


    # 退出测试
    # def close_window(self):
    #     self.gv.cs_flag = 0
    #     self.timer1.stop()
        # self.close()  # 关闭测试页面

    def slection_gesture(self):
        self.label_16 = self.ui.comboBox_Gesture.currentText()
        print("选择手势"+self.ui.comboBox_Gesture.currentText())

    # 传输指令
    def start_transfer(self):
        my_thread4 = threading.Thread(target=self.start_tcpserver)  # 传输指令线程
        my_thread4.setDaemon(True)
        my_thread4.start()

    def start_tcpserver(self):
        global client_socket, client_address
        HOST = self.ui.lineEdit_ip.text() 
        # HOST = '192.168.2.175'
        # HOST = '127.0.0.1'
        # HOST = '192.168.0.000'

        PORT = 8888
        ADDRESS = (HOST, PORT)
        
        # 创建监听socket
        tcpServerSocket = socket(AF_INET, SOCK_STREAM)
        
        # 绑定IP地址和固定端口
        tcpServerSocket.bind(ADDRESS)
        print("服务器启动，监听端口{}...".format(ADDRESS[1]))
        
        tcpServerSocket.listen(1)
        
        try:
            print('服务器正在运行，等待客户端连接...')
            # client_socket是专为这个客户端服务的socket，client_address是包含客户端IP和端口的元组
            client_socket, client_address = tcpServerSocket.accept()
            print('客户端{}已连接！'.format(client_address))
            self.gv.transfer_flag = 1

        finally:
            # 关闭监听socket，不再响应其它客户端连接
            tcpServerSocket.close()

    # 传输指令
    def control_command(self, msg):
        id = 10001
        client_socket.send(struct.pack('ii', id, msg))
        print('发送消息{}.{} 至 {}'.format(id, msg, client_address))
        #client_socket.close()
    #
    # # 手势测试
    # def testing(self):
    #     # print(1)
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
    #
    #     feature = np.array(feature)
    #     print('feature_shape:', feature.shape)
    #
    #     classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
    #     print("classfication:", classfication)
    #     self.gv.cs = classfication+1
    #
    #     ceshitext = ['静息', '桡偏', '尺偏', '伸腕', '屈腕',  '握拳', '张手', '拖拽']
    #     self.total_num = self.total_num + 1
    #     print("测试样本总数：", self.total_num)
    #     # self.testing()
    #     print('object:', self.ui.comboBox_Gesture.currentText())
    #     # self.slection_gesture()
    #     if self.ui.comboBox_Gesture.currentText() == ceshitext[self.gv.cs]:
    #         self.correct_num = self.correct_num+1
    #     result = self.correct_num/self.total_num *100
    #     self.ui.lineEdit.setText(str(result))



        # 指令传输
        # if self.gv.transfer_flag == 1:
        #     # self.control_command(classfication)
        #     id = 10001
        #     client_socket.send(struct.pack('ii', id, self.gv.cs))
        #     print('发送消息{}.{} 至 {}'.format(id, self.gv.cs, client_address))


        # if classfication == 0:
        #     self.fsm_model.rao_pian()
        # if classfication == 1:
        #     self.fsm_model.chi_pian()
        # if classfication == 2:
        #     self.fsm_model.shen_wan()
        # if classfication == 3:
        #     self.fsm_model.qu_wan()
        # if classfication == 4:
        #     self.fsm_model.wo_quan()
        # if classfication == 5:
        #     self.fsm_model.zhang_shou()
        # if classfication == 6:
        #     self.fsm_model.drag_gesture()


    # # 刷新手势指令
    # def timer_start(self):
    #     self.timer1 = QtCore.QTimer(self)
    #     print("显示测试！")
    #     self.timer1.timeout.connect(mymain_window.show_ceshitext)
    #     self.correct_num = 0
    #     self.total_num = 0
    #     self.timer1.start(20)
    #
    # # 显示手势指令
    # def show_ceshitext(self):
    #
    #     # ceshitext = ['指令：静息', '指令：开始', '指令：结束','指令：下翻页', '指令：上翻页',  '指令：放大', '指令：缩小','指令：拖动']
    #     ceshitext = ['静息', '桡偏', '尺偏', '伸腕', '屈腕',  '握拳', '张手', '拖拽']
    #
    #
    #     self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow", self.ui.comboBox_Gesture.currentText()))
    #     self.ui.label_16.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\"></span></p></body></html>"))
    #
    #     if self.gv.cs == 99:
    #         self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[0]))
    #     else:
    #         self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow", ceshitext[self.gv.cs]))
    #         if self.gv.cs == 1:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">桡偏 </span></p></body></html>"))
    #         if self.gv.cs == 2:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">尺偏 </span></p></body></html>"))
    #         if self.gv.cs == 3:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">伸腕 </span></p></body></html>"))
    #         if self.gv.cs == 4:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">屈腕 </span></p></body></html>"))
    #         if self.gv.cs == 5:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">张手 </span></p></body></html>"))
    #         if self.gv.cs == 6:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">握拳 </span></p></body></html>"))
    #         if self.gv.cs == 7:
    #             self.ui.label_17.setText(QtCore.QCoreApplication.translate("MainWindow",
    #             "<html><head/><body><p><span style=\" font-size:36pt;\">拖拽 </span></p></body></html>"))
    #
    #

    # 界面控制
    def show_graph(self):
        self.demo.show()

        self.timer2 = QtCore.QTimer(self)
        self.timer2.timeout.connect(self.control_demo)
        self.timer2.start(10)

    def control_demo(self):
        control_list = ['静息','打开','关闭','下页','上页','放大','缩小','上','下','左','右']
        # if control_list[self.gv.control_index] == '静息':
        if control_list[self.gv.control_index] == '打开':
            self.demo.move_1()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '关闭':
            self.demo.move_2()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '下页':
            self.demo.move_3()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '上页':
            self.demo.move_4()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '放大':
            self.demo.move_5()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '缩小':
            self.demo.move_6()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '上':
            self.demo.move_7()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '下':
            self.demo.move_8()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '左':
            self.demo.move_9()
            self.gv.control_index = 0

        if control_list[self.gv.control_index] == '右':
            self.demo.move_10()
            self.gv.control_index = 0
