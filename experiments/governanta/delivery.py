"""Isolated check for a generated credential, n8n recovery and local notification queue."""
from contextlib import contextmanager, closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, ProxyHandler, build_opener
import os, secrets, json, subprocess, time, sqlite3
from outbox import exercise

BASE = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:15783'
HTTP = build_opener(ProxyHandler({}))
EVENT = dict(event='batch-01', total=11, completed=7, discard='test-only')
EXPECTED = dict(mode='simulation', event='batch-01', total=11, completed=7, open=4)

def check(condition, label):
    if not condition:
        raise RuntimeError(label)

def send(key=None, doc=EVENT):
    headers={'Content-Type':'application/json'}
    if key is not None:
        headers['X-Lab-Authorization']=key
    req=Request(URL+'/webhook/werk-synthetic',json.dumps(doc).encode(),headers)
    try:
        with HTTP.open(req,timeout=12) as reply:
            return reply.status,json.load(reply)
    except HTTPError as e:
        e.close()
        return e.code,None

@contextmanager
def running(env, root):
    with (root/'server.log').open('ab') as log:
        proc=subprocess.Popen(['n8n','start'],cwd=root,env=env,stdout=log,stderr=log)
        try:
            for _ in range(90):
                check(proc.poll() is None,'server terminated')
                try:
                    with HTTP.open(URL+'/healthz/readiness',timeout=2) as r:
                        if json.load(r).get('status')=='ok':break
                except OSError:pass
                time.sleep(1)
            else:raise RuntimeError('readiness timeout')
            yield
        finally:
            proc.terminate()
            try:proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill();proc.wait()
                raise RuntimeError('server shutdown timed out')

def workflow(root):
    home=root/'original'
    home.mkdir()
    key=secrets.token_hex(32)
    info=[dict(id='WerkLabAccess001',name='Ephemeral fixture',type='httpHeaderAuth',
               data=dict(name='X-Lab-Authorization',value=key))]
    env=dict(os.environ,HOME=str(home),N8N_USER_FOLDER=str(home),N8N_LISTEN_ADDRESS='127.0.0.1',
             N8N_HOST='127.0.0.1',N8N_PORT='15783',N8N_ENCRYPTION_KEY=secrets.token_hex(32),
             EXECUTIONS_DATA_SAVE_ON_ERROR='none',EXECUTIONS_DATA_SAVE_ON_SUCCESS='none')
    def cli(*args):
        with (root/'cli.log').open('ab') as log:
            subprocess.run(['n8n',*args],cwd=root,env=env,stdout=log,stderr=log,check=True,timeout=90)
    cred=root/'credential.json'
    cred.write_text(json.dumps(info))
    try:cli('import:credentials','--input='+str(cred))
    finally:cred.unlink()
    cli('import:workflow','--input='+str(BASE/'webhook.json'))
    cli('publish:workflow','--id=WerkLabEvents001')
    with running(env,root):
        for bad in [None,'invalid']:
            status,_=send(bad)
            check(status in (401,403),'missing or invalid credential, got '+str(status))
        status,row=send(key)
        check(status==200 and row==EXPECTED,'projection mismatch '+str(status))
        print('n8n: missing and invalid headers rejected, authorized projection OK')
    # No binary attachments or external state in this fixture. Preserve the key in RAM.
    restore=root/'restored'
    target=restore/'.n8n'
    target.mkdir(parents=True,mode=0o700)
    original=home/'.n8n'/'database.sqlite'
    copy=target/'database.sqlite'
    with closing(sqlite3.connect(original.as_uri()+'?mode=ro',uri=True)) as src, closing(sqlite3.connect(copy)) as dst:
        src.backup(dst)
        check(dst.execute('pragma integrity_check').fetchall()==[('ok',)],'SQLite integrity')
        check(dst.execute('pragma foreign_key_check').fetchall()==[],'SQLite references')
    check(key.encode() not in copy.read_bytes(),'cleartext credential persisted')
    home.rename(root/'inactive')
    env.update(HOME=str(restore),N8N_USER_FOLDER=str(restore))
    with running(env,root):
        check(send()[0] in (401,403),'authentication lost on restore')
        check(send(key)==(200,row),'replay mismatch')
    for artifact in root.rglob('*'):
        if artifact.is_file() and not artifact.is_symlink():
            check(key.encode() not in artifact.read_bytes(),'cleartext header value in temporary state')
    print('No raw generated header value in test database or logs')
    print('n8n: restored database in a new home, header required, replay identical')
    return row

if __name__=='__main__':
    os.umask(0o077)
    with TemporaryDirectory() as tmp:
        result=workflow(Path(tmp))
        exercise(Path(tmp)/"pending.sqlite",result)
