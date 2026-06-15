STYLESHEET = """
/* style.qss - Минималистичная темная тема в стиле Кинопоиск */

/* ГЛОБАЛЬНЫЕ СТИЛИ */
* {
    font-family: 'Segoe UI', 'Arial', sans-serif;
    margin: 0 35px;
}

QMainWindow, QDialog {
    background-color: #121212;
}

/* БАЗОВЫЕ КОНТЕЙНЕРЫ */
QWidget {
    background-color: transparent;
    padding: 10px;
}

QFrame {
    background-color: #1e1e1e;
    border-radius: 8px;
}

/* СКРОЛЛБАРЫ */
QScrollBar:vertical {
    background: #2a2a2a;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #e50914;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #ff0a1a;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* КНОПКИ */
QPushButton {
    background-color: #e50914;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 6px 16px;
    font-size: 20px;
    font-weight: 600;
    width: 200px;
    max-width: 200px;
    height: 50px;
    margin:0 50px;
}

QPushButton:hover {
    background-color: #ff0a1a;
}

QPushButton:pressed {
    background-color: #b20710;
}

/* ПОЛЯ ВВОДА */
QLineEdit, QSpinBox, QComboBox {
    background-color: #2a2a2a;
    border: 1px solid #3d3d3d;
    border-radius: 4px;
    padding: 6px;
    color: #ffffff;
    font-size: 22px;
}

QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
    border-color: #e50914;
}

QLineEdit::placeholder {
    color: #808080;
}

/* ВКЛАДКИ С УВЕЛИЧЕННЫМИ ПАДДИНГАМИ */
QTabWidget::pane {
    background-color: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #2a2a2a;
    color: #cccccc;
    padding: 12px 28px;
    margin-right: 2px;
    font-size: 13px;
}

QTabBar::tab:selected {
    background-color: #1a1a1a;
    color: #e50914;
    border-bottom: 2px solid #e50914;
}

QTabBar::tab:hover {
    background-color: #3d3d3d;
}

/* СПИСКИ С УВЕЛИЧЕННЫМИ ПАДДИНГАМИ И СЕТКОЙ 2 КОЛОНКИ */
QListWidget {
    border: 1px solid #3d3d3d;
    border-radius: 4px;
    padding: 8px;
    color: #ffffff;
    outline: none;
}

QListWidget::item {
    padding: 0;
    margin: 10px auto;
    border-radius: 4px;
}

QListWidget::item:hover {
    border: 2px solid #e50914;
    background-color: transparent;
}

QListWidget::item:selected {
    background-color: #e50914;
}

/* ЛЕЙБЛЫ */
QLabel {
    color: #e0e0e0;
    font-size: 18px;
}

QLabel#title {
    font-size: 18px;
    font-weight: bold;
    color: #ffffff;
}

QLabel#price, QLabel#total {
    color: #ffffff;
    font-size: 18px;
    font-weight: bold;
}

/* КАРТОЧКИ ФИЛЬМОВ ДЛЯ СЕТКИ 2 КОЛОНКИ */
QListWidget::item {
    margin: 0 auto;
    min-height: 260px;
    min-width: 370px;
}

/* КАРТОЧКИ */
QFrame#productCard {
    border-radius: 8px;
    border: 1px solid #2a2a2a;
}

QFrame#productCard:hover {
    border-color: #e50914;
}

/* ПОСТЕРЫ - ФИКСИРОВАННЫЙ РАЗМЕР */
QLabel#poster, QLabel#posterSmall {
    width: 220px;
    height: 330px;
    margin: 0 auto;
    object-fit: cover;
    border-radius: 6px;
    border: 1px solid #2a2a2a;
}

/* ПРОКРУТКА */
QScrollArea {
    background-color: transparent;
    border: none;
}

/* СООБЩЕНИЯ */
QMessageBox {
    background-color: #1a1a1a;
}

/* ВЫПАДАЮЩИЕ СПИСКИ */
QComboBox::drop-down {
    border: none;
    width: 20px;
}

QComboBox::down-arrow {
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #e50914;
}

QComboBox QAbstractItemView {
    background-color: #2a2a2a;
    border: 1px solid #3d3d3d;
    selection-background-color: #e50914;
}

/* МЕНЮ */
QMenuBar {
    background-color: #1a1a1a;
    color: #e0e0e0;
}

QMenuBar::item:selected {
    background-color: #e50914;
}

QMenu {
    background-color: #2a2a2a;
    border: 1px solid #3d3d3d;
}

QMenu::item:selected {
    background-color: #e50914;
}

/* ПОИСК */
QLineEdit#searchField {
    border-radius: 16px;
    padding: 6px 14px;
}

/* НАВИГАЦИЯ */
QPushButton#navButton {
    background-color: transparent;
    color: #e0e0e0;
}

QPushButton#navButton:hover {
    background-color: #2a2a2a;
}

/* КНОПКИ В КАРТОЧКАХ */
QPushButton#cardButton {
    border-radius: 16px;
    padding: 4px 12px;
    font-size: 11px;
}

/* ПОЛЕ КОЛИЧЕСТВА */
QSpinBox#quantitySpin {
    max-width: 70px;
}

/* СТАТУС БАР */
QStatusBar {
    background-color: #1a1a1a;
    color: #808080;
    border-top: 1px solid #2a2a2a;
}

/* АНИМАЦИИ */
QPushButton {
    transition: all 0.1s ease;
}

QPushButton:hover {
    transform: scale(1.01);
}

QPixMap {
    margin: 10px auto;
    padding: 2px;
    width: 230px;
    height: 340px;
    object-fit: cover;
}
"""