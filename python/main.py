#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import styles
import json
import requests
from PIL.ImageQt import ImageQt, Image

import qrcode
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QMessageBox, QDialog, QScrollArea, QFrame, QGridLayout, QSpinBox, QTabWidget
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtWebEngineWidgets import QWebEngineView

# ==================== КОНФИГУРАЦИЯ ====================
API_BASE_URL = "http://localhost:8080/api"  

class AppState:
    token = None
    user = None
    cart = []  # каждый элемент: {"type": "ticket"|"product", "id": int, "name": str, "price": float, "quantity": int, "image_url": str}

app_state = AppState()


# ==================== ОКНО АВТОРИЗАЦИИ ====================
class AuthDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Вход / Регистрация")
        self.setModal(True)
        self.setFixedSize(400, 300)

        layout = QVBoxLayout(self)
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)

        # Страница входа
        self.login_page = QWidget()
        login_layout = QVBoxLayout(self.login_page)
        self.login_email = QLineEdit()
        self.login_email.setPlaceholderText("Email")
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("Пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        login_btn = QPushButton("Войти")
        login_btn.clicked.connect(self.do_login)
        to_register_btn = QPushButton("Зарегистрироваться")
        to_register_btn.clicked.connect(lambda: self.stacked.setCurrentWidget(self.register_page))
        login_layout.addWidget(self.login_email)
        login_layout.addWidget(self.login_password)
        login_layout.addWidget(login_btn)
        login_layout.addWidget(to_register_btn)

        # Страница регистрации
        self.register_page = QWidget()
        reg_layout = QVBoxLayout(self.register_page)
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("Email")
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("Пароль")
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_confirm = QLineEdit()
        self.reg_confirm.setPlaceholderText("Повторите пароль")
        self.reg_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        reg_btn = QPushButton("Зарегистрироваться")
        reg_btn.clicked.connect(self.do_register)
        to_login_btn = QPushButton("Войти")
        to_login_btn.clicked.connect(lambda: self.stacked.setCurrentWidget(self.login_page))
        reg_layout.addWidget(self.reg_email)
        reg_layout.addWidget(self.reg_password)
        reg_layout.addWidget(self.reg_confirm)
        reg_layout.addWidget(reg_btn)
        reg_layout.addWidget(to_login_btn)

        self.stacked.addWidget(self.login_page)
        self.stacked.addWidget(self.register_page)

    def do_login(self):
        email = self.login_email.text().strip()
        password = self.login_password.text().strip()
        if not email or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        try:
            resp = requests.post(f"{API_BASE_URL}/login", json={"email": email, "password": password})
            if resp.status_code == 200:
                data = resp.json()
                app_state.token = data.get("token")
                app_state.user = data.get("user")
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", resp.json().get("error", "Неверные учётные данные"))
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось соединиться с сервером: {e}")

    def do_register(self):
        email = self.reg_email.text().strip()
        password = self.reg_password.text().strip()
        confirm = self.reg_confirm.text().strip()
        if not email or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните email и пароль")
            return
        if password != confirm:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return
        try:
            resp = requests.post(f"{API_BASE_URL}/register", json={"email": email, "password": password})
            if resp.status_code == 201:
                QMessageBox.information(self, "Успех", "Регистрация успешна. Теперь войдите.")
                self.stacked.setCurrentWidget(self.login_page)
                self.login_email.setText(email)
                self.login_password.clear()
            else:
                QMessageBox.warning(self, "Ошибка", resp.json().get("error", "Не удалось зарегистрироваться"))
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка сети: {e}")


# ==================== МОДЕЛЬ ПРОДУКТОВ ====================
# В реальном приложении данные получаем с бэкенда, здесь мок
PRODUCTS = [
    {"id": 1, "name": "Попкорн (малый)", "price": 150, "category": "Попкорн", "image_url": "🍿", "image_file": None},
    {"id": 2, "name": "Попкорн (большой)", "price": 250, "category": "Попкорн", "image_url": "🍿", "image_file": None},
    {"id": 3, "name": "Начос с сыром", "price": 200, "category": "Начос", "image_url": "🌮", "image_file": None},
    {"id": 4, "name": "Начос с сальсой", "price": 220, "category": "Начос", "image_url": "🌮", "image_file": None},
    {"id": 5, "name": "Кола 0.5л", "price": 120, "category": "Напитки", "image_url": "🥤", "image_file": None},
    {"id": 6, "name": "Кола 1л", "price": 180, "category": "Напитки", "image_url": "🥤", "image_file": None},
    {"id": 7, "name": "Спрайт 0.5л", "price": 120, "category": "Напитки", "image_url": "🥤", "image_file": None},
    {"id": 8, "name": "Вода 0.5л", "price": 80, "category": "Напитки", "image_url": "💧", "image_file": None},
]


# ==================== СТРАНИЦА ТРЕЙЛЕРА ====================
class TrailerPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.back_btn = QPushButton("К фильму")
        self.back_btn.clicked.connect(self.go_back)
        layout.addWidget(self.back_btn)

        self.web_view = QWebEngineView()
        layout.addWidget(self.web_view)

    def load_trailer(self, trailer_url, movie_title):
        html = f"""
        <!DOCTYPE html>
        <html>
          <body style="margin:0; padding:0; background:#000;">
            <iframe width="100%" height="100%"
                    src="{trailer_url}?autoplay=1&rel=0&controls=1&modestbranding=1&showinfo=0"
                    frameborder="0"
                    allow="autoplay; encrypted-media; fullscreen; picture-in-picture"
                    allowfullscreen>
            </iframe>
          </body>
        </html>
        """
        self.web_view.setHtml(html)

    def go_back(self):
        self.web_view.setHtml("")
        self.main_window.switch_to_movie(self.main_window.movie_page.current_movie_id)


# ==================== СТРАНИЦА КОРЗИНЫ ====================
class CartPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.title_label = QLabel("Корзина")
        self.title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(self.title_label)

        self.cart_list = QListWidget()
        layout.addWidget(self.cart_list)

        self.total_label = QLabel("Итого: 0 руб.")
        self.total_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(self.total_label)

        btn_layout = QHBoxLayout()
        self.clear_btn = QPushButton("Очистить корзину")
        self.clear_btn.clicked.connect(self.clear_cart)
        self.checkout_btn = QPushButton("Перейти к оплате")
        self.checkout_btn.clicked.connect(self.checkout)
        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.checkout_btn)
        layout.addLayout(btn_layout)

        self.back_btn = QPushButton("В каталог")
        self.back_btn.clicked.connect(main_window.switch_to_catalog)
        layout.addWidget(self.back_btn)

        self.refresh_cart()

    def refresh_cart(self):
        self.cart_list.clear()
        total = 0
        for idx, item in enumerate(app_state.cart):
            text = f"{item['name']} x{item['quantity']} = {item['price'] * item['quantity']} руб."
            self.cart_list.addItem(text)
            total += item['price'] * item['quantity']
        self.total_label.setText(f"Итого: {total} руб.")

    def clear_cart(self):
        app_state.cart.clear()
        self.refresh_cart()
        QMessageBox.information(self, "Корзина", "Корзина очищена")

    def checkout(self):
        if not app_state.cart:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста")
            return
        if not app_state.token:
            QMessageBox.warning(self, "Ошибка", "Для оплаты необходимо войти")
            return
        # Переходим на страницу оплаты
        self.main_window.switch_to_payment()


