"""OBank — local educational banking simulator; Python standard library only."""
import argparse, datetime, hashlib, hmac, json, os, re, secrets, sqlite3, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from dataclasses import dataclass
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parent
DB=ROOT/'obank.sqlite3'
MAX=10**14
SESSIONS={}; LOCK=threading.Lock()
class BankError(Exception):
    def __init__(self,message,status=400): super().__init__(message); self.status=status

@contextmanager
def connect():
    db=sqlite3.connect(DB,timeout=10); db.row_factory=sqlite3.Row; db.execute('PRAGMA foreign_keys=ON')
    try:
        with db: yield db
    finally: db.close()

def password_hash(password,salt=None):
    salt=salt or secrets.token_hex(16)
    return salt+':'+hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),240000).hex()

def valid_password(password,stored): return hmac.compare_digest(password_hash(password,stored.split(':')[0]),stored)
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def require(actor,*roles):
    if not actor or actor['role'] not in roles: raise BankError('دسترسی مجاز نیست.',403)
def amount(value):
    if type(value) is not int or not 0<value<=MAX: raise BankError('مبلغ باید عدد صحیح مثبت و در محدوده مجاز باشد.')
    return value
def key(data):
    v=data.get('request_id','')
    if not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9-]{16,80}',v): raise BankError('شناسه درخواست نامعتبر است.')
    return v

def txt(data,k,n=80):
    v=data.get(k,'');
    if not isinstance(v,str) or not v.strip() or len(v)>n: raise BankError('اطلاعات ورودی نامعتبر است.')
    return v.strip()

def init_db():
    with connect() as db:
        db.executescript('''CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT NOT NULL,national_id TEXT UNIQUE NOT NULL);
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('customer','employee','manager')),customer_id INTEGER UNIQUE REFERENCES customers(id));
        CREATE TABLE IF NOT EXISTS accounts(number TEXT PRIMARY KEY,customer_id INTEGER NOT NULL REFERENCES customers(id),type TEXT NOT NULL CHECK(type IN ('current','savings')),balance INTEGER NOT NULL CHECK(balance>=0 AND balance<=100000000000000),status TEXT NOT NULL CHECK(status IN ('active','inactive')));
        CREATE TABLE IF NOT EXISTS transactions(id TEXT PRIMARY KEY,actor_id INTEGER NOT NULL REFERENCES users(id),source TEXT REFERENCES accounts(number),destination TEXT REFERENCES accounts(number),amount INTEGER NOT NULL CHECK(amount>0),kind TEXT NOT NULL CHECK(kind IN ('transfer','deposit','withdraw')),date TEXT NOT NULL,request_id TEXT NOT NULL,UNIQUE(actor_id,request_id));
        CREATE TABLE IF NOT EXISTS requests(actor_id INTEGER NOT NULL REFERENCES users(id),request_id TEXT NOT NULL,operation TEXT NOT NULL,payload TEXT NOT NULL,result TEXT NOT NULL,PRIMARY KEY(actor_id,request_id));''')
        if db.execute('SELECT count(*) FROM users').fetchone()[0]==0:
            db.executemany('INSERT INTO customers VALUES(?,?,?)',[(1,'علی احمدی','0000000001'),(2,'سارا رضایی','0000000002')]);
            for i,u,r,c in [(1,'customer','customer',1),(2,'sara','customer',2),(3,'employee','employee',None),(4,'manager','manager',None)]: db.execute('INSERT INTO users VALUES(?,?,?,?,?)',(i,u,password_hash('Demo12345'),r,c))
            db.executemany('INSERT INTO accounts VALUES(?,?,?,?,?)',[('10010001',1,'current',0,'active'),('10010002',2,'savings',0,'active')])
            for number,value in [('10010001',25000000),('10010002',12000000)]:
                db.execute('UPDATE accounts SET balance=? WHERE number=?',(value,number)); db.execute('INSERT INTO transactions VALUES(?,?,?,?,?,?,?,?)',(secrets.token_hex(10),3,None,number,value,'deposit',now(),secrets.token_hex(16)))

@dataclass
class Account:
    number:str; customer_id:int; type:str; balance:int; status:str
    @classmethod
    def load(cls,db,number):
        r=db.execute('SELECT * FROM accounts WHERE number=?',(number,)).fetchone()
        if not r or r['status']!='active': raise BankError('حساب وجود ندارد یا فعال نیست.')
        return cls(**dict(r))
    def debit(self,db,value):
        if self.balance<value: raise BankError('موجودی کافی نیست.')
        db.execute('UPDATE accounts SET balance=balance-? WHERE number=?',(value,self.number))
    def credit(self,db,value):
        if self.balance+value>MAX: raise BankError('موجودی مقصد از حد مجاز عبور می‌کند.')
        db.execute('UPDATE accounts SET balance=balance+? WHERE number=?',(value,self.number))

