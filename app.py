from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from http.cookies import SimpleCookie
from html import escape
from pathlib import Path
import sqlite3, secrets, datetime
DB = Path(__file__).with_name('demo.sqlite3')
DOCTORS = {'1':'Dr. Rao — General Medicine','2':'Dr. Devi — Cardiology','3':'Dr. Kumar — Orthopaedics'}
SESSIONS = {}
def connect():
    return sqlite3.connect(DB)
def init():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, employee TEXT, doctor TEXT, day TEXT, slot TEXT, UNIQUE(doctor,day,slot))')
CSS = '''body{font:16px system-ui;background:#edf5f7;color:#183746;margin:0}header{background:#075c68;color:white;padding:24px}main{max-width:900px;margin:30px auto;padding:20px}nav{display:flex;flex-wrap:wrap;gap:12px;margin-top:15px}nav a{color:white}section{background:white;padding:24px;border-radius:12px;margin:16px 0}input,select,button{font:inherit;padding:10px;margin:8px 0;max-width:100%;box-sizing:border-box}label{display:block}button{background:#075c68;color:white;border:0;border-radius:6px}a{color:#075c68}small{color:#536b75}'''
class Handler(BaseHTTPRequestHandler):
    def session(self):
        c=SimpleCookie(self.headers.get('Cookie','')); token=c.get('sid'); return token.value if token and token.value in SESSIONS else None
    def page(self, body, cookie=None, status=200):
        nav=''.join(f'<a href="{p}">{n}</a>' for p,n in [('/home','Home'),('/doctors','Doctors'),('/book','Book appointment'),('/history','Appointment history'),('/records','Medical records'),('/contact','Contact'),('/logout','Logout')]) if self.session() else ''
        html=f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Employee Healthcare Management System</title><style>{CSS}</style></head><body><header><h1>Employee Healthcare Management System</h1><small style="color:white">Educational demo · fictional data only</small><nav>{nav}</nav></header><main>{body}</main></body></html>'
        self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Cache-Control','no-store');
        if cookie: self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(html.encode())
    def redirect(self,path,cookie=None):
        self.send_response(303); self.send_header('Location',path)
        if cookie: self.send_header('Set-Cookie',cookie)
        self.end_headers()
    def do_GET(self):
        p=urlparse(self.path).path; token=self.session()
        if p=='/logout':
            if token: SESSIONS.pop(token,None)
            return self.redirect('/','sid=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict')
        if not token:
            return self.page('<section><h2>Employee login</h2><p>Demo ID: EMP001 · Password: demo123</p><form method="post" action="/login"><label>Employee ID <input name="employee" required></label><label>Password <input type="password" name="password" required></label><button>Sign in</button></form></section>')
        if p in ('/','/home'): body='<h2>Welcome, demo employee</h2><p>View doctors, schedule a demonstration appointment and check your appointment history.</p>'
        elif p=='/doctors': body='<h2>Available doctors (fictional)</h2>'+''.join('<section>'+escape(d)+'</section>' for d in DOCTORS.values())
        elif p=='/book': body='<h2>Book an appointment</h2><form method="post" action="/book"><input type="hidden" name="csrf" value="'+token+'"><label>Doctor <select name="doctor">'+''.join(f'<option value="{k}">{escape(v)}</option>' for k,v in DOCTORS.items())+'</select></label><label>Date <input type="date" name="day" min="'+datetime.date.today().isoformat()+'" required></label><label>Time <select name="slot"><option>09:00</option><option>10:00</option><option>11:00</option></select></label><button>Confirm appointment</button></form>'
        elif p=='/history':
            with connect() as db: rows=db.execute('SELECT doctor,day,slot FROM appointments WHERE employee=? ORDER BY day,slot',('EMP001',)).fetchall()
            body='<h2>Appointment history</h2>'+(''.join('<section>'+escape(' | '.join(r))+'</section>' for r in rows) or '<p>No appointments yet.</p>')
        elif p=='/records': body='<h2>Sample medical records</h2><p>Fictional example: routine wellness visit — no real patient data.</p>'
        elif p=='/contact': body='<h2>Contact</h2><p>Demo healthcare help desk. No real contact information is collected.</p>'
        else: return self.page('<h2>Page not found</h2>',status=404)
        self.page('<section>'+body+'</section>')
    def do_POST(self):
        n=int(self.headers.get('Content-Length','0'))
        if n>8192: return self.page('Request too large',status=413)
        data=parse_qs(self.rfile.read(n).decode()); get=lambda k:data.get(k,[''])[0]
        if self.path=='/login':
            if get('employee')!='EMP001' or get('password')!='demo123': return self.page('Invalid demo credentials. <a href="/">Try again</a>',status=401)
            token=secrets.token_hex(24); SESSIONS[token]=True
            return self.redirect('/home',f'sid={token}; Path=/; HttpOnly; SameSite=Strict')
        token=self.session()
        if not token or get('csrf')!=token: return self.page('Access denied',status=403)
        if self.path!='/book': return self.page('Not found',status=404)
        doctor,day,slot=get('doctor'),get('day'),get('slot')
        try: valid=datetime.date.fromisoformat(day)>=datetime.date.today()
        except ValueError: valid=False
        if doctor not in DOCTORS or not valid or slot not in ('09:00','10:00','11:00'): return self.page('Invalid appointment details',status=400)
        try:
            with connect() as db: db.execute('INSERT INTO appointments(employee,doctor,day,slot) VALUES(?,?,?,?)',('EMP001',DOCTORS[doctor],day,slot))
        except sqlite3.IntegrityError: return self.page('Slot already booked. <a href="/book">Choose another</a>',status=409)
        self.page('<section><h2>Demo appointment saved successfully</h2><a href="/history">View appointment history</a></section>')
if __name__=='__main__':
    init(); print('Open http://127.0.0.1:8000',flush=True); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