# ==================== СТРАНИЦА ОПЛАТЫ (QR-код) ====================
class PaymentPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.info_label = QLabel("Ваш заказ:")
        self.info_label.setFont(QFont("Arial", 12))
        layout.addWidget(self.info_label)

        self.qr_label = QLabel("QR-код для оплаты")
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.qr_label)

        self.status_label = QLabel("Ожидание оплаты...")
        layout.addWidget(self.status_label)

        self.back_btn = QPushButton("В корзину")
        self.back_btn.clicked.connect(lambda: main_window.switch_to_cart())
        layout.addWidget(self.back_btn)

    def generate_payment_qr(self):
        total = sum(item['price'] * item['quantity'] for item in app_state.cart)
        order_data = {
            "user_id": app_state.user.get("id") if app_state.user else None,
            "total": total,
            "items": app_state.cart,
            "timestamp": "2025-05-20T12:00:00"
        }
        qr_data = json.dumps(order_data, ensure_ascii=False)
        qr_img = qrcode.make(qr_data)
    
        # Убеждаемся, что это PIL Image
        if not isinstance(qr_img, Image.Image):
            # Если это не PIL Image, конвертируем
            from PIL import Image as PILImage
            qr_img = qr_img.get_image()  # для некоторых версий qrcode
    
        qimage = ImageQt(qr_img)
        pixmap = QPixmap.fromImage(qimage)
        scaled = pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio)
        self.qr_label.setPixmap(scaled)
    
        self.status_label.setText("Оплатите по QR-коду (симуляция).\nНажмите 'Подтвердить оплату'")
        self.confirm_btn = QPushButton("Подтвердить оплату (симуляция)")
        self.confirm_btn.clicked.connect(self.confirm_payment)
        self.layout().addWidget(self.confirm_btn)

    def confirm_payment(self):
        QMessageBox.information(self, "Оплата", "Оплата прошла успешно!")
        app_state.cart.clear()
        self.main_window.switch_to_catalog()


