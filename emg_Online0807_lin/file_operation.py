# coding:utf-8
from PyQt5 import QtCore, QtWidgets, QtGui
import Ui_Main_Window

import os
import datetime
import glob
import numpy as np

import sys
sys.path.append("d:\\sEMG_HGRNEW")

from emg_Online0807_lin.global_variable import GlobalVariation

YEAR_TAG = datetime.datetime.now().strftime('%Y')
TIMESTAMP_TAG = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')

BASE_DIR = os.path.dirname(__file__)
DATA_ROOT = os.path.join(BASE_DIR, "data_repository")
MODEL_ROOT = os.path.join(BASE_DIR, "pretrained_models")


def _ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def _sanitize_name(name: str) -> str:
    clean = name.strip() if name else "default_user"
    return "".join(c for c in clean if c.isalnum() or c in ("_", "-"))


def list_models(subject_name: str = None):
    prefix = _sanitize_name(subject_name) if subject_name else ""
    pattern = f"{prefix}_*.pkl" if prefix else "*.pkl"
    paths = glob.glob(os.path.join(MODEL_ROOT, pattern))
    paths.sort(key=os.path.getmtime, reverse=True)
    return [os.path.basename(p) for p in paths]


class save_rawdata():
    def __init__(self, gv):
        self.subject_name = _sanitize_name(gv.subject_name)
        self.subject_dir = os.path.join(DATA_ROOT, self.subject_name)
        self.raw_dir = os.path.join(self.subject_dir, "raw")
        self.qua_dir = os.path.join(self.subject_dir, "qua")
        self.feature_dir = os.path.join(self.subject_dir, "feature")
        for folder in [self.subject_dir, self.raw_dir, self.qua_dir, self.feature_dir]:
            _ensure_dir(folder)
        _ensure_dir(MODEL_ROOT)
        print("subject_name:", gv.subject_name)

    def _file_name(self, prefix: str, gesture: int):
        return f"{YEAR_TAG}_{prefix}_g{gesture}_{self.subject_name}_{TIMESTAMP_TAG}.npy"

    # 训练
    def save_emg(self, gesture, act_data):
        np.save(os.path.join(self.raw_dir, self._file_name("raw", gesture)), act_data)

    #存特征
    def save_feature(self, gesture, feature):
        np.save(os.path.join(self.feature_dir, self._file_name("feature", gesture)), feature)

    def save_qua(self, gesture, qua):
        np.save(os.path.join(self.qua_dir, self._file_name("qua", gesture)), qua)


class load_file():
    #读取训练集
    def __init__(self, subject_name):
        self.subject_name = _sanitize_name(subject_name)
        self.subject_dir = os.path.join(DATA_ROOT, self.subject_name)
        self.raw_dir = os.path.join(self.subject_dir, "raw")
        self.qua_dir = os.path.join(self.subject_dir, "qua")
        print("subject_name:",self.subject_name)

    def _collect_by_gesture(self, directory: str, keyword: str):
        gesture_map = {}
        for path in glob.glob(os.path.join(directory, f"*{keyword}*.npy")):
            base = os.path.basename(path)
            if "g" in base:
                try:
                    gesture = int(base.split("g")[1].split("_")[0])
                except (ValueError, IndexError):
                    continue
            else:
                gesture = 0
            gesture_map.setdefault(gesture, []).append(path)
        return gesture_map

    def _load_grouped(self, directory: str, keyword: str):
        grouped = self._collect_by_gesture(directory, keyword)
        data = []
        for gesture in sorted(grouped.keys()):
            gesture_samples = []
            for file_path in sorted(grouped[gesture]):
                gesture_samples.append(np.load(file_path, allow_pickle=True).tolist())
            data.append(gesture_samples)
        return data

    def load_feature_file(self):
        features = []
        labels = []
        feature_groups = self._collect_by_gesture(os.path.join(self.subject_dir, "feature"), "feature")
        if not feature_groups:
            return [], []
        for gesture in sorted(feature_groups.keys()):
            for file_path in sorted(feature_groups[gesture]):
                cs = np.load(file_path, allow_pickle=True).tolist()
                labels.extend([gesture] * len(cs))
                features.extend(cs)
        print('training_sample_num:', len(labels))
        return features, labels

    # 读取原始数据
    def load_rawdata_file(self):
        if not os.path.exists(self.raw_dir) or not os.path.exists(self.qua_dir):
            return [], []
        act_data = self._load_grouped(self.raw_dir, "raw")
        qua_data = self._load_grouped(self.qua_dir, "qua")
        if not act_data or not qua_data:
            return [], []
        return act_data, qua_data
