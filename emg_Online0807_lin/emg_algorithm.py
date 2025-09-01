# -*- coding: utf-8 -*
"""
Create on 2022/9/23 13:45 by jason
"""

# 包含了数据分割、动作段检测、特征提取

import numpy as np
import matplotlib.pyplot as plt
import math


def get_emg_imu_feature(emg_active_data, imu_quaternion_data):
    """
    Get feature values of emg & imu data
    :param raw_data: Contain emg & imu datas
    :return: feature values
    """

    features_1 = np.empty((0, 8, 3))
    features_2 = np.empty((0, 1, 3))
    labels = np.empty((0, 1))
    for i in range(len(imu_quaternion_data)):
        data1, data2 = get_act(emg_active_data[i], imu_quaternion_data[i])
        print('numbers of gesture {} is {}'.format(i+1, data1.shape[0]))
        label = np.ones((data1.shape[0], 1)) * i
        features_1 = np.concatenate((features_1, data1), 0)
        features_2 = np.concatenate((features_2, data2), 0)
        labels = np.concatenate((labels, label), 0)

    features_3 = np.concatenate((features_1, features_2), 1)
    return features_1, features_2, features_3, labels.reshape(-1)

def get_window(raw_data, qua_data, window_len=195, step=65):
    data_sample = np.empty((0, raw_data.shape[0], window_len))
    qua_sample = np.empty((0, qua_data.shape[0], window_len))
    sample_num = (raw_data.shape[1] - (window_len - step)) // step
    for i in range(sample_num):
        data_sample = np.concatenate(
            (data_sample, raw_data[:, i * step:i * step + window_len].reshape(1, raw_data.shape[0], window_len)), 0)
        qua_sample = np.concatenate(
            (qua_sample, qua_data[:, i * step:i * step + window_len].reshape(1, qua_data.shape[0], window_len)), 0)
    return data_sample, qua_sample


# 活动段阈值
emg_threshold = 3


# 提取活动段
def get_act(data, qua):
    data = np.array(data)
    qua = np.array(qua)
    print('data:', data.shape)
    print('qua:', qua.shape)
    rest_data = data[:, :195]
    # emg_threshold = 2 * np.mean(np.abs(rest_data))
    print('threshold : ', emg_threshold)
    data_sample, qua_sample = get_window(data, qua)
    features1 = np.empty((0, 8, 3))
    features2 = np.empty((0, 1, 3))
    for i in range(data_sample.shape[0]):
        if np.mean(np.abs(data_sample[i])) > emg_threshold:
            feature1, feature2 = get_PSD(data_sample[i], qua_sample[i])
            features1 = np.concatenate((features1, feature1.reshape(1, 8, 3)), 0)
            features2 = np.concatenate((features2, feature2.reshape(1, 1, 3)), 0)
    return features1, features2


# TD-PSD特征提取
def get_PSD(act_data, qua_data):
    # print('act_data',act_data)
    # for i in range(len(act_data)):
    #     print(len(act_data[i]))
    #     act_data[i] = np.array(act_data[i])
    data = np.array(act_data)
    # print('data',data.shape)
    parameter = 0.1
    firstDeriv = np.diff(data, n=1)
    secDeriv = np.diff(data, n=2)
    # print(firstDeriv.shape)
    # print(secDeriv.shape)
    m0 = np.sqrt(np.sum(np.square(data), axis=1)) / parameter
    m2 = np.sqrt(np.sum(np.square(firstDeriv), axis=1) / len(data[0])) / parameter
    m4 = np.sqrt(np.sum(np.square(secDeriv), axis=1) / len(data[0])) / parameter
    f1 = np.log10(m0)
    f2 = np.log10(m0 - m2)
    f3 = np.log10(m0 - m4)
    # deno = np.sqrt(m0 - m2) * np.sqrt(m0 - m4)
    # f4 = np.log10(m0 / deno)
    # deno1 = np.sqrt(m0 * m4)
    # f5 = np.log10(m2 / deno1)
    # f6 = np.log10(np.sum(abs(firstDeriv), axis=1) / np.sum(abs(secDeriv), axis=1))
    # print('TDPSD:',f6)
    #
    # mav:f0
    f0 = []
    for i in range(8):
        for j in range(len(data[i])):
            data[i][j] = abs(data[i][j])
        f0.append(data[i].mean())

    # # wl
    # WL = 0
    # f7 = []
    # for i in range(8):
    #     wl = list(map(lambda x: x[0] - x[1], zip(data[i][1:len(data[i]) - 1], data[i][0:len(data[i]) - 2])))
    #     for j in range(len(wl)):
    #         WL += abs(wl[j])
    #     f7.append(WL)
    #     WL = 0
    #
    # #ssc
    # ssc = 0
    # f8 = []
    # thre = np.std(data, ddof=1) * 0.05  # 待改进（每通道标准差）
    # for j in range(8):
    #     for k in range(2, len(data[j])):
    #         if (data[j][k - 1] - data[j][k - 2]) * (data[j][k - 1] - data[j][k]) < 0 and (
    #                 abs(data[j][k - 1] - data[j][k - 2]) > thre or (data[j][k - 1] - data[j][k]) > thre):
    #             ssc += 1
    #     f8.append(ssc)
    #     ssc = 0
    #
    # # zc
    # zerocrossings = 0
    # f9 = []
    # thre = np.std(data, ddof=1) * 0.05  # 待改进（每通道标准差）
    # for j in range(8):
    #     for k in range(1, len(data[j])):
    #         if (data[j][k - 1]) * (data[j][k]) < 0 and abs(data[j][k] - data[j][k - 1]) > thre:
    #             zerocrossings += 1
    #     f9.append(zerocrossings)
    #     zerocrossings = 0
    # print(data.shape, np.array(qua_data).shape)

    # qf1=[]
    # qf2=[]
    # qf1.extend(np.array(qua_data).mean(axis=1))
    # for i in range(len(qua_data)):
    #     qf2.append(qua_data[i][-1]-qua_data[i][0])
    #     qf2.append(qua_data[i][-1] - qua_data[i][0])
    # qf1.extend(np.array(qua_data).mean(axis=1))

    # 欧拉角特征
    # print('siyuanshu:',np.array(qua_data).shape)
    Euler_angle = []
    for i in range(39):
        r = math.atan2(2 * (qua_data[0][i] * qua_data[1][i] + qua_data[2][i] * qua_data[3][i]),
                       1 - 2 * (qua_data[1][i] * qua_data[1][i] + qua_data[2][i] * qua_data[2][i]))
        p = math.asin(2 * (qua_data[0][i] * qua_data[2][i] - qua_data[3][i] * qua_data[1][i]))
        y = math.atan2(2 * (qua_data[0][i] * qua_data[3][i] + qua_data[1][i] * qua_data[2][i]),
                       1 - 2 * (qua_data[2][i] * qua_data[2][i] + qua_data[3][i] * qua_data[3][i]))
        Euler_angle.append([r / math.pi * 180, p / math.pi * 180, y / math.pi * 180])

    sub_ea = [Euler_angle[38][0] - Euler_angle[0][0], Euler_angle[38][1] - Euler_angle[0][1],
              Euler_angle[38][2] - Euler_angle[0][2]]
    # print(sub_ea)

    feature2 = np.array(sub_ea)
    feature1 = np.transpose(np.array([f1, f2, f3]))
    # feature = np.transpose(np.array([f0,f7,f8,f9]))
    # print(feature.shape)

    return feature1, feature2

