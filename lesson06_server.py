import json
from http.server import HTTPServer, BaseHTTPRequestHandler


class ArticleHandler(BaseHTTPRequestHandler):
    article_requests = 0

    def do_GET(self):
        if self.path != '/article':
            self.send_error(404)
            return

        ArticleHandler.article_requests += 1
        if ArticleHandler.article_requests == 1:
            self.send_error(503)
            return

        article = {"title": "Сова", "group": "Птицы"}
        body = json.dumps(article, ensure_ascii=False).encode('utf-8')

        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    with HTTPServer(("127.0.0.1", 8000), ArticleHandler) as server:
        print("Сервер запущен.")
        server.serve_forever()