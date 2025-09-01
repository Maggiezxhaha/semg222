# coding:utf-8
from PyQt5 import QtCore,QtWidgets,QtGui
import Ui_Main_Window

import os
import datetime
import numpy as np

import sys
sys.path.append("d:\sEMG_HGRNEW")


from emg_Online0807_lin.global_variable import GlobalVariation

year_time = datetime.datetime.now().strftime('%Y')
month_time = datetime.datetime.now().strftime('%Y-%m')
day_time = datetime.datetime.now().strftime('%Y-%m-%d')
hour_time = datetime.datetime.now().strftime("%H:%M:%S")
flie_name = 'data_xuan'

pwd = os.path.dirname(__file__)+"\\"+flie_name
wnl = '-wnl'
f = ['\\feature1\\', '\\feature2\\', '\\feature3\\', '\\feature4\\', '\\feature5\\', '\\feature6\\', '\\feature7\\', '\\feature8\\','\\feature9\\', '\\feature10\\', '\\feature11\\', '\\feature12\\', '\\feature13\\', '\\feature14\\', '\\feature15\\', '\\feature16\\']
q = ['\\qua1\\', '\\qua2\\', '\\qua3\\', '\\qua4\\', '\\qua5\\', '\\qua6\\', '\\qua7\\', '\\qua8\\','\\qua9\\', '\\qua10\\', '\\qua11\\', '\\qua12\\', '\\qua13\\', '\\qua14\\', '\\qua15\\', '\\qua16\\']
r = ['\\rawdata1\\', '\\rawdata2\\', '\\rawdata3\\', '\\rawdata4\\', '\\rawdata5\\', '\\rawdata6\\', '\\rawdata7\\', '\\rawdata8\\','\\rawdata9\\', '\\rawdata10\\', '\\rawdata11\\', '\\rawdata12\\', '\\rawdata13\\', '\\rawdata14\\', '\\rawdata15\\', '\\rawdata16\\']

# subject_name = 'scduan'
class save_rawdata():
        # global subject_name
        def __init__(self, gv):
            self.subject_name = gv.subject_name#'-08-08scduan'#subject_name
            print("subject_name:",  gv.subject_name)
            
        # 训练
        def save_emg(self, gesture, act_data):
            np.save(pwd + r[gesture-1] + str(year_time) + self.subject_name + '.npy', act_data)
            # np.save(pwd + r[gesture-1] + str(day_time) + self.subject_name + '.npy', act_data)

        #存特征
        def save_feature(self, gesture, feature):
            np.save(pwd + f[gesture-1] + str(year_time) +  self.subject_name + '.npy', feature)
            # np.save(pwd + f[gesture-1] + str(day_time) + self.subject_name + '.npy', feature)

        def save_qua(self, gesture, qua):
            np.save(pwd + q[gesture - 1] + str(year_time) + self.subject_name + '.npy', qua)
            # np.save(pwd + q[gesture - 1] + str(day_time) + self.subject_name + '.npy', qua)


        # def save_window_num_list(self,window_num_list):
        #     np.save(pwd + wnl + '.npy', window_num_list)

class load_file():
    #读取训练集
    def __init__(self, subject_name):
        self.subject_name = subject_name
        self.gv = GlobalVariation()
        # self.subject_name = subject_name
        print("subject_name:",self.subject_name)

    def load_feature_file(self):
        cs = []
        x = []
        y = []
        for i in range(5):
            cs = np.load(pwd + f[i] + str(year_time) + self.subject_name+'.npy')
            # cs = np.load(pwd + f[i]+str(day_time)+self.subject_name+'.npy')
            cs = cs.tolist()
            for j in range(len(cs)):
                y.append(i+1)
            x.extend(cs)
        print('training_sample_num:', len(y))
        return x, y

    def load_wnl(self):
        window_num_list = np.load(pwd + wnl + '.npy', allow_pickle=True)
        return window_num_list

    # 读取原始数据
    def load_rawdata_file(self):
        # self.subject_name.subject_name
        act_data = []
        qua_data = []
        for i in range(5):
            # 2021.01.04开始中立位,固定400ms的样本
            # data = np.load(pwd + r[i] + str(day_time) + self.subject_name + '.npy', allow_pickle=True)
            # data2 = np.load(pwd + q[i] + str(day_time) + self.subject_name + '.npy', allow_pickle=True)
            data = np.load(pwd + r[i] + str(year_time) + self.subject_name + '.npy', allow_pickle=True)
            data2 = np.load(pwd + q[i] + str(year_time) + self.subject_name + '.npy', allow_pickle=True)
            data = data.tolist()
            data2 = data2.tolist()
            act_data.append(data)
            qua_data.append(data2)
        # np.save(pwd + 'gaoge_test1_left_sample' + '.npy', act_data)
        # np.save(pwd + 'gaoge_test1_left_label' + '.npy', qua_data)
        print(len(act_data[0][0]),len(qua_data[0][0]))
        return act_data, qua_data





