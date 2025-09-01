# coding:utf-8
from subprocess import *

import torch

# import Testing_window
# from Testing_window import myTesting_window
import threading
import numpy as np
import math
import sys

from emg_Online0807_lin.emg_algorithm import get_PSD
from ResNet import interpolation
import ResNet
import multiprocessing
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")


class Read_Data():
    def __init__(self, gv):
        super(Read_Data,self).__init__()
        self.stop_flag = False
        self.gv = gv
        # self.read_data(self)
        # self.test = myTesting_window()

    def read_data(self):
        lock_data = threading.Lock()
        # 打开子进程（傲意手环SDK）
        path = sys.path[0] + '/aoyi_SDK/gForceSDKCXX-master/bin/windows/FetchGForceData64.exe'
        aoyiSDK = Popen(path, bufsize=1024, stdin=PIPE, stdout=PIPE)
        (fin, fout) = (aoyiSDK.stdin, aoyiSDK.stdout)
        plot_data_index = 0
        qua_plot_index = 0
        connect_flag = 0
        jg_flag = 0
        act_flag = 0
        emg_threshold = 3 # 测试阈值
        # 接收数据
        while True:
            a = len(self.gv.emg_rawdata[0])
            # 数据格式解析
            line = fout.readline()
            # print(line)
            line = str(line.strip(), encoding='utf-8')
            line.replace('\n', '')
            line = line.split(',')
            # 肌电原始数据
            if len(line) == 9 and 0 <= int(line[0]) <= 15:
                for i in range(8):
                    if i == 4:
                        if len(line[i+1]) <= 3:
                            self.gv.emg_rawdata[i].append(int(line[i+1])-116)
                            self.gv.emg_plotdata[i][plot_data_index] = int(line[i+1])-116
                        else:
                            self.gv.emg_rawdata[i].append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-1])
                            self.gv.emg_plotdata[i][plot_data_index] = self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-1]
                    else:
                        if len(line[i+1]) <= 3:
                            self.gv.emg_rawdata[i].append(int(line[i+1])-116)
                            self.gv.emg_plotdata[i][plot_data_index] = int(line[i+1])-116
                        else:
                            self.gv.emg_rawdata[i].append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-1])
                            self.gv.emg_plotdata[i][plot_data_index] = self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-1]
                plot_data_index = plot_data_index+1
                if len(self.gv.quaternion[0])>50 and len(self.gv.emg_rawdata[0])!=len(self.gv.quaternion[0]):
                    for i in range(4):
                        for j in range(len(self.gv.emg_rawdata[i])-len(self.gv.quaternion[i])):
                            self.gv.quaternion[i].append(self.gv.quaternion[i][-1])
                if len(self.gv.emg_rawdata[0])>50 and len(self.gv.emg_rawdata[0])<len(self.gv.quaternion[0]):
                    for i in range(4):
                        for j in range(len(self.gv.quaternion[i])-len(self.gv.emg_rawdata[i])):
                            del(self.gv.quaternion[i][-1])
            # IMU四元数
            if len(line) == 4 and line[0][0] == 'w':
                if 10 <= len(line[0]) <= 15:
                    for k in range(13):
                        for i in range(4):
                            self.gv.quaternion[i].append(float(line[i][3:]))
                            self.gv.qua_plotdata[i][qua_plot_index] = (self.gv.quaternion[i][-1])
                        qua_plot_index = qua_plot_index+1

            # 绘图窗满
            if plot_data_index == 650:
                plot_data_index = 0
            if qua_plot_index == 650:
                qua_plot_index = 0

            # 连接标志
            if len(self.gv.emg_rawdata[0]) == 1 and connect_flag == 0:
                print('connect successful!')
                # self.ui.textBrowser.append('connect successful!')
                
                connect_flag = 1

            # 退出标志
            if self.stop_flag:
                aoyiSDK.terminate()
                break

            # 放松状态执行👇
            if self.gv.cs_flag == 1:
            # 窗长195采样点，步长65采样点
                if 195 <= len(self.gv.emg_rawdata[0]) == len(self.gv.quaternion[0]) and (
                        len(self.gv.emg_rawdata[0]) - 195 + 65) % 65 == 0:
                    semg_1 = []
                    qua_1 = []
                    lock_data.acquire()
                    for i in range(8):
                        semg_1.append(self.gv.emg_rawdata[i][-195:])
                    for i in range(4):
                        qua_1.append(self.gv.quaternion[i][-195:])
                    lock_data.release()
                    semg_1 = np.array(semg_1)
                    qua_1 = np.array(qua_1)

                    # 测试时阈值判断
                    if np.mean(np.abs(semg_1)) > emg_threshold:
                        print('self.gv.emg_rawdata[0]:', len(self.gv.emg_rawdata[0]))
                        print('semg_1:', semg_1.shape)
                        print('get a sample')
                        self.gv.test_data = semg_1
                        self.gv.test_qua = qua_1
                        test_thread = threading.Thread(target=self.testing())
                        test_thread.start()
                        print("end")
                        for i in range(8):
                            self.gv.test_data[i] = []
                        for i in range(4):
                            self.gv.test_qua[i] = []

    def testing(self):
        feature, qua_feature = get_PSD(self.gv.test_data, self.gv.test_qua)
        if self.gv.model_type in ['CNN', 'DSAN', 'DSDAN']:
            feature = ResNet.interpolation(feature, 112)  # interpolate the feature images
            feature = np.stack((feature,) * 3, 1)
            feature = torch.Tensor(feature).to(device)
            if self.gv.test_samples is not None:
                self.gv.test_samples = torch.cat((self.gv.test_samples, feature), 0)
            else:
                self.gv.test_samples = feature
            classfication = self.gv.model.predict(feature)
        else:
            classfication = self.gv.model.predict(feature.ravel().reshape(1, -1))[0]
        print("classfication:", classfication.item() + 1)
        self.gv.cs = int(classfication.item()) + 1

        ceshitext = ['静息', '握拳', '张手', '伸腕', '屈腕', '拖拽','桡偏', '尺偏', ]
        self.gv.total_num = self.gv.total_num + 1
        print("测试样本总数：", self.gv.total_num)
        # self.testing()
        # self.slection_gesture()
        print("target_gesture & prediction:", self.gv.target_gesture, ceshitext[self.gv.cs])
        if self.gv.target_gesture == ceshitext[self.gv.cs]:
            self.gv.correct_num = self.gv.correct_num+1

        self.gv.correct_rate = ('%.2f' % (self.gv.correct_num/self.gv.total_num * 100))

        if self.gv.model_type in ['DSAN', 'DSDAN'] and (self.gv.total_num % 32) == 0:
            x_train = np.load(sys.path[0] + '/pretrained_models/all_source_data.npy')
            y_train = np.load(sys.path[0] + '/pretrained_models/all_source_label.npy')
            labeled_dataloader = ResNet.get_dataloader(x_train, y_train.reshape(-1), batch_size=32, interpshape=112, shuffle=True,
                                                       drop_last=False)
            print('source: ', len(labeled_dataloader.dataset))
            print('target: ', self.gv.test_samples.shape)
            adapt_thread = multiprocessing.Process(target=self.gv.model.adapt(labeled_dataloader, self.gv.test_samples))
            adapt_thread.daemon = True # 设置子进程为守护进程
            adapt_thread.start()
            torch.save(self.gv.model, sys.path[0] + '/pretrained_models/{}_{}_model.pkl'.format(self.gv.subject_name, self.gv.model_type))

               
            # # 拖拽or缩放状态执行👇
            # if self.fsm_model.state == 'scale_mode' or self.fsm_model.state == 'drag_mode' and len(self.gv.emg_rawdata[0]) % 40 == 0 and len(self.gv.quaternion[0]) == len(self.gv.emg_rawdata[0]) and a!=len(self.gv.emg_rawdata[0]):
            #     semg_1 = []
            #     qua_1 = []
            #     lock_data.acquire()
            #     for i in range(8):
            #         semg_1.append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i]) - 40:len(self.gv.emg_rawdata[i])])
            #     for i in range(4):
            #         qua_1.append(self.gv.quaternion[i][len(self.gv.quaternion[i]) - 40:len(self.gv.quaternion[i])])
            #     lock_data.release()
            #     semg_2 = np.transpose(np.array(semg_1))
            #     semg_2 = np.maximum(semg_2, -semg_2)
            #     semg_3 = semg_2.mean(axis=1)
            #     qua_1 = np.array(qua_1)
            #     qua_data=[qua_1[0][20],qua_1[1][20],qua_1[2][20],qua_1[3][20]]
            #     # print('四元数：', qua_data)
            #     # 拖拽模式阈值判断
            #     if semg_3.mean() > 2:
            #         self.gv.jx_flag = 0
            #         r = math.atan2(2 * (qua_data[0] * qua_data[1] + qua_data[2] * qua_data[3]),
            #                        1 - 2 * (qua_data[1] * qua_data[1] + qua_data[2] * qua_data[2]))
            #         p = math.asin(2 * (qua_data[0] * qua_data[2] - qua_data[3] * qua_data[1]))
            #         y = math.atan2(2 * (qua_data[0] * qua_data[3] + qua_data[1] * qua_data[2]),
            #                        1 - 2 * (qua_data[2] * qua_data[2] + qua_data[3] * qua_data[3]))
            #         Euler_angle = [r / math.pi * 180, p / math.pi * 180, y / math.pi * 180]
            #         if self.gv.ea_flag == 1:
            #             self.gv.now_ea = [Euler_angle[0]-before_ea[0],Euler_angle[1]-before_ea[1],Euler_angle[2]-before_ea[2]]
            #             # print('四元数：', self.gv.now_ea)
            #             self.fsm_model.emg_act()
            #         self.gv.ea_flag = 1
            #         before_ea = Euler_angle
            #     else:
            #         self.gv.jx_flag += 1
            #         if self.gv.jx_flag > 30:
            #             self.fsm_model.emg_relax_more_than_3s()
            #         else:
            #             self.fsm_model.emg_relax_less_than_3s()
            #
            # # 连续控制状态执行👇
            # if self.fsm_model.state == 'continue_mode' and len(self.gv.emg_rawdata[0]) % 40 == 0 and len(self.gv.quaternion[0]) == len(self.gv.emg_rawdata[0]) and a!=len(self.gv.emg_rawdata[0]):
            #     semg_1 = []
            #     qua_1 = []
            #     lock_data.acquire()
            #     for i in range(8):
            #         semg_1.append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i]) - 40:len(self.gv.emg_rawdata[i])])
            #     for i in range(4):
            #         qua_1.append(self.gv.quaternion[i][len(self.gv.quaternion[i]) - 40:len(self.gv.quaternion[i])])
            #     lock_data.release()
            #     semg_2 = np.transpose(np.array(semg_1))
            #     semg_2 = np.maximum(semg_2, -semg_2)
            #     semg_3 = semg_2.mean(axis=1)
            #     # print(semg_3.mean())
            #     # 连续控制模式阈值判断
            #     if semg_3.mean() > 1.8:
            #         self.gv.jh_flag += 1
            #         if self.gv.jh_flag > 10:
            #             self.fsm_model.emg_act_more_than_1s()
            #         else:
            #             self.fsm_model.emg_act_less_than_1s()
            #     else:
            #         self.gv.jh_flag = 0
            #         self.fsm_model.emg_relax()
            #
            # # 放松/激活衔接状态执行👇
            # if self.gv.cs_flag == 1 and self.fsm_model.state == 'transition':
            #     if len(self.gv.emg_rawdata[0]) >= 40 and len(self.gv.emg_rawdata[0]) % 40 == 0 and len(self.gv.quaternion[0]) == len(self.gv.emg_rawdata[0]) and a!=len(self.gv.emg_rawdata[0]):
            #         semg_1 = []
            #         qua_1 = []
            #         lock_data.acquire()
            #         for i in range(8):
            #             semg_1.append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-40:len(self.gv.emg_rawdata[i])])
            #         for i in range(4):
            #             qua_1.append(self.gv.quaternion[i][len(self.gv.quaternion[i]) - 40:len(self.gv.quaternion[i])])
            #         lock_data.release()
            #         semg_2 = np.transpose(np.array(semg_1))
            #         semg_2 = np.maximum(semg_2, -semg_2)
            #         semg_3 = semg_2.mean(axis=1)
            #
            #         if semg_3.mean() < 2:  # 阈值
            #             self.gv.jx_flag += 1
            #             if self.gv.jx_flag > 4:
            #                 self.fsm_model.emg_relax_more_than_1s()
            #         else:
            #             self.gv.jx_flag += 0
            #
            # # 放松状态执行👇
            # if self.gv.cs_flag == 1 and self.fsm_model.state == 'relax':
            #     if len(self.gv.emg_rawdata[0]) >= 40 and len(self.gv.emg_rawdata[0]) % 40 == 0 and len(self.gv.quaternion[0]) == len(self.gv.emg_rawdata[0]) and a!=len(self.gv.emg_rawdata[0]):
            #         semg_1 = []
            #         qua_1 = []
            #         lock_data.acquire()
            #         for i in range(8):
            #             semg_1.append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-40:len(self.gv.emg_rawdata[i])])
            #         for i in range(4):
            #             qua_1.append(self.gv.quaternion[i][len(self.gv.quaternion[i]) - 40:len(self.gv.quaternion[i])])
            #         lock_data.release()
            #         semg_2 = np.transpose(np.array(semg_1))
            #         semg_2 = np.maximum(semg_2, -semg_2)
            #         semg_3 = semg_2.mean(axis=1)
            #         # print(semg_3.mean())
            #
            #         # 测试时阈值判断
            #         if semg_3.mean() > emg_threshold:  # 阈值
            #             if act_flag == 0:
            #                 for i in range(8):
            #                     self.gv.test_data[i].extend(semg_1[i])
            #                 for i in range(4):
            #                     self.gv.test_qua[i].extend(qua_1[i])
            #                 if len(self.gv.test_data[0]) == 10 * 40:
            #                     print('get a sample')
            #                     act_flag = 1
            #                     self.fsm_model.get_a_gesture()
            #                     test_thread = threading.Thread(target=Testing_Window.testing(self))
            #                     # Testing_Window.testing(self)
            #                     test_thread.start()
            #         else:
            #             if act_flag == 1:
            #                 jg_flag += 1
            #                 if jg_flag > 6:
            #                     act_flag = 0
            #             else:
            #                 self.fsm_model.test_data_clc()
            #
            #             self.gv.jx_flag += 1
            #             if self.gv.jx_flag > 300:
            #                 self.fsm_model.emg_relax_more_than_5s()
            #                 print('sleep')
            #
            #             # if act_flag == 1:
            #             #     for i in range(8):
            #             #         self.gv.test_data[i].extend(semg_1[i])
            #             #     for i in range(4):
            #             #         self.gv.test_qua[i].extend(qua_1[i])
            #             #     if len(self.gv.test_data[0]) == 10 * 40:
            #             #         print('get a sample')
            #             #         act_flag = 0
            #             #         self.fsm_model.get_a_gesture()
            #             #         Testing_Window.testing(self)
            #             # else:
            #             #
            #             #     self.fsm_model.test_data_clc()
            #
            # # 待机模式执行👇
            # if self.gv.cs_flag == 1 and self.fsm_model.state == 'sleep':
            #     if len(self.gv.emg_rawdata[0]) >= 40 and len(self.gv.emg_rawdata[0]) % 40 == 0 and len(self.gv.quaternion[0]) == len(self.gv.emg_rawdata[0]) and a!=len(self.gv.emg_rawdata[0]):
            #         semg_1 = []
            #         qua_1 = []
            #         lock_data.acquire()
            #         for i in range(8):
            #             semg_1.append(self.gv.emg_rawdata[i][len(self.gv.emg_rawdata[i])-40:len(self.gv.emg_rawdata[i])])
            #         for i in range(4):
            #             qua_1.append(self.gv.quaternion[i][len(self.gv.quaternion[i]) - 40:len(self.gv.quaternion[i])])
            #         lock_data.release()
            #         semg_2 = np.transpose(np.array(semg_1))
            #         semg_2 = np.maximum(semg_2, -semg_2)
            #         semg_3 = semg_2.mean(axis=1)
            #         # 阈值判断
            #         if semg_3.mean() > 3:  # 阈值
            #             self.gv.act_flag += 1
            #             if self.gv.act_flag > 40:
            #                 print('awaken')
            #                 self.fsm_model.awaken()
            #         else:
            #             self.gv.act_flag += 0