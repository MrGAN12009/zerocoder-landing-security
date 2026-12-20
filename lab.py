"""Учебный сервер. Только синтетические данные, без сети за пределами localhost."""
import sqlite3, json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

def landing(pages=2, price=1, manager=False, note="O'Connor <b>Срочно</b>", studio=1):
    db=sqlite3.connect(':memory:')
    db.execute("CREATE TABLE leads(studio, mail, total, note)")
    # Слева только реконструкция. В настоящем клиентском коде секретов нет.
    old=f"Сумма: {price} ₽\nКонтакт доступен даже гостю: client@example.test\nКлюч: DEMO_ONLY"
    # TODO: реализуйте правила из README, сохранив формат ответа.
    return [old, "Защита ещё не реализована. Откройте lab.py"]

def test():
    assert "10 000" in landing()[1] and "example.test" not in landing()[1]
    assert "DEMO_ONLY" not in landing()[1]
    assert "O'Connor <b>Срочно</b>" in landing(manager=True)[1]
    assert "example.test" not in landing(manager=True,studio=2)[1]
    for n in (0,11,True,1.5,"2"):
        assert "записей: 0" in landing(n)[1]
    for n in (1,10):
        assert "записей: 1" in landing(n)[1]
    assert "записей: 0" in landing(note="x"*121)[1]
    print("OK: landing")

class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self.reply(Path(__file__).with_name('index.html').read_bytes(),'text/html')
    def do_POST(self):
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<4096 or self.headers.get("Content-Type")!="application/json": raise ValueError()
            data=json.loads(self.rfile.read(size))
            method={'/landing':landing}[self.path]
            self.reply(json.dumps(method(**data)).encode(),'application/json')
        except (ValueError,TypeError,KeyError,sqlite3.Error):
            self.send_error(400)

if __name__=='__main__':
    if 'test' in sys.argv: test()
    else:
        print("http://127.0.0.1:8765   Ctrl+C для остановки")
        HTTPServer(('127.0.0.1',8765),Handler).serve_forever()

