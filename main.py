import os
import hashlib
from datetime import datetime

# Имена файлов
USERS_FILE = "users.txt"
MENU_FILE = "menu.txt"
ORDERS_FILE = "orders.txt"

# Роли
ROLES = ["client", "admin", "courier"]

# Статусы заказа
STATUSES = ["created", "cooking", "delivering", "done"]


# ---------- Вспомогательные функции ----------

def read_lines(filename):
    """Читает файл и возвращает список строк"""
    if not os.path.exists(filename):
        return []
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def write_lines(filename, lines):
    """Записывает список строк в файл"""
    with open(filename, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def hash_password(password):
    """Хеширует пароль"""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_id():
    """Генерирует уникальный ID на основе времени"""
    return datetime.now().strftime("%Y%m%d%H%M%S%f")


# ---------- Работа с пользователями ----------

def register_user(username, password, role):
    """Регистрирует нового пользователя"""
    if role not in ROLES:
        print("Ошибка: неверная роль.")
        return False

    users = read_lines(USERS_FILE)
    for user in users:
        if user.split("|")[0] == username:
            print("Ошибка: пользователь с таким логином уже существует.")
            return False

    users.append(f"{username}|{hash_password(password)}|{role}")
    write_lines(USERS_FILE, users)
    print(f"Пользователь {username} успешно зарегистрирован.")
    return True


def authenticate(username, password):
    """Проверяет логин и пароль, возвращает роль или None"""
    users = read_lines(USERS_FILE)
    password_hash = hash_password(password)
    for user in users:
        parts = user.split("|")
        if parts[0] == username and parts[1] == password_hash:
            return parts[2]
    return None


# ---------- Работа с меню ----------

def show_menu():
    """Выводит меню"""
    menu = read_lines(MENU_FILE)
    if not menu:
        print("Меню пустое.")
        return
    print("\n=== МЕНЮ ===")
    for i, item in enumerate(menu, 1):
        parts = item.split("|")
        print(f"{i}. {parts[0]} — {parts[1]} руб. ({parts[2]})")
    print()


def get_menu_item(index):
    """Возвращает блюдо по номеру"""
    menu = read_lines(MENU_FILE)
    if 1 <= index <= len(menu):
        return menu[index - 1]
    return None


def add_menu_item(name, price, category):
    """Добавляет блюдо в меню"""
    menu = read_lines(MENU_FILE)
    menu.append(f"{name}|{price}|{category}")
    write_lines(MENU_FILE, menu)
    print(f"Блюдо «{name}» добавлено в меню.")


# ---------- Работа с заказами ----------

def create_order(client, items):
    """Создаёт заказ"""
    if not items:
        print("Ошибка: заказ пустой.")
        return

    total = 0
    order_items = []
    for item_index in items:
        item = get_menu_item(item_index)
        if item is None:
            print(f"Ошибка: блюдо под номером {item_index} не найдено.")
            return
        parts = item.split("|")
        order_items.append(parts[0])
        total += float(parts[1])

    order_id = generate_id()
    orders = read_lines(ORDERS_FILE)
    order_str = f"{order_id}|{client}|{' ,'.join(order_items)}|{total:.2f}|created"
    orders.append(order_str)
    write_lines(ORDERS_FILE, orders)
    print(f"\nЗаказ #{order_id} создан.")
    print(f"Блюда: {', '.join(order_items)}")
    print(f"Сумма: {total:.2f} руб.")
    print(f"Статус: created\n")


def show_client_orders(client):
    """Показывает заказы клиента"""
    orders = read_lines(ORDERS_FILE)
    client_orders = [o for o in orders if o.split("|")[1] == client]
    if not client_orders:
        print("У вас пока нет заказов.")
        return
    print("\n=== ВАШИ ЗАКАЗЫ ===")
    for order in client_orders:
        parts = order.split("|")
        print(f"Заказ #{parts[0]}: {parts[2]} — {parts[3]} руб. — статус: {parts[4]}")
    print()


def show_all_orders():
    """Показывает все заказы (для админа и курьера)"""
    orders = read_lines(ORDERS_FILE)
    if not orders:
        print("Заказов пока нет.")
        return
    print("\n=== ВСЕ ЗАКАЗЫ ===")
    for order in orders:
        parts = order.split("|")
        print(f"Заказ #{parts[0]}: клиент {parts[1]} | {parts[2]} | {parts[3]} руб. | статус: {parts[4]}")
    print()


def change_order_status(order_id, new_status):
    """Меняет статус заказа"""
    if new_status not in STATUSES:
        print("Ошибка: неверный статус.")
        return

    orders = read_lines(ORDERS_FILE)
    updated = False
    for i, order in enumerate(orders):
        parts = order.split("|")
        if parts[0] == order_id:
            parts[4] = new_status
            orders[i] = "|".join(parts)
            updated = True
            break

    if updated:
        write_lines(ORDERS_FILE, orders)
        print(f"Статус заказа #{order_id} изменён на «{new_status}».")
    else:
        print("Ошибка: заказ не найден.")


# ---------- Меню по ролям ----------

def client_menu(username):
    """Меню клиента"""
    while True:
        print("\n=== МЕНЮ КЛИЕНТА ===")
        print("1. Просмотреть меню")
        print("2. Создать заказ")
        print("3. Мои заказы")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == "1":
            show_menu()
        elif choice == "2":
            show_menu()
            items = input("Введите номера блюд через пробел: ").split()
            items = [int(i) for i in items if i.isdigit()]
            create_order(username, items)
        elif choice == "3":
            show_client_orders(username)
        elif choice == "0":
            break
        else:
            print("Неверный выбор.")


def admin_menu(username):
    """Меню администратора"""
    while True:
        print("\n=== МЕНЮ АДМИНИСТРАТОРА ===")
        print("1. Просмотреть меню")
        print("2. Добавить блюдо")
        print("3. Просмотреть все заказы")
        print("4. Изменить статус заказа")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == "1":
            show_menu()
        elif choice == "2":
            name = input("Название блюда: ")
            price = input("Цена: ")
            category = input("Категория: ")
            add_menu_item(name, price, category)
        elif choice == "3":
            show_all_orders()
        elif choice == "4":
            order_id = input("Введите ID заказа: ")
            print("Доступные статусы:", ", ".join(STATUSES))
            status = input("Новый статус: ")
            change_order_status(order_id, status)
        elif choice == "0":
            break
        else:
            print("Неверный выбор.")


def courier_menu(username):
    """Меню курьера"""
    while True:
        print("\n=== МЕНЮ КУРЬЕРА ===")
        print("1. Просмотреть все заказы")
        print("2. Изменить статус заказа")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == "1":
            show_all_orders()
        elif choice == "2":
            order_id = input("Введите ID заказа: ")
            print("Доступные статусы:", ", ".join(STATUSES))
            status = input("Новый статус: ")
            change_order_status(order_id, status)
        elif choice == "0":
            break
        else:
            print("Неверный выбор.")


# ---------- Главный цикл ----------

def main():
    """Главная функция"""
    # Создаём файлы, если их нет
    for filename in [USERS_FILE, MENU_FILE, ORDERS_FILE]:
        if not os.path.exists(filename):
            write_lines(filename, [])

    # Создаём администратора по умолчанию
    if not read_lines(USERS_FILE):
        register_user("admin", "admin123", "admin")

    print("=== СЕРВИС ДОСТАВКИ ЕДЫ ===")

    while True:
        print("\n1. Вход")
        print("2. Регистрация")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == "1":
            username = input("Логин: ")
            password = input("Пароль: ")
            role = authenticate(username, password)
            if role is None:
                print("Неверный логин или пароль.")
            elif role == "client":
                client_menu(username)
            elif role == "admin":
                admin_menu(username)
            elif role == "courier":
                courier_menu(username)

        elif choice == "2":
            username = input("Логин: ")
            password = input("Пароль: ")
            print("Роли:", ", ".join(ROLES))
            role = input("Роль: ")
            register_user(username, password, role)

        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неверный выбор.")


if __name__ == "__main__":
    main()