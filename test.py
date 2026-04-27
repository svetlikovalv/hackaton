# Импортируем необходимые инструменты из библиотеки Flask
from flask import Flask, jsonify, request
import random
import time

# Создаем наше приложение (наш "Мозг")
app = Flask(__name__)

# --- ЧАСТЬ 1: СИМУЛЯЦИЯ ДАННЫХ (НАШИ "ФЕЙКОВЫЕ" ПОКАЗАНИЯ) ---

# Здесь мы храним текущее состояние робота. 
# Пока робот не подключен, мы сами меняем эти цифры.
robot_state = {
    "speed": 0.0,       # Скорость (м/с)
    "battery": 100.0,   # Заряд аккумулятора (%)
    "angle": 0.0,       # Угол поворота (градусы)
    "distance": 0.0,    # Расстояние до препятствия (см)
    "set1": 0,          # Пользовательская настройка 1
    "set2": 0,          # Пользовательская настройка 2
    "set3": 0,          # Пользовательская настройка 3
    "set4": 0           # Пользовательская настройка 4
}

# Функция, которая немного меняет данные, чтобы они выглядели "живыми"
# Она будет запускаться автоматически в фоне
def simulate_robot_movement():
    while True:
        # Немного меняем скорость случайно (от -1 до 1 м/с)
        robot_state["speed"] = round(random.uniform(-1.0, 1.0), 2)
        
        # Батарея медленно садится
        if robot_state["battery"] > 0:
            robot_state["battery"] -= 0.01
            robot_state["battery"] = round(robot_state["battery"], 2)
            
        # Меняем угол поворота
        robot_state["angle"] = round(random.uniform(-180, 180), 2)
        
        # Меняем расстояние до препятствия (будто робот едет)
        robot_state["distance"] = round(random.uniform(10, 500), 2)
        
        # Ждем 1 секунду перед следующим обновлением
        time.sleep(1)

# Запускаем симуляцию в отдельном потоке, чтобы она не мешала серверу
import threading
thread = threading.Thread(target=simulate_robot_movement)
thread.daemon = True  # Поток закроется вместе с программой
thread.start()


# --- ЧАСТЬ 2: REST API (НАШИ КОМАНДЫ) ---

# 1. Команда: Получить все данные сразу (чтобы нарисовать робота на экране)
# Адрес: http://127.0.0.1:5000/api/status
@app.route('/api/status', methods=['GET'])
def get_status():
    # Возвращаем весь словарь robot_state в формате JSON
    return jsonify(robot_state)

# 2. Команда: Прочитать конкретный параметр (как в твоем примере GET /api/get?num=3)
# Но мы сделаем универсально. Например: /api/get?param=speed
@app.route('/api/get', methods=['GET'])
def get_specific_data():
    # Получаем из запроса имя параметра, который хочет пользователь
    param_name = request.args.get('param')
    
    # Если параметр есть в наших данных, возвращаем его
    if param_name in robot_state:
        return jsonify({param_name: robot_state[param_name]})
    else:
        # Если такого параметра нет, возвращаем ошибку
        return jsonify({"error": "Unknown parameter"}), 404

# 3. Команда: Установить значение (как в твоем примере GET /api/set?num=2&val=1000)
# Пример вызова: /api/set?param=set2&val=500
@app.route('/api/set', methods=['GET'])
def set_specific_data():
    param_name = request.args.get('param')
    value = request.args.get('val')
    
    # Проверяем, существует ли такой параметр и прислали ли значение
    if param_name in robot_state and value is not None:
        try:
            # Превращаем текст "500" в число 500.0
            robot_state[param_name] = float(value)
            return jsonify({"status": "OK", "message": f"{param_name} set to {value}"})
        except:
            return jsonify({"error": "Invalid value"}), 400
    else:
        return jsonify({"error": "Unknown parameter or missing value"}), 404

# 4. Команда: Получить текущие значения сеттеров (как в твоем примере)
# Адрес: http://127.0.0.1:5000/api/get_setters
@app.route('/api/get_setters', methods=['GET'])
def get_setters():
    # Выбираем только те поля, которые начинаются на 'set'
    setters = {k: v for k, v in robot_state.items() if k.startswith('set')}
    return jsonify(setters)


# --- ЧАСТЬ 3: ЗАПУСК СЕРВЕРА ---

if __name__ == '__main__':
    # Запускаем сервер на адресе 127.0.0.1 (это твой собственный компьютер)
    # Порт 5000 — это "дверь", через которую будут стучаться браузеры
    print("Сервер запущен! Открой в браузере: http://127.0.0.1:5000/api/status")
    app.run(host='127.0.0.1', port=5000, debug=True)