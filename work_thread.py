from PyQt5.QtCore import QThread, pyqtSignal
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from main import MainWindow
class WorkThread(QThread):
    finished = pyqtSignal(int, str)
    status = pyqtSignal(int, int, str)
    log = pyqtSignal(str)
    def __init__(self, row: int, task: str, main_window: 'MainWindow'):
        super().__init__()
        self.row = row
        self.task = task
        self.main_window = main_window
        self.delay = self.main_window.main.spDelay.value()
    def run(self):
        
        self.log.emit(f"[{self.main_window.model_table.item(self.row, 0).text()}] Bắt đầu thực hiện nhiệm vụ: "+self.task)
        for i in range(self.delay):
            self.status.emit(self.row, 2, f"Đang thực hiện {self.task} random: {i}")
            self.sleep(1)