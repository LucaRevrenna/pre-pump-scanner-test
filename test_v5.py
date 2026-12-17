import os,json,unittest,tempfile,datetime as dt
from pathlib import Path
from unittest.mock import patch,Mock
from contextlib import chdir
from portfolio import replay,persist_ledger,load_ledger,legacy_audit
from config42 import DEFAULT
from market import request,ProviderError,failures
from antispam421 import enqueue,drain
from sync43 import mark,instant
from storage import save,public
from identity import identify

def t(h):return '2026-12-15T'+h+':00+00:00'
def bar(h,v):return {'time':t(h),'eur':v,'raw':v}
class Isolated(unittest.TestCase):
 def setUp(self):
    folder=tempfile.TemporaryDirectory()
    self.addCleanup(folder.cleanup)
    self.enterContext(chdir(folder.name))
    self.enterContext(patch.dict(os.environ,{'NTFY_TOPIC':'mock'}))
    failures.clear()
    self.addCleanup(failures.clear)
    Path('docs').mkdir()
 def test_atomic(self):
    p=Path('docs/data.json');d=dict(history=[{'symbol':'A'}],rows=[])
    save(p,d)
    with self.assertRaises(ValueError):save(p,dict(history=[],rows=[]))
    self.assertEqual(json.loads(p.read_text()),d)
 def test_legacy(self):
    s={'books':{'A':{'curve':[bar('11:00',10),bar('10:00',10)],'open':{},'closed':[]}}}
    self.assertEqual(len(legacy_audit(s)['A']['inversions']),1)
 def test_late(self):
    signals=[dict(symbol=x,proposed=t('09:00')) for x in 'XY']
    cfg={**DEFAULT,'max_positions':1}
    streams={'X':[bar('10:00',10),bar('11:00',12)],'Y':[bar('10:15',10)]}
    def run(state,quotes):return replay(state,quotes,signals,t('12:00'),cfg)
    one=run({},streams);partial=run({},dict(X=streams['X']))
    persist_ledger(partial);load_ledger(partial)
    two=run(partial,dict(Y=streams['Y']))
    self.assertEqual(one['books'],two['books'])
    self.assertFalse(two['books']['A']['open'])
    self.assertEqual(run(two,streams)['books'],one['books'])
 def test_breakout(self):
    q=[dict(bar('10:00',11),rvol=4),bar('10:05',12)]
    s=replay({},dict(X=q),[dict(symbol='X',entry=10,proposed=t('09:00'))],t('11:00'),DEFAULT)
    self.assertEqual(s['books']['G']['open']['X']['entry_raw'],12)
 def test_clock(self):
    h=dict(proposed=t('09:00'),price=100)
    self.assertTrue(mark(h,110,instant(t('12:00')),t('12:00')[:10],'daily','1d'))
    self.assertFalse(mark(h,101,instant(t('11:00')),t('11:00')[:10],'5m','5m'))
    self.assertAlmostEqual(h['performance'],10)
 def test_provider(self):
    with patch('market.time.sleep'),patch('market.yf.Ticker') as ticker:
        ticker.return_value.get_info.side_effect=TimeoutError()
        with self.assertRaisesRegex(ProviderError,'timeout'):identify('ABC')
        self.assertEqual(ticker.return_value.get_info.call_count,3)
 def test_errors(self):
    with patch('market.time.sleep'):
        for code in (401,403,429,503):
            failures.clear()
            with self.assertRaisesRegex(ProviderError,str(code)):request('test',Mock(side_effect=RuntimeError(str(code))))
            if code==429:
                with self.assertRaisesRegex(ProviderError,'sospeso'):request('test',lambda:1)
 def test_instruments(self):
    with patch('market.yf.Ticker') as ticker:
        for name in ['ABC ETF','ABC ETN','ABC Warrant','ABC Acquisition','ABC Preferred Shares','ABC Rights']:
            ticker.return_value.get_info.return_value=dict(symbol='ABC',quoteType='EQUITY',longName=name,industry='Tech',exchange='NMS',currency='USD')
            with self.assertRaisesRegex(ValueError,'ESCLUSO'):identify('ABC')
 def test_cache(self):
    with patch('market.yf.Ticker') as ticker:
        ticker.return_value.get_info.return_value=dict(symbol='ABC',quoteType='EQUITY',longName='ABC Computer',industry='Tech',exchange='NMS',currency='USD')
        self.assertEqual(identify('ABC'),identify('ABC'))
        ticker.return_value.get_info.assert_called_once()
 def test_zero(self):
    import run
    p=Path('docs/data.json');old=dict(rows=[{'symbol':'Y'}],history=[],deep_status=dict(success=1,updated=t('10:00')))
    save(p,old)
    with patch('run.scan',return_value=([],['timeout'])),patch.dict(os.environ,{'SYMBOLS':'X'}):run.main()
    d=json.loads(p.read_text())
    self.assertEqual(d['rows'],old['rows']);self.assertEqual(d['deep_status']['last_success'],t('10:00'))
    self.assertEqual(d['deep_status']['status'],'fallita')
 def test_outbox(self):
    rows=[dict(symbol=str(i),message='x',qualified=True) for i in range(10)]
    d=dict(rows=rows);enqueue(d,rows);enqueue(d,rows)
    self.assertEqual(len(d['outbox']),10)
    self.assertFalse(drain(d,Mock(side_effect=TimeoutError)))
    self.assertEqual(len(drain(d,Mock())),3);self.assertFalse(drain(d,Mock()))
    self.assertNotIn('outbox',public(d))
 def test_expiry(self):
    d={};now=dt.datetime.now(dt.timezone.utc)
    enqueue(d,[dict(symbol='A')],now=now-dt.timedelta(days=2))
    self.assertFalse(drain(d,Mock(),now))
    self.assertEqual(next(iter(d['outbox'].values()))['status'],'expired')
 def test_partition(self):
    from broad import partition
    self.assertEqual(partition('XYZ',4),partition('XYZ',4))
    self.assertTrue(0<=partition('XYZ',4)<4)
 def test_windows(self):
    from schedule42 import due,windows
    self.assertEqual(len(due(instant(t('23:30')),{'deep_status':{'success':0,'updated':t('23:10')}})),3)
    self.assertFalse(due(instant(t('23:30')),{'deep_status':{'last_success':t('23:10')}}))
    self.assertTrue(any(x.hour==23 for x in windows(instant(t('12:00')))))
 def test_news(self):
    from intelligence import classify
    self.assertEqual(classify('Company fails to obtain FDA approval'),'rischio')
    self.assertEqual(classify('May 10 contract approved'),'catalizzatore possibile')
 def test_before(self):
    from validation5 import label,interval,metrics
    e={'hits':{'20':4},'down':{'10':2}}
    self.assertEqual(label(e,20,90,True),0);self.assertEqual(label(e,20,90),1)
    self.assertLess(interval(5,10)[0],50)
    self.assertGreater(metrics([0,1],[.1,.9],.5)['skill'],0)
 def test_rare(self):
    from intelligence import compare
    events=[dict(symbol=str(i),end='2001',v=[0]*5,hits={str(t):None for t in (10,20,50,100,500,1000)},down={}) for i in range(60)]
    c=compare(dict(symbol='A',date='2026',_vector=[0]*5),events)
    self.assertIsNone(c['prob']['500'])
 def test_early(self):
    from market import calendar
    cal=calendar('NMS')
    self.assertFalse(cal.is_session('2026-12-25'))
    self.assertEqual(cal.session_close('2026-11-27').tz_convert('America/New_York').hour,13)
