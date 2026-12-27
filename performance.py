"""Bounded benchmarks. No user URL, project database writes or external traffic."""
import sqlite3, time, math, threading, json, http.client

lock = threading.Lock()
latest = {}

def percentile(samples, p):
    return sorted(samples)[math.ceil(len(samples)*p/100)-1]

def measure(operation, count):
    samples = []
    failures = 0
    start = time.perf_counter()
    for i in range(count):
        before = time.perf_counter()
        try:
            operation(i)
        except (OSError, ValueError, http.client.HTTPException):
            failures += 1
            if failures >= 3:
                break
        else:
            samples.append((time.perf_counter()-before)*1000)
    seconds = time.perf_counter()-start
    return dict(success=len(samples), errors=failures, seconds=seconds,
                rate=len(samples)/seconds, samples=samples,
                **{'p'+str(p):percentile(samples,p) if samples else None for p in (50,95,99)})

def benchmark(port, count):
    if type(count) is not int or count not in (50,100,200):
        raise ValueError('Unknown sample size')
    if not lock.acquire(False):
        raise ValueError('Already running')
    try:
        def request(i):
            conn=http.client.HTTPConnection('127.0.0.1',port,timeout=1)
            try:
                conn.request('GET','/summary')
                response=conn.getresponse()
                if response.status!=200 or 'files' not in json.loads(response.read()):
                    raise ValueError('Invalid summary')
            finally:
                conn.close()
        result={'timestamp':int(time.time()),'count':count,'summary':measure(request,count)}
        db=sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE ledger(account INTEGER, cents INTEGER)')
            db.executemany('INSERT INTO ledger VALUES (?,?)',((i%1000,i%173) for i in range(20000)))
            query='SELECT SUM(cents) FROM ledger WHERE account=?'
            def lookup(i):
                return db.execute(query,((i*37)%1000,)).fetchone()[0]
            for key in ('scan','indexed'):
                if key=='indexed':
                    db.execute('CREATE INDEX by_account ON ledger(account)')
                lookup(0)
                result[key]=measure(lookup,count)
                result[key]['plan']=db.execute('EXPLAIN QUERY PLAN '+query,(0,)).fetchone()[3]
        finally:
            db.close()
        global latest
        latest=result
        return result
    finally:
        lock.release()

def metrics():
    snapshot=latest
    lines=['codelens_last_run_seconds '+str(snapshot.get('timestamp',0))]
    for key in ('summary','scan','indexed'):
        for metric in ('rate','p50','p95','p99','errors','success'):
            value=snapshot.get(key,{}).get(metric)
            if value is not None:
                unit='_milliseconds' if metric.startswith('p') else ''
                lines.append(f'codelens_{metric}{unit}{{workload="{key}"}} {value}')
    return '\n'.join(lines)+'\n'