# ==================== СТРАНИЦА ПРОДУКТОВ (КИНО-ЕДА) ====================
class ProductsPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Группируем продукты по категориям
        categories = {}
        for p in PRODUCTS:
            cat = p['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(p)

        for cat, prods in categories.items():
            page = QWidget()
            grid = QGridLayout(page)
            row = 0
            col = 0
            for prod in prods:
                card = self.create_product_card(prod)
                grid.addWidget(card, row, col)
                col += 1
                if col >= 3:
                    col = 0
                    row += 1
            self.tabs.addTab(page, cat)

        self.back_btn = QPushButton("В каталог")
        self.back_btn.clicked.connect(main_window.switch_to_catalog)
        layout.addWidget(self.back_btn)

    def create_product_card(self, product):
        widget = QFrame()
        widget.setFrameShape(QFrame.Shape.Box)
        widget.setStyleSheet("border: 1px solid gray; margin: 5px; padding: 5px;")
        layout = QVBoxLayout(widget)

        # # Изображение (эмодзи или реальная картинка)
        # img_label = QLabel(product['image_url'])
        # img_label.setFont(QFont("Segoe UI Emoji", 40))
        # img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # layout.addWidget(img_label)

        name = QLabel(product['name'])
        name.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(name)

        price = QLabel(f"{product['price']} руб.")
        layout.addWidget(price)

        qty_layout = QHBoxLayout()
        qty_label = QLabel("Кол-во:")
        spin = QSpinBox()
        spin.setRange(1, 10)
        spin.setValue(1)
        qty_layout.addWidget(qty_label)
        qty_layout.addWidget(spin)
        layout.addLayout(qty_layout)

        add_btn = QPushButton("В корзину")
        add_btn.clicked.connect(lambda checked, p=product, s=spin: self.add_to_cart(p, s.value()))
        layout.addWidget(add_btn)

        return widget

    def add_to_cart(self, product, quantity):
        # Проверяем, есть ли уже такой товар в корзине
        for item in app_state.cart:
            if item['type'] == 'product' and item['id'] == product['id']:
                item['quantity'] += quantity
                QMessageBox.information(self, "Корзина", f"Добавлено ещё {quantity} шт. {product['name']}")
                return
        app_state.cart.append({
            "type": "product",
            "id": product['id'],
            "name": product['name'],
            "price": product['price'],
            "quantity": quantity,
            "image_url": product['image_url']
        })
        QMessageBox.information(self, "Корзина", f"{product['name']} добавлен в корзину")


# ==================== СТРАНИЦА ПРОФИЛЯ ====================
class ProfilePage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)

        self.fav_label = QLabel("Избранное:")
        self.fav_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(self.fav_label)

        self.favorites_list = QListWidget()
        layout.addWidget(self.favorites_list)

        self.back_btn = QPushButton("В каталог")
        self.back_btn.clicked.connect(main_window.switch_to_catalog)
        layout.addWidget(self.back_btn)

    def load_profile(self):
        if not app_state.token:
            return
        try:
            headers = {"Authorization": f"Bearer {app_state.token}"}
            resp = requests.get(f"{API_BASE_URL}/profile", headers=headers)
            if resp.status_code == 200:
                user = resp.json()
                self.info_label.setText(f"Email: {user['email']}\nРоль: {user.get('role', 'user')}")
            else:
                self.info_label.setText("Не удалось загрузить профиль")
        except Exception as e:
            self.info_label.setText(f"Ошибка: {e}")

        # Избранное
        try:
            headers = {"Authorization": f"Bearer {app_state.token}"}
            resp = requests.get(f"{API_BASE_URL}/favorites", headers=headers)
            if resp.status_code == 200:
                favorites = resp.json()
                self.favorites_list.clear()
                for movie in favorites:
                    self.favorites_list.addItem(movie.get('title', 'Без названия'))
        except:
            self.favorites_list.addItem("Ошибка загрузки")


