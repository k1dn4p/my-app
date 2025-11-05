import sys
from PyQt5.QtWidgets import QApplication, QLineEdit, QWidget, QVBoxLayout
from PyQt5.QtCore import Qt, QLocale

class MyWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.input_field = QLineEdit()
        layout = QVBoxLayout()
        layout.addWidget(self.input_field)
        self.setLayout(layout)
        self.input_field.returnPressed.connect(self.on_enter)

    def on_enter(self):
        text = self.input_field.text()
        print(f"입력된 텍스트: {text}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.installTranslator(QLocale.system()) # 로케일 설정
    window = MyWidget()
    window.show()
    sys.exit(app.exec_())