import sys, tempfile, unittest, uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
class BankingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();app.DB=Path(self.tmp.name)/'test.sqlite3';app.init_db()
        self.customer=app.AuthController.login({'username':'customer','password':'Demo12345'})
        self.employee=app.AuthController.login({'username':'employee','password':'Demo12345'})
        self.manager=app.AuthController.login({'username':'manager','password':'Demo12345'})
    def tearDown(self):self.tmp.cleanup()
    def data(self,**kw):return dict(request_id=str(uuid.uuid4()),**kw)
    def balances(self):return {x['number']:x['balance'] for x in app.ReportController.report(self.manager)['accounts']}
    def transfer(self,**kw):return self.data(**dict(dict(source='10010001',destination='10010002',amount=1000),**kw))
    def test_transfer_and_replay(self):
        before=self.balances();d=self.transfer();r=app.TransactionController.transfer(self.customer,d);self.assertEqual(r,app.TransactionController.transfer(self.customer,d));after=self.balances();self.assertEqual(after['10010001'],before['10010001']-1000);self.assertEqual(after['10010002'],before['10010002']+1000);self.assertEqual(sum(before.values()),sum(after.values()));self.assertEqual(len(app.ReportController.report(self.manager)['transactions']),3)
    def test_same_id_changed_payload(self):
        d=self.transfer();app.TransactionController.transfer(self.customer,d);d['amount']=2000;before=self.balances();self.assertRaises(app.BankError,app.TransactionController.transfer,self.customer,d);self.assertEqual(before,self.balances())
    def test_insufficient_and_invalid(self):
        before=self.balances()
        for d in (self.transfer(amount=999999999),self.transfer(amount=-1),self.transfer(amount=1.5),self.transfer(destination='99999999'),self.transfer(destination='10010001')):self.assertRaises(app.BankError,app.TransactionController.transfer,self.customer,d)
        self.assertEqual(before,self.balances())
    def test_non_owned_account(self):
        before=self.balances();self.assertRaises(app.BankError,app.TransactionController.transfer,self.customer,self.transfer(source='10010002',destination='10010001'));self.assertEqual(before,self.balances());self.assertEqual(len(app.AccountController.summary(self.customer)['accounts']),1)
    def test_rollback_on_credit_error(self):
        with app.connect() as db: db.execute('UPDATE accounts SET balance=? WHERE number=?',(app.MAX,'10010002'))
        before=self.balances();self.assertRaises(app.BankError,app.TransactionController.transfer,self.customer,self.transfer());self.assertEqual(before,self.balances())
    def test_open_and_replay(self):
        d=self.data(customer_id=1,type='savings');r=app.AccountController.open(self.employee,d);self.assertEqual(r,app.AccountController.open(self.employee,d));self.assertEqual(r['balance'],0);self.assertEqual(len(app.AccountController.summary(self.customer)['accounts']),2)
    def test_open_invalid_and_roles(self):
        for d in (self.data(customer_id=999,type='savings'),self.data(customer_id=1,type='invalid')):self.assertRaises(app.BankError,app.AccountController.open,self.employee,d)
        self.assertRaises(app.BankError,app.AccountController.open,self.customer,self.data(customer_id=1,type='current'));self.assertRaises(app.BankError,app.ReportController.report,self.customer);self.assertRaises(app.BankError,app.TransactionController.cash,self.manager,self.data(number='10010001',kind='deposit',amount=1));self.assertRaises(app.BankError,app.TransactionController.transfer,self.employee,self.transfer())
    def test_register_cash_and_login(self):
        c=app.CustomerController.register(self.employee,dict(name='Demo',national_id='0000000003',username='testuser',password='Test12345'));a=app.AccountController.open(self.employee,self.data(customer_id=c['id'],type='current'));app.TransactionController.cash(self.employee,self.data(number=a['number'],kind='deposit',amount=3000));app.TransactionController.cash(self.employee,self.data(number=a['number'],kind='withdraw',amount=500));u=app.AuthController.login(dict(username='testuser',password='Test12345'));self.assertEqual(app.AccountController.summary(u)['accounts'][0]['balance'],2500);self.assertRaises(app.BankError,app.AuthController.login,dict(username='testuser',password='bad'))
    def test_inactive_account(self):
        with app.connect() as db:db.execute("UPDATE accounts SET status='inactive' WHERE number='10010002'")
        before=self.balances();self.assertRaises(app.BankError,app.TransactionController.transfer,self.customer,self.transfer());self.assertEqual(before,self.balances())
if __name__=='__main__':unittest.main(verbosity=2)