# ==================== СТРАНИЦА ФИЛЬМА ====================
class MoviePage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.current_movie_id = None
        self.current_movie_title = ""
        self.trailer_url = ""
        self.ticket_price = 350  # цена билета, можно брать с бэкенда

        layout = QVBoxLayout(self)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.scroll.setWidget(self.content)
        layout.addWidget(self.scroll)

        self.title_label = QLabel()
        self.title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.content_layout.addWidget(self.title_label)

        self.poster_label = QLabel()
        self.poster_label.setStyleSheet("border: 1px solid gray; background: #2b2b2b;")
        self.content_layout.addWidget(self.poster_label)

        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.content_layout.addWidget(self.desc_label)

        self.rating_label = QLabel()
        self.content_layout.addWidget(self.rating_label)

        # Блок покупки билета
        ticket_layout = QHBoxLayout()
        ticket_layout.addWidget(QLabel("Количество билетов:"))
        self.ticket_spin = QSpinBox()
        self.ticket_spin.setRange(1, 10)
        ticket_layout.addWidget(self.ticket_spin)
        self.add_ticket_btn = QPushButton("В корзину")
        self.add_ticket_btn.clicked.connect(self.add_ticket_to_cart)
        ticket_layout.addWidget(self.add_ticket_btn)
        self.content_layout.addLayout(ticket_layout)

        self.trailer_btn = QPushButton("Смотреть трейлер")
        self.trailer_btn.clicked.connect(self.open_trailer)
        self.content_layout.addWidget(self.trailer_btn)

        self.fav_btn = QPushButton("В избранное")
        self.fav_btn.clicked.connect(self.add_to_favorites)
        self.content_layout.addWidget(self.fav_btn)

        self.back_btn = QPushButton("В каталог")
        self.back_btn.clicked.connect(main_window.switch_to_catalog)
        self.content_layout.addWidget(self.back_btn)

        self.content_layout.addStretch()

    def load_movie(self, movie_id):
        self.current_movie_id = movie_id
        try:
            resp = requests.get(f"{API_BASE_URL}/movies/{movie_id}")
            if resp.status_code == 200:
                movie = resp.json()
                self.current_movie_title = movie.get('title', 'Без названия')
                self.title_label.setText(self.current_movie_title)
                self.desc_label.setText(movie.get('description', 'Описание отсутствует'))
                self.rating_label.setText(f"⭐️ Рейтинг: {movie.get('rating', 0)}")
                self.trailer_url = movie.get('trailer_url', '')

                poster_url = movie.get('poster_url')
                if poster_url:
                    try:
                        pixmap = QPixmap()
                        pixmap.loadFromData(requests.get(poster_url).content)
                        scaled = pixmap.scaled(220, 330, Qt.AspectRatioMode.KeepAspectRatio)
                        self.poster_label.setPixmap(scaled)
                    except:
                        self.poster_label.setText("Нет постера")
                else:
                    self.poster_label.setText("Нет постера")
            else:
                self.title_label.setText("Ошибка загрузки фильма")
        except Exception as e:
            self.title_label.setText(f"Ошибка: {e}")

    def add_ticket_to_cart(self):
        quantity = self.ticket_spin.value()
        # Проверяем, есть ли уже билет на этот фильм в корзине
        for item in app_state.cart:
            if item['type'] == 'ticket' and item['id'] == self.current_movie_id:
                item['quantity'] += quantity
                QMessageBox.information(self, "Корзина", f"Добавлено ещё {quantity} билет(ов) на '{self.current_movie_title}'")
                return
        app_state.cart.append({
            "type": "ticket",
            "id": self.current_movie_id,
            "name": f"Билет на фильм: {self.current_movie_title}",
            "price": self.ticket_price,
            "quantity": quantity,
            "image_url": None
        })
        QMessageBox.information(self, "Корзина", f"{quantity} билет(ов) на '{self.current_movie_title}' добавлены в корзину")

    def open_trailer(self):
        if self.trailer_url:
            self.main_window.switch_to_trailer(self.trailer_url, self.current_movie_title)
        else:
            QMessageBox.information(self, "Трейлер", "Трейлер не доступен")

    def add_to_favorites(self):
        if not app_state.token:
            QMessageBox.warning(self, "Ошибка", "Необходимо войти")
            return
        try:
            headers = {"Authorization": f"Bearer {app_state.token}"}
            resp = requests.post(f"{API_BASE_URL}/favorites/{self.current_movie_id}", headers=headers)
            if resp.status_code in (200, 201):
                QMessageBox.information(self, "Избранное", "Фильм добавлен в избранное")
            else:
                QMessageBox.warning(self, "Ошибка", resp.json().get("error", "Не удалось добавить"))
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))


