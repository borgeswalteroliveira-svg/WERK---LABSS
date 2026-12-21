"""Durable simulation queue. The only destination is a local SQLite test table."""
from contextlib import closing
import json
import re
import sqlite3

def connect(path):
    db=sqlite3.connect(path,timeout=2)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS job(
            id TEXT PRIMARY KEY, body TEXT NOT NULL,
            state TEXT NOT NULL DEFAULT 'ready' CHECK(state IN ('ready','leased','done','dead')),
            attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
            next_try INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS receipt(id TEXT PRIMARY KEY, open INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS alert(id TEXT PRIMARY KEY);
    """)
    return db

def submit(db,row):
    if (type(row) is not dict or set(row)!={'mode','event','total','completed','open'} or
        row['mode']!='simulation' or type(row['event']) is not str or
        not re.fullmatch('[a-z0-9-]{1,48}',row['event']) or
        not all(type(row[k]) is int and 0<=row[k]<=20000 for k in ['total','completed','open']) or
        row['completed']+row['open']!=row['total']):
        raise ValueError('invalid simulation event')
    body=json.dumps(row,sort_keys=True,separators=(',',':'))
    with db:
        new=db.execute('INSERT INTO job(id,body) VALUES(?,?) ON CONFLICT(id) DO NOTHING',(row['event'],body)).rowcount
        if not new and db.execute('SELECT body FROM job WHERE id=?',(row['event'],)).fetchone()!=(body,):
            raise ValueError('id reused with different payload')
        return bool(new)

def tick(db,now,*,fail=False,interrupt=False):
    # A lease commits first. Local receipt and completion share the second transaction.
    with db:
        db.execute("UPDATE job SET state='dead' WHERE state='leased' AND next_try<=? AND attempts>=3",(now,))
        db.execute("INSERT OR IGNORE INTO alert SELECT id FROM job WHERE state='dead'")
        row=db.execute("""UPDATE job SET state='leased',attempts=attempts+1,next_try=?
            WHERE id=(SELECT id FROM job WHERE state IN ('ready','leased') AND next_try<=?
                AND attempts<3 ORDER BY next_try,id LIMIT 1) RETURNING id,body,attempts""",(now+15,now)).fetchone()
    if not row:return 'idle'
    key,body,attempts=row
    if interrupt:return 'interrupted'
    with db:
        state=('dead' if attempts==3 else 'ready') if fail else 'done'
        changed=db.execute("UPDATE job SET state=?,next_try=? WHERE id=? AND attempts=? AND state='leased'",
                           (state,now+2**(attempts-1),key,attempts)).rowcount
        if not changed:return 'expired'
        if state=='done':
            db.execute('INSERT INTO receipt VALUES (?,?)',(key,json.loads(body)['open']))
        if state=='dead':
            db.execute('INSERT INTO alert VALUES (?)',(key,))
        return state

def check(condition):
    if not condition:raise RuntimeError('queue invariant failed')

def exercise(path,row):
    with closing(connect(path)) as db:
        check(submit(db,row) and not submit(db,row))
        for change in [{'mode':'real'},{'total':True},{'open':-1},{'total':20001},{'open':12},
                       {'unwanted':True},{'event':'?'},{'total':9,'completed':5}]:
            try:submit(db,{**row,**change})
            except ValueError:continue
            raise RuntimeError('invalid or conflicting input accepted')
        check(tick(db,0,interrupt=True)=='interrupted')
    with closing(connect(path)) as db:
        check(tick(db,14)=='idle' and tick(db,15,fail=True)=='ready')
        check(tick(db,16)=='idle' and tick(db,17)=='done')
        check(not submit(db,row) and tick(db,50)=='idle')
        check(submit(db,dict(row,event='failed')))
        check([tick(db,n,fail=True) for n in (60,61,62,63,100)]==['ready','ready','idle','dead','idle'])
        check(db.execute('SELECT * FROM receipt').fetchall()==[(row['event'],row['open'])])
        check(db.execute('SELECT * FROM alert').fetchall()==[('failed',)])
        check(db.execute('PRAGMA integrity_check').fetchone()==('ok',))
    print('Local queue: collision rejection, restart, lease, capped retries, 1 receipt and 1 isolated alert OK')