class Transaction:
    @staticmethod
    def record(db,actor,source,destination,value,kind,request_id):
        row=dict(id=secrets.token_hex(10),actor_id=actor['id'],source=source,destination=destination,amount=value,kind=kind,date=now(),request_id=request_id)
        db.execute('INSERT INTO transactions VALUES(:id,:actor_id,:source,:destination,:amount,:kind,:date,:request_id)',row);return row

def atomic(actor,data,operation,fn):
    request=key(data); payload=json.dumps({k:v for k,v in data.items() if k!='request_id'},sort_keys=True,ensure_ascii=False,separators=(',',':'))
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        old=db.execute('SELECT * FROM requests WHERE actor_id=? AND request_id=?',(actor['id'],request)).fetchone()
        if old:
            if old['operation']!=operation or old['payload']!=payload: raise BankError('شناسه درخواست قبلاً با اطلاعات دیگری ثبت شده است.',409)
            return json.loads(old['result'])
        result=fn(db,request)
        db.execute('INSERT INTO requests VALUES(?,?,?,?,?)',(actor['id'],request,operation,payload,json.dumps(result,ensure_ascii=False)))
        return result

class AuthController:
    @staticmethod
    def login(data):
        username=txt(data,'username',40); password=txt(data,'password',120)
        with connect() as db: r=db.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
        if not r or not valid_password(password,r['password_hash']): raise BankError('نام کاربری یا رمز اشتباه است.',401)
        return {k:r[k] for k in ('id','username','role','customer_id')}

class CustomerController:
    @staticmethod
    def register(actor,data):
        require(actor,'employee'); name=txt(data,'name'); national=txt(data,'national_id',10); username=txt(data,'username',40); password=txt(data,'password',120)
        if not re.fullmatch('[0-9]{10}',national) or not re.fullmatch('[A-Za-z0-9_.-]{3,40}',username) or len(password)<8: raise BankError('کد ملی آزمایشی ۱۰ رقمی، نام کاربری لاتین و رمز حداقل ۸ نویسه لازم است.')
        try:
            with connect() as db:
                c=db.execute('INSERT INTO customers(name,national_id) VALUES(?,?)',(name,national)).lastrowid
                db.execute('INSERT INTO users(username,password_hash,role,customer_id) VALUES(?,?,?,?)',(username,password_hash(password),'customer',c))
                return {'id':c,'name':name}
        except sqlite3.IntegrityError: raise BankError('نام کاربری یا کد ملی قبلاً ثبت شده است.',409)

class AccountController:
    @staticmethod
    def open(actor,data):
        require(actor,'employee'); customer=data.get('customer_id'); kind=data.get('type')
        if type(customer) is not int or kind not in ('current','savings'): raise BankError('مشتری یا نوع حساب نامعتبر است.')
        def work(db,request):
            if not db.execute('SELECT 1 FROM customers WHERE id=?',(customer,)).fetchone(): raise BankError('مشتری پیدا نشد.')
            while True:
                number=str(10000000+secrets.randbelow(90000000))
                if not db.execute('SELECT 1 FROM accounts WHERE number=?',(number,)).fetchone(): break
            db.execute('INSERT INTO accounts VALUES(?,?,?,?,?)',(number,customer,kind,0,'active'));return dict(number=number,customer_id=customer,type=kind,balance=0,status='active')
        return atomic(actor,data,'open',work)
    @staticmethod
    def summary(actor):
        with connect() as db:
            base='SELECT a.*,c.name FROM accounts a JOIN customers c ON c.id=a.customer_id'; tx='SELECT id,source,destination,amount,kind,date FROM transactions'
            if actor['role']=='customer':
                accounts=db.execute(base+' WHERE a.customer_id=?',(actor['customer_id'],)).fetchall(); transactions=db.execute(tx+' WHERE source IN (SELECT number FROM accounts WHERE customer_id=?) OR destination IN (SELECT number FROM accounts WHERE customer_id=?) ORDER BY date DESC,rowid DESC',(actor['customer_id'],actor['customer_id'])).fetchall();customers=[]
            else:
                accounts=db.execute(base+' ORDER BY a.number').fetchall();transactions=db.execute(tx+' ORDER BY date DESC,rowid DESC').fetchall(); customers=db.execute('SELECT id,name,national_id FROM customers ORDER BY id').fetchall() if actor['role']=='employee' else []
            return dict(accounts=[dict(r) for r in accounts],transactions=[dict(r) for r in transactions],customers=[dict(r) for r in customers])

