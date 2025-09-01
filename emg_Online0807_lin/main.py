import sys

sys.setrecursionlimit(5000)

from PyQt5.QtWidgets import QApplication #, QWidget, QMainWindow
from PyQt5.QtCore import Qt
# from Windows import mymain_window
# from mode_Window import Ui_mode_window
from mode_Window import mode_window


if __name__ == '__main__':
    print('current path:', sys.path[0])
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling),
    app = QApplication(sys.argv)
    mymain_window = mode_window()
    mymain_window.show()
    sys.exit(app.exec())


 

# import sys
# from PyQt5.QtWidgets import QApplication,QMainWindow
# # from Ui_EMG_Window import Ui_Dialog  #导入你写的界面类
# import Ui_Main_Window
# from Ui_Main_Window import Ui_MainWindow#, QComboBoxDemo  #导入你写的界面类
# from Windows import Main_window
 

# # class Main_window(QMainWindow,Ui_MainWindow): #这里也要记得改
# #     def __init__(self,parent =None):
# #         super(QMainWindow,self).__init__()
# #         self.ui = Ui_Main_Window.Ui_MainWindow()
# #         self.ui.setupUi(self)
#         # self.setupUi(self)
 
# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     myWin = Main_window()
#     myWin.show()
#     # main = QComboBoxDemo()
#     # main.show()
#     sys.exit(app.exec_())    

# if __name__ == '__main__':
#     app = QApplication(sys.argv)

#     sys.exit(app.exec_())

