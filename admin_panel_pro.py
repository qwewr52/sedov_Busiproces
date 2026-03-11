import sys
import db_manager
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QTabWidget, QLabel, QLineEdit, QMessageBox)
from PyQt6.QtCore import Qt

class AdminApp(QWidget):
    def __init__(self):
        super().__init__()
        db_manager.init_db()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Управление Складом (PyQt6 Full)')
        self.resize(1000, 700)
        
        main_layout = QVBoxLayout()
        self.tabs = QTabWidget()

        # --- ВКЛАДКА 1: Управление ---
        self.tab_manage = QWidget()
        manage_layout = QVBoxLayout()

        # Поля ввода
        input_layout = QHBoxLayout()
        self.inp_name = QLineEdit(placeholderText="Название")
        self.inp_price = QLineEdit(placeholderText="Цена")
        self.inp_stock = QLineEdit(placeholderText="Кол-во")
        self.inp_expiry = QLineEdit(placeholderText="Срок (дн)")
        
        btn_add = QPushButton("➕ Добавить товар")
        btn_add.clicked.connect(self.add_item)
        
        input_layout.addWidget(self.inp_name)
        input_layout.addWidget(self.inp_price)
        input_layout.addWidget(self.inp_stock)
        input_layout.addWidget(self.inp_expiry)
        input_layout.addWidget(btn_add)
        manage_layout.addLayout(input_layout)

        # Таблица
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Цена', 'Склад', 'Срок'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        manage_layout.addWidget(self.table)

        # Кнопки под таблицей
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Обновить таблицу")
        btn_refresh.clicked.connect(self.load_data)
        btn_delete = QPushButton("🗑 Удалить выбранное")
        btn_delete.setStyleSheet("color: red;")
        btn_delete.clicked.connect(self.delete_item)
        
        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_delete)
        manage_layout.addLayout(btn_layout)
        
        self.tab_manage.setLayout(manage_layout)

        # --- ВКЛАДКА 2: Аналитика ---
        self.tab_analytics = QWidget()
        analytics_layout = QVBoxLayout()
        
        self.fig = plt.figure()
        self.canvas = FigureCanvas(self.fig)
        analytics_layout.addWidget(self.canvas)
        
        btn_chart = QPushButton("📊 Обновить график дефицита")
        btn_chart.clicked.connect(self.draw_chart)
        analytics_layout.addWidget(btn_chart)
        
        self.tab_analytics.setLayout(analytics_layout)

        # Сборка
        self.tabs.addTab(self.tab_manage, "Склад")
        self.tabs.addTab(self.tab_analytics, "Аналитика")
        main_layout.addWidget(self.tabs)
        self.setLayout(main_layout)
        
        self.load_data()

    def load_data(self):
        rows = db_manager.get_active_products()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                # Подсветка критических остатков (столбец 3 - stock)
                if j == 3 and int(val) < 10:
                    item.setBackground(Qt.GlobalColor.yellow)
                self.table.setItem(i, j, item)

    def add_item(self):
        try:
            name = self.inp_name.text()
            price = float(self.inp_price.text())
            stock = int(self.inp_stock.text())
            expiry = int(self.inp_expiry.text())
            
            if not name: raise ValueError("Нет имени")
            
            db_manager.add_product(name, price, stock, expiry)
            self.load_data()
            # Очистка полей
            self.inp_name.clear()
            self.inp_price.clear()
            self.inp_stock.clear()
            self.inp_expiry.clear()
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Проверьте корректность введенных данных!")

    def delete_item(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите строку для удаления!")
            return
        
        p_id = self.table.item(row, 0).text()
        db_manager.delete_product(p_id)
        self.load_data()

    def draw_chart(self):
        data = db_manager.get_active_products()
        # Сортируем и берем топ-7 товаров, которых меньше всего
        data.sort(key=lambda x: x['stock'])
        top_data = data[:7]

        names = [x['name'] for x in top_data]
        stocks = [x['stock'] for x in top_data]

        self.fig.clear()
        ax = self.fig.add_subplot(111)
        colors = ['red' if s < 10 else 'blue' for s in stocks]
        ax.bar(names, stocks, color=colors)
        ax.set_title("Товары с минимальным остатком")
        ax.set_ylabel("Штук на складе")
        self.canvas.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = AdminApp()
    ex.show()
    sys.exit(app.exec())