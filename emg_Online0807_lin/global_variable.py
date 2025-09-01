import array
import threading

class GlobalVariation:
    def __init__(self):
        self.emg_rawdata = []
        self.quaternion = []
        self.qua_plotdata = []
        self.emg_plotdata = []
        self.window_num_list = []
        self.now_ea = []
        for i in range(100):
            self.window_num_list.append(0)
        for i in range(8):
            self.emg_rawdata.append(array.array('i'))
            self.emg_plotdata.append(array.array('i', [0]*650))
        for i in range(4):
            self.quaternion.append(array.array('f'))
            self.qua_plotdata.append(array.array('f', [0]*650))
        self.test_data = []
        self.test_qua = []
        for i in range(8):
            self.test_data.append([ ])
        for i in range(4):
            self.test_qua.append([ ])

        self.zoom_scale = 1
        self.zoom_step = 0.05  # 缩放步长
        self.zoom_max = 2  # 缩放最大值
        self.zoom_min = 0.2  # 缩放最小值
        self.pixmapItem = None
        self.control_index = 0
        self.act_flag = 0 #激活标志
        self.jx_flag = 0 #静息标志
        self.jh_flag = 0 #激活标志
        self.ea_flag = 0 #拖拽标志
        self.cs = 0
        self.cs_flag = 0
        self.training_flag = 0
        self.updating_flag = 0
        self.gesture_flag = 0
        self.zanting_flag = 0
        self.transfer_flag = 0
        self.demo_flag = 0
        self.imu_flag = 0
        self.model = []
        self.vote = []
        self.window_len = 160
        self.bufsize = 384
        self.mean_window_num = 0
        self.gesture_name = ['wo_quan', 'zhang_shou', 'shen_wan', 'qu_wan', 'rao_pian']#,,'drag_gesture','chi_pian',

        self.lock_plotdata = threading.Lock() # 用于锁绘图数据
        self.lock_testdata = threading.Lock() # 用于锁测试数据
        self.lock_traindata = threading.Lock() # 用于锁训练数据

        self.correct_num = 0
        self.total_num = 0
        self.correct_rate = 0
        self.target_gesture = '静息'
        self.ex_IP = '192.168.0.001'
        #实时更新界面参数
        self.subject_name = None
        self.subjects_list = ['cxLi', 'gaogu', 'liyao','lxj']  # 存放已有用户列表, 'zhangxuan'
        self.model_type = 'DSAN'
        self.model_list = ['DSAN']
        self.target_gesture = '静息'

        self.source_loader = None
        self.test_samples = None


