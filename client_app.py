import sys
import db_manager
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QLabel, QMessageBox)

class ClientApp(QWidget):
    def __init__(self):
        super().__init__()
        self.cart = [] # Список кортежей (id, name, price)
        self.initUI()
        self.load_products()

    def initUI(self):
        self.setWindowTitle('🛒 E-Grocery Store')
        self.resize(900, 500)
        
        main_layout = QHBoxLayout()

        # --- ЛЕВАЯ ЧАСТЬ: ВИТРИНА ---
        shop_layout = QVBoxLayout()
        shop_layout.addWidget(QLabel("📦 ВИТРИНА:"))
        
        self.table_shop = QTableWidget(0, 3)
        self.table_shop.setHorizontalHeaderLabels(['ID', 'Товар', 'Цена'])
        self.table_shop.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table_shop.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        shop_layout.addWidget(self.table_shop)
        
        btn_add = QPushButton("Добавить в корзину ➡️")
        btn_add.clicked.connect(self.add_to_cart)
        shop_layout.addWidget(btn_add)

        # --- ПРАВАЯ ЧАСТЬ: КОРЗИНА ---
        cart_layout = QVBoxLayout()
        cart_layout.addWidget(QLabel("🛒 КОРЗИНА:"))
        
        self.table_cart = QTableWidget(0, 2)
        self.table_cart.setHorizontalHeaderLabels(['Товар', 'Цена'])
        self.table_cart.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cart_layout.addWidget(self.table_cart)
        
        self.lbl_total = QLabel("Итого: 0 руб.")
        self.lbl_total.setStyleSheet("font-size: 16px; font-weight: bold;")
        cart_layout.addWidget(self.lbl_total)
        
        btn_layout = QHBoxLayout()
        btn_clear = QPushButton("❌ Очистить")
        btn_clear.clicked.connect(self.clear_cart)
        btn_buy = QPushButton("✅ Оплатить")
        btn_buy.setStyleSheet("background-color: #4CAF50; color: white;")
        btn_buy.clicked.connect(self.checkout)
        
        btn_layout.addWidget(btn_clear)
        btn_layout.addWidget(btn_buy)
        cart_layout.addLayout(btn_layout)

        main_layout.addLayout(shop_layout, 2)
        main_layout.addLayout(cart_layout, 1)
        self.setLayout(main_layout)

    def load_products(self):
        products = db_manager.get_active_products()
        self.table_shop.setRowCount(len(products))
        for i, p in enumerate(products):
            self.table_shop.setItem(i, 0, QTableWidgetItem(str(p['id'])))
            self.table_shop.setItem(i, 1, QTableWidgetItem(p['name']))
            self.table_shop.setItem(i, 2, QTableWidgetItem(str(p['price'])))

    def add_to_cart(self):
        row = self.table_shop.currentRow()
        if row < 0: return
        
        p_id = int(self.table_shop.item(row, 0).text())
        p_name = self.table_shop.item(row, 1).text()
        p_price = float(self.table_shop.item(row, 2).text())
        
        self.cart.append((p_id, p_name, p_price))
        self.update_cart_ui()

    def update_cart_ui(self):
        self.table_cart.setRowCount(len(self.cart))
        total = 0
        for i, item in enumerate(self.cart):
            self.table_cart.setItem(i, 0, QTableWidgetItem(item[1])) # Name
            self.table_cart.setItem(i, 1, QTableWidgetItem(str(item[2]))) # Price
            total += item[2]
        self.lbl_total.setText(f"Итого: {total} руб.")

    def clear_cart(self):
        self.cart = []
        self.update_cart_ui()

    def checkout(self):
        if not self.cart:
            QMessageBox.warning(self, "Пусто", "Корзина пуста!")
            return
        
        # Собираем только ID для базы данных
        ids_to_buy = [item[0] for item in self.cart]
        success = db_manager.process_purchase(ids_to_buy)
        
        if success:
            QMessageBox.information(self, "Успех", "Спасибо за покупку!")
            self.clear_cart()
            self.load_products() # Обновляем остатки на витрине
        else:
            QMessageBox.critical(self, "Ошибка", "Один из товаров закончился на складе во время оформления!")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = ClientApp()
    ex.show()
    sys.exit(app.exec())