from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import os

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates')


def read_template(filename):
    """Чтение HTML-файла через контекстный менеджер."""
    filepath = os.path.join(TEMPLATES_DIR, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


class RequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        """Обработка GET-запросов с маршрутизацией."""
        path = self.path.split('?')[0]  # Убираем query параметры

        # Маршрутизация
        if path == '/' or path == '/index':
            self.send_page('index.html')
        elif path == '/catalog':
            self.send_page('catalog.html')
        elif path == '/category' or path.startswith('/category/'):
            self.send_page('category.html')
        elif path == '/contacts':
            self.send_page('contacts.html')
        else:
            # Страница не найдена - 404
            self.send_error_page(404, '404.html')

    def do_POST(self):
        """Принимаем POST-запрос и выводим данные в консоль."""
        path = self.path.split('?')[0]

        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')

        # Парсим данные формы
        parsed_data = parse_qs(post_data)

        print("=" * 40)
        print("POST-запрос получен!")
        print(f"Путь: {self.path}")
        print(f"Данные: {parsed_data}")
        for key, value in parsed_data.items():
            print(f"  {key}: {value[0]}")
        print("=" * 40)

        # Возвращаем страницу контактов с подтверждением
        if path == '/contacts':
            self.send_page('contacts.html')
        else:
            self.send_page('contacts.html')

    def send_page(self, filename):
        """Отправка HTML-страницы с правильными заголовками."""
        try:
            html_content = read_template(filename)
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_content.encode('utf-8'))
        except FileNotFoundError:
            self.send_error_page(500, '500.html')

    def send_error_page(self, status_code, filename):
        """Отправка страницы ошибки."""
        try:
            html_content = read_template(filename)
            self.send_response(status_code)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html_content.encode('utf-8'))
        except FileNotFoundError:
            # Если даже файл ошибки не найден, возвращаем простой текст
            self.send_response(status_code)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(f'<h1>Error {status_code}</h1>'.encode('utf-8'))

    def log_message(self, format, *args):
        """Переопределяем логирование для читаемости."""
        print(f"[{self.command}] {self.path}")


def run_server(port=8000):
    server = HTTPServer(('localhost', port), RequestHandler)
    print(f"Сервер запущен на http://localhost:{port}")
    print("Доступные страницы:")
    print("  - http://localhost:8000/          (Главная)")
    print("  - http://localhost:8000/catalog   (Каталог)")
    print("  - http://localhost:8000/category  (Категория 1)")
    print("  - http://localhost:8000/contacts  (Контакты)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
        server.server_close()


if __name__ == '__main__':
    run_server()