class TransactionController:
    @staticmethod
    def transfer(actor,data):
        require(actor,'customer'); source=txt(data,'source',30); destination=txt(data,'destination',30);value=amount(data.get('amount'))
        if source==destination: raise BankError('مبدأ و مقصد باید متفاوت باشند.')
        def work(db,request):
            a=Account.load(db,source);b=Account.load(db,destination)
            if a.customer_id!=actor['customer_id']: raise BankError('حساب مبدأ متعلق به شما نیست.',403)
            a.debit(db,value);b.credit(db,value);return Transaction.record(db,actor,source,destination,value,'transfer',request)
        return atomic(actor,data,'transfer',work)
    @staticmethod
    def cash(actor,data):
        require(actor,'employee'); number=txt(data,'number',30);kind=data.get('kind');value=amount(data.get('amount'))
        if kind not in ('deposit','withdraw'): raise BankError('نوع عملیات نامعتبر است.')
        def work(db,request):
            a=Account.load(db,number)
            if kind=='deposit': a.credit(db,value);src,dst=None,number
            else: a.debit(db,value);src,dst=number,None
            return Transaction.record(db,actor,src,dst,value,kind,request)
        return atomic(actor,data,'cash',work)

class ReportController:
    @staticmethod
    def report(actor):
        require(actor,'manager'); summary=AccountController.summary(actor);summary['totals']=dict(accounts=len(summary['accounts']),balance=sum(a['balance'] for a in summary['accounts']),transactions=len(summary['transactions']));return summary

class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,mime='application/json; charset=utf-8',cookie=None):
        if isinstance(data,dict): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; script-src 'self'; frame-ancestors 'none'")
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers();self.wfile.write(data)
    def actor(self):
        sid=next((v.strip().partition('=')[2] for v in self.headers.get('Cookie','').split(';') if v.strip().startswith('obank=')),None)
        with LOCK: session=SESSIONS.get(sid)
        if not session: raise BankError('ابتدا وارد شوید.',401)
        return sid,session
    def do_GET(self):
        try:
            path=urlparse(self.path).path
            if path=='/api/session':
                _,s=self.actor();return self.send(200,s)
            if path=='/api/summary':
                _,s=self.actor();a=s['actor'];return self.send(200,ReportController.report(a) if a['role']=='manager' else AccountController.summary(a))
            static={'/':('templates/index.html','text/html; charset=utf-8'),'/static/app.js':('static/app.js','text/javascript; charset=utf-8'),'/static/style.css':('static/style.css','text/css; charset=utf-8'),'/docs/':('docs/design.html','text/html; charset=utf-8')}
            if path in static:f,m=static[path]
            elif path in ['/docs/'+n+'.svg' for n in ('usecase','activity','swimlane','erd','classes')]: f=path[1:];m='image/svg+xml'
            else:raise BankError('صفحه پیدا نشد.',404)
            return self.send(200,(ROOT/f).read_bytes(),m)
        except BankError as e:self.send(e.status,{'error':str(e)})
    def do_POST(self):
        try:
            path=urlparse(self.path).path
            if self.headers.get('Origin') not in (None,'http://'+self.headers.get('Host','')): raise BankError('درخواست خارجی رد شد.',403)
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=16384: raise BankError('اندازه درخواست نامعتبر است.')
            if self.headers.get('Content-Type','').split(';')[0]!='application/json': raise BankError('فرمت درخواست نامعتبر است.')
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):raise BankError('درخواست نامعتبر است.')
            if path=='/api/login':
                a=AuthController.login(data);sid=secrets.token_urlsafe(32);s={'actor':a,'csrf':secrets.token_urlsafe(24)}
                with LOCK:SESSIONS[sid]=s
                return self.send(200,s,cookie=f'obank={sid}; Path=/; HttpOnly; SameSite=Strict')
            sid,s=self.actor();a=s['actor']
            if not hmac.compare_digest(self.headers.get('X-CSRF-Token',''),s['csrf']): raise BankError('درخواست نامعتبر است.',403)
            if path=='/api/logout':
                with LOCK:SESSIONS.pop(sid,None)
                return self.send(200,{'ok':True},cookie='obank=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
            routes={'/api/transfer':TransactionController.transfer,'/api/accounts':AccountController.open,'/api/customers':CustomerController.register,'/api/cash':TransactionController.cash}
            if path not in routes:raise BankError('مسیر پیدا نشد.',404)
            return self.send(200,routes[path](a,data))
        except BankError as e:self.send(e.status,{'error':str(e)})
        except (ValueError,TypeError,KeyError):self.send(400,{'error':'داده نامعتبر است.'})
        except sqlite3.Error:self.send(500,{'error':'خطای ذخیره‌سازی؛ تغییرات ناموفق بازگردانی شد.'})

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8000);args=p.parse_args();init_db();print(f'OBank: http://127.0.0.1:{args.port}',flush=True);ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
if __name__=='__main__':main()
