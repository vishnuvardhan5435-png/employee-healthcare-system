from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from http.cookies import SimpleCookie
from html import escape
from pathlib import Path
import sqlite3, secrets, datetime
DB = Path(__file__).with_name('demo.sqlite3')
DOCTORS = {'1':'Dr. Rao — General Medicine','2':'Dr. Devi — Cardiology','3':'Dr. Kumar — Orthopaedics','4':'Dr. Meera — Dermatology','5':'Dr. Arjun — ENT','6':'Dr. Ananya — Ophthalmology','7':'Dr. Ravi — Dentistry','8':'Dr. Kavya — Occupational Health'}
SESSIONS = {}
def connect():
    return sqlite3.connect(DB)
def init():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, employee TEXT, doctor TEXT, day TEXT, slot TEXT, UNIQUE(doctor,day,slot))')
CSS = '''*{box-sizing:border-box}body{font:16px system-ui,sans-serif;background:#edf4f8;color:#17334a;margin:0}header{background:linear-gradient(115deg,#102c49,#086d79);color:white;padding:30px max(24px,calc((100vw - 1120px)/2));position:relative}h1{font-size:clamp(22px,3vw,34px);margin:8px 0}h2{margin-top:0}nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}nav a{color:white;text-decoration:none;padding:10px 14px;border-radius:8px;background:#ffffff18}nav a:hover{background:#ffffff35}main{max-width:1168px;margin:24px auto;padding:24px}section{background:white;padding:28px;border-radius:16px;margin:16px 0;box-shadow:0 8px 30px #12354a0c;border:1px solid #dce8ef}input,select,button{font:inherit;padding:12px;margin:8px 0;max-width:100%;border-radius:8px}input,select{border:1px solid #b9ccd8;width:100%;background:#f8fbfd}label{display:block;font-weight:600;margin:10px 0}button,.cta{background:#087783;color:white;border:0;border-radius:8px;padding:12px 18px;display:inline-block;text-decoration:none;cursor:pointer}a{color:#087783}small{color:#536b75}.brand{display:flex;align-items:center;gap:14px}.mark{font-size:30px;border:1px solid #ffffff55;border-radius:14px;padding:10px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.tile{border:1px solid #dce8ef;padding:20px;border-radius:12px;background:#f8fbfd}.hero{background:linear-gradient(120deg,#103954,#087783);color:white;padding:30px;border-radius:14px;margin-bottom:24px}.metric{font-size:32px;font-weight:700;color:#087783}.login{max-width:460px;margin:30px auto}body:has(.login) main{max-width:none;margin:0;padding:60px 24px;background:linear-gradient(110deg,#102c49bb,#086d7977),url(https://commons.wikimedia.org/wiki/Special:FilePath/Vishakapatnam_Harbour_1.jpg) center/cover;min-height:65vh}.muted{color:#536b75}footer{text-align:center;padding:24px;color:#536b75;font-size:13px}@media(max-width:600px){main{padding:12px}section{padding:18px}header{padding:20px}}'''
class Handler(BaseHTTPRequestHandler):
    def session(self):
        c=SimpleCookie(self.headers.get('Cookie','')); token=c.get('sid'); return token.value if token and token.value in SESSIONS else None
    def page(self, body, cookie=None, status=200):
        nav=''.join(f'<a href="{p}">{n}</a>' for p,n in [('/home','Home'),('/doctors','Doctors'),('/book','Book appointment'),('/history','Appointment history'),('/profile','Employee profile'),('/records','Medical records'),('/contact','Contact'),('/logout','Logout')]) if self.session() else ''
        html=f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Employee Healthcare Management System</title><style>{CSS}</style></head><body><header><div class="brand"><span class="mark" aria-hidden="true">⚓✚</span><div><small style="color:white">VISAKHAPATNAM PORT · INTERNSHIP PROTOTYPE</small><h1>Employee Healthcare Management System</h1></div></div><nav>{nav}</nav></header><main>{body}</main><footer>Independent educational prototype · Fictional data only · Not an official VPA service · <a href="https://commons.wikimedia.org/wiki/File:Vishakapatnam_Harbour_1.jpg">Harbour photograph: Karrthikuuuuu, CC0</a></footer></body></html>'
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
            return self.page('<section class="login"><h2>Employee login</h2><p class="muted">Educational prototype — use fictional test credentials only. Do not enter real employee information.</p><form method="post" action="/login"><label>Employee ID <input name="employee" required></label><label>Password <input type="password" name="password" required></label><button>Sign in</button></form></section>')
        if p in ('/','/home'):
            with connect() as db: count=db.execute('SELECT COUNT(*) FROM appointments WHERE employee=?',('VPA-TEST-1042',)).fetchone()[0]
            body=f'<div class="hero"><small style="color:white">PORT EMPLOYEE WELLNESS · {datetime.date.today().isoformat()}</small><h2>Welcome, employee VPA-TEST-1042</h2><p>Manage your healthcare appointments in one place.</p></div><div class="grid"><div class="tile"><div class="metric">{len(DOCTORS)}</div>Sample specialists</div><div class="tile"><div class="metric">{count}</div>Saved appointments</div><div class="tile"><div class="metric">VPA-TEST-1042</div>Employee profile</div></div><h2 style="margin-top:28px">Quick services</h2><div class="grid">'+''.join(f'<div class="tile"><h3>{title}</h3><p>{desc}</p><a class="cta" href="{url}">Open service</a></div>' for title,desc,url in [('Doctors','Explore sample specialists and consultation times','/doctors'),('Book appointment','Choose a doctor and time','/book'),('Appointment history','Review saved bookings','/history'),('Medical records','View fictional wellness records','/records')])+'</div>'
        elif p=='/doctors': body='<h2>Doctors directory</h2><p class="muted">Fictional specialists for demonstration only.</p><div class="grid">'+''.join('<div class="tile"><div class="metric">✚</div><h3>'+escape(d.split(' — ')[0])+'</h3><p>'+escape(d.split(' — ')[1])+'</p><p>Sample consultation hours: 9 AM – 11 AM</p><a class="cta" href="/book?doctor='+k+'">Book appointment</a></div>' for k,d in DOCTORS.items())+'</div>'
        elif p=='/book': body='<h2>Book an appointment</h2><form method="post" action="/book"><input type="hidden" name="csrf" value="'+token+'"><label>Doctor <select name="doctor">'+''.join(f'<option value="{k}"'+(' selected' if parse_qs(urlparse(self.path).query).get('doctor',[''])[0]==k else '')+f'>{escape(v)}</option>' for k,v in DOCTORS.items())+'</select></label><label>Date <input type="date" name="day" min="'+datetime.date.today().isoformat()+'" required></label><label>Time <select name="slot"><option>09:00</option><option>10:00</option><option>11:00</option></select></label><button>Confirm appointment</button></form>'
        elif p=='/history':
            with connect() as db: rows=db.execute('SELECT id,doctor,day,slot FROM appointments WHERE employee=? ORDER BY day,slot',('VPA-TEST-1042',)).fetchall()
            body='<h2>Appointment history</h2>'+(''.join('<section>'+escape(' | '.join(r[1:]))+' <strong>Confirmed</strong><form method="post" action="/cancel"><input type="hidden" name="csrf" value="'+token+'"><input type="hidden" name="id" value="'+str(r[0])+'"><button>Cancel appointment</button></form></section>' for r in rows) or '<p>No appointments yet.</p>')
        elif p=='/profile': body='<h2>Employee profile</h2><div class="tile"><h3>K. Ravi Kumar (fictional)</h3><p>Employee ID: VPA-TEST-1042</p><p>Department: Port Operations</p><p>Employment: Permanent (sample)</p></div>'
        elif p=='/records': body='<h2>Sample medical records</h2><p>Fictional example: routine wellness visit — no real patient data.</p>'
        elif p=='/contact': body='<h2>Contact</h2><p>Demo healthcare help desk. No real contact information is collected.</p>'
        else: return self.page('<h2>Page not found</h2>',status=404)
        self.page('<section>'+body+'</section>')
    def do_POST(self):
        n=int(self.headers.get('Content-Length','0'))
        if n>8192: return self.page('Request too large',status=413)
        data=parse_qs(self.rfile.read(n).decode()); get=lambda k:data.get(k,[''])[0]
        if self.path=='/login':
            if get('employee')!='VPA-TEST-1042' or get('password')!='PortHealth@2026': return self.page('Invalid demo credentials. <a href="/">Try again</a>',status=401)
            token=secrets.token_hex(24); SESSIONS[token]=True
            return self.redirect('/home',f'sid={token}; Path=/; HttpOnly; SameSite=Strict')
        token=self.session()
        if not token or get('csrf')!=token: return self.page('Access denied',status=403)
        if self.path=='/cancel':
            with connect() as db: db.execute('DELETE FROM appointments WHERE id=? AND employee=?',(get('id'),'VPA-TEST-1042'))
            return self.redirect('/history')
        if self.path!='/book': return self.page('Not found',status=404)
        doctor,day,slot=get('doctor'),get('day'),get('slot')
        try: valid=datetime.date.fromisoformat(day)>=datetime.date.today()
        except ValueError: valid=False
        if doctor not in DOCTORS or not valid or slot not in ('09:00','10:00','11:00'): return self.page('Invalid appointment details',status=400)
        try:
            with connect() as db: db.execute('INSERT INTO appointments(employee,doctor,day,slot) VALUES(?,?,?,?)',('VPA-TEST-1042',DOCTORS[doctor],day,slot))
        except sqlite3.IntegrityError: return self.page('Slot already booked. <a href="/book">Choose another</a>',status=409)
        self.page('<section><h2>Demo appointment saved successfully</h2><a href="/history">View appointment history</a></section>')
if __name__=='__main__':
    init(); print('Open http://127.0.0.1:8000',flush=True); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