# ==================== СТРАНИЦА КАТАЛОГА ==-==================
class CatalogPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск фильмов...")
        self.search_input.textChanged.connect(self.load_movies)
        layout.addWidget(self.search_input)

        self.movies_list = QListWidget()
        self.movies_list.setIconSize(QSize(100, 150))
        self.movies_list.setSpacing(10)
        self.movies_list.itemClicked.connect(self.on_movie_clicked)
        layout.addWidget(self.movies_list)

        btn_layout = QHBoxLayout()
        self.cart_btn = QPushButton("🛒 Корзина")
        self.cart_btn.clicked.connect(main_window.switch_to_cart)
        self.profile_btn = QPushButton("👤 Мой профиль")
        self.profile_btn.clicked.connect(main_window.switch_to_profile)
        self.products_btn = QPushButton("🍿 Кино-еда")
        self.products_btn.clicked.connect(main_window.switch_to_products)
        btn_layout.addWidget(self.cart_btn)
        btn_layout.addWidget(self.profile_btn)
        btn_layout.addWidget(self.products_btn)
        layout.addLayout(btn_layout)

        self.load_movies()

    def load_movies(self):
        try:
            print("ishem")
            params = {"search": self.search_input.text()}
            resp = requests.get(f"{API_BASE_URL}/movies", params=params)
            if resp.status_code == 200:
                movies = resp.json()
                self.movies_list.clear()
                for movie in movies:
                    print(f"nashli {movie}")
                    item_widget = self._create_movie_widget(movie)
                    list_item = QListWidgetItem()
                    list_item.setSizeHint(item_widget.sizeHint())
                    list_item.setData(Qt.ItemDataRole.UserRole, movie.get('id'))
                    self.movies_list.addItem(list_item)
                    self.movies_list.setItemWidget(list_item, item_widget)
            else:
                self.movies_list.addItem("Ошибка загрузки каталога")
        except Exception as e:
            self.movies_list.addItem(f"Ошибка: {e}")

    def _create_movie_widget(self, movie):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)

        poster_label = QLabel()
        poster_url = movie.get('poster_url')
        if poster_url:
            try:
                pixmap = QPixmap()
                pixmap.loadFromData(requests.get(poster_url).content)
                scaled = pixmap.scaled(80, 120, Qt.AspectRatioMode.KeepAspectRatio)
                poster_label.setPixmap(scaled)
            except:
                poster_label.setText("нет фото")
        else:
            poster_label.setText("нет фото")
        layout.addWidget(poster_label)

        info_layout = QVBoxLayout()
        title = QLabel(movie.get('title', 'Без названия'))
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        year = QLabel(f"Год: {movie.get('release_year', '')}")
        rating = QLabel(f"⭐️ {movie.get('rating', 0)}")
        info_layout.addWidget(title)
        info_layout.addWidget(year)
        info_layout.addWidget(rating)
        layout.addLayout(info_layout)

        return widget

    def on_movie_clicked(self, item):
        movie_id = item.data(Qt.ItemDataRole.UserRole)
        if movie_id:
            self.main_window.switch_to_movie(movie_id)


