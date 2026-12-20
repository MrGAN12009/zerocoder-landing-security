"""Учебный сервер. Только синтетические данные, без сети за пределами localhost."""
import sqlite3, json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

def landing(pages=2, price=1, manager=False, note="O'Connor <b>Срочно</b>", studio=1):
    db=sqlite3.connect(':memory:')
    db.execute("CREATE TABLE leads(studio, mail, total, note)")
    # Слева только реконструкция. В настоящем клиентском коде секретов нет.
    old=f"Сумма: {price} ₽\nКонтакт доступен даже гостю: client@example.test\nКлюч: DEMO_ONLY"
    valid=type(pages) is int and 1<=pages<=10 and isinstance(note,str) and len(note)<=120
    if valid:
        total=5000*pages
        db.execute("INSERT INTO leads VALUES(?,?,?,?)",(1,"client@example.test",total,note))
    count=db.execute("SELECT count(*) FROM leads").fetchone()[0]
    rows=db.execute("SELECT mail,note FROM leads WHERE studio=?",(studio,)).fetchall() if manager else []
    result=f"Квитанция № 1. Сумма: {total:,} ₽".replace(","," ") if valid else "Отказ. Нужно 1–10 страниц и до 120 символов."
    return [old,result+f"\nНовых записей: {count}\nКлюч: отсутствует в клиентском файле\n"+(str(rows[0][0])+"\n"+rows[0][1] if rows else "Контакты не показаны")]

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

