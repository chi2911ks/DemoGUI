
import sys
from typing import Dict
import uuid
from GUI.main_window_ui import Ui_MainWindow
from PyQt5.QtWidgets import QMainWindow, QApplication, QFileDialog, QLineEdit, QCheckBox, QSpinBox, QDoubleSpinBox, QLabel, QComboBox, QMessageBox, QDialog, QPlainTextEdit, QRadioButton, QWidget, QListView, QPushButton, QHeaderView
from PyQt5.QtCore    import  pyqtSlot, QTimer, QEventLoop, QSemaphore, Qt, QSize
from PyQt5.QtGui     import QStandardItemModel, QStandardItem, QIcon, QFont
from utils.adb import get_devices
from work_thread import WorkThread
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.main = Ui_MainWindow()
        self.main.setupUi(self)
        self.__init_table_view()
        self.show()
        self.__list_thread: Dict[str, WorkThread] = {}
    def __init_table_view(self):
        self.column_labels = ["emulator", "Chọn nhiệm vụ", "Trạng thái", "#"]
        self.model_table   = QStandardItemModel(0, len(self.column_labels))
        self.model_table.setHorizontalHeaderLabels(self.column_labels)
        self.main.tableView.setModel(self.model_table)
        self.main.tableView.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.main.tableView.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.main.tableView.setColumnWidth(2, 300)
        self.main.tableView.setColumnWidth(3, 100)
        self.load_devices()
    def load_devices(self):
        self.model_table.setRowCount(0)
        for emulator in get_devices():
            row = self.insertRow()
            self.create_button_combobox(row)
            task_id = str(uuid.uuid4())
            self.model_table.setData(self.model_table.index(row, 0), task_id, Qt.UserRole)
            self.set_text_table(row, 0, emulator)
            self.set_text_table(row, 2, "Chưa bắt đầu")
    @pyqtSlot()
    def on_btnLoadDevices_clicked(self):
        self.load_devices()
    @pyqtSlot(int, int, str)
    def set_text_table(self, row: int, col: int, text: str):
        text = str(text)
        item = self.model_table.item(row, col)
        if item is None:
            self.model_table.setItem(row, col, QStandardItem(text))
        else:
            item.setText(text)
    def insertRow(self):
        row = self.model_table.rowCount()
        self.model_table.insertRow(row)
        return row
    @pyqtSlot(str)
    def appendLog(self, new_text: str):
        self.main.logEdit.appendPlainText(new_text)
    def create_button_combobox(self, row):
        button = QPushButton("Bắt đầu")
        button.clicked.connect(lambda checked, r=row: self.handle_button_click(r))
        self.main.tableView.setIndexWidget(self.model_table.index(row, 3), button)
        combo = QComboBox()
        combo.addItems(["Nhiệm vụ 1", "Nhiệm vụ 2", "Nhiệm vụ 3"])
        self.main.tableView.setIndexWidget(self.model_table.index(row, 1), combo)
    def handle_button_click(self, row):
        button: QPushButton = self.main.tableView.indexWidget(self.model_table.index(row, 3))
        combo: QComboBox = self.main.tableView.indexWidget(self.model_table.index(row, 1))
        task_id = self.model_table.data(self.model_table.index(row, 0), Qt.UserRole)
        
        if button.text() == "Bắt đầu":
            button.setText("Kết thúc")
            print("Bắt đầu task_id:", task_id)
            self.__list_thread[task_id] = WorkThread(row, combo.currentText(), self)
            self.__list_thread[task_id].status.connect(self.set_text_table)
            self.__list_thread[task_id].log.connect(self.appendLog)
            self.__list_thread[task_id].start()
        else:
            print("Kết thúc task_id:", task_id)
            button.setText("Bắt đầu")
            thread = self.__list_thread.get(task_id)
            if thread:
                thread.terminate()
                del self.__list_thread[task_id]
  
    def closeEvent(self, event):
        for thread in self.__list_thread.values():
            thread.terminate()
        super().closeEvent(event)
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())