# ==================== ГЛАВНОЕ ОКНО ====================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Онлайн-кинотеатр")
        self.resize(1200, 800)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.catalog_page = CatalogPage(self)
        self.movie_page = MoviePage(self)
        self.profile_page = ProfilePage(self)
        self.trailer_page = TrailerPage(self)
        self.cart_page = CartPage(self)
        self.products_page = ProductsPage(self)
        self.payment_page = PaymentPage(self)

        self.stacked_widget.addWidget(self.catalog_page)
        self.stacked_widget.addWidget(self.movie_page)
        self.stacked_widget.addWidget(self.profile_page)
        self.stacked_widget.addWidget(self.trailer_page)
        self.stacked_widget.addWidget(self.cart_page)
        self.stacked_widget.addWidget(self.products_page)
        self.stacked_widget.addWidget(self.payment_page)

        self.switch_to_catalog()

    def switch_to_catalog(self):
        self.catalog_page.load_movies()
        self.stacked_widget.setCurrentWidget(self.catalog_page)

    def switch_to_movie(self, movie_id):
        self.movie_page.load_movie(movie_id)
        self.stacked_widget.setCurrentWidget(self.movie_page)

    def switch_to_profile(self):
        if not app_state.token:
            self.show_auth()
        else:
            self.profile_page.load_profile()
            self.stacked_widget.setCurrentWidget(self.profile_page)

    def switch_to_trailer(self, trailer_url, movie_title):
        self.trailer_page.load_trailer(trailer_url, movie_title)
        self.stacked_widget.setCurrentWidget(self.trailer_page)

    def switch_to_cart(self):
        self.cart_page.refresh_cart()
        self.stacked_widget.setCurrentWidget(self.cart_page)

    def switch_to_products(self):
        self.stacked_widget.setCurrentWidget(self.products_page)

    def switch_to_payment(self):
        self.payment_page.generate_payment_qr()
        self.stacked_widget.setCurrentWidget(self.payment_page)

    def show_auth(self):
        auth = AuthDialog(self)
        if auth.exec() == QDialog.DialogCode.Accepted and app_state.token:
            self.switch_to_catalog()
        else:
            if not app_state.token:
                QMessageBox.information(self, "Гостевой режим", "Вы не авторизованы. Некоторые функции недоступны.")


# ==================== ЗАПУСК ====================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(styles.STYLESHEET)
    window = MainWindow()
    window.show()
    if not app_state.token:
        window.show_auth()
    sys.exit(app.exec())
