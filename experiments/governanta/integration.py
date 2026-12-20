"""Disposable integration test. Only generated cases and public skill descriptions."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, os, pathlib, re, subprocess, sys, threading, time, urllib.request, uuid

BASE = pathlib.Path(__file__).resolve().parent
RUN = pathlib.Path.cwd()
def require(test, msg):
    if not test:
        raise RuntimeError(msg)

def groom(rows):
    if not isinstance(rows, list) or len(rows) > 20000:
        raise ValueError("invalid batch")
    queue = {}
    for row in rows:
        if type(row) is not dict or type(row.get('key')) is not str or not re.fullmatch('[a-z0-9_-]{1,64}', row['key']):
            raise ValueError('bad id')
        if type(row.get('priority')) is not int or row['priority'] not in range(3) or type(row.get('closed', False)) is not bool:
            raise ValueError('bad task')
        if not row.get('closed'):
            key = row['key']
            queue[key] = min(row['priority'], queue.get(key, 2))
    return sorted(queue, key=lambda k:(queue[k], k))

@contextmanager
def child(argv, **kwargs):
    proc = subprocess.Popen(argv, **kwargs)
    try:
        yield proc
    finally:
        proc.terminate()
        try: proc.wait(timeout=8)
        except subprocess.TimeoutExpired: proc.kill(); proc.wait()

def flow():
    text = (RUN/'output.log').read_text()
    start = re.search(r'(?m)^\{\s*"data"\s*:', text)
    require(start, 'n8n output missing')
    run = json.JSONDecoder().raw_decode(text, start.start())[0]
    require(run['finished'] and run['status']=='success', 'flow failed')
    doc = run['data']['resultData']['runData']['Queue'][0]['data']['main'][0][0]['json']
    require(doc['mode']=='simulation', 'wrong mode')
    rows = doc['tasks']
    require(len(rows)==4 and groom(rows)==groom(rows[::-1])==['api','ui'], 'groom mismatch')
    for bad in [None, [{'key':'x','priority':True}], [{'key':'x','priority':9}], [{'key':'<','priority':0}], rows*5001]:
        try: groom(bad)
        except ValueError: continue
        raise RuntimeError('invalid task accepted')
    for size in (100,5000,20000):
        batch=[{'key':str(i%50),'priority':i%3} for i in range(size)]
        require(len(groom(batch))==50, 'deduplication failed')
    print('n8n and grooming OK: 4 -> 2, invalid cases rejected, 3 batch sizes')
    return ','.join(groom(rows))

def mcp(proc, method, params, number=None):
    msg={'jsonrpc':'2.0','method':method,'params':params}
    if number is not None: msg['id']=number
    proc.stdin.write(json.dumps(msg)+'\n')
    proc.stdin.flush()
    if number is not None:
        for line in proc.stdout:
            reply=json.loads(line)
            if reply.get('id')==number:
                require('result' in reply,'RPC failed')
                return reply['result']
        raise RuntimeError('MCP server closed')

def context(proc, queue):
    mcp(proc,'initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'werk-lab','version':'1.0'}},1)
    mcp(proc,'notifications/initialized',{})
    def tool(i,name,**kwargs):
        response=mcp(proc,'tools/call',dict(name=name, arguments=kwargs),i)
        require(not response.get('isError'), 'tool failed: '+name)
        return '\n'.join(x['text'] for x in response['content'] if x['type']=='text')
    names=['verification-before-completion','systematic-debugging','test-driven-development','find-skills']
    docs=[]
    for name in names:
        doc=(RUN/'.agents'/'skills'/name/'SKILL.md').read_text()
        require('name: '+name in doc and len(doc)>500, 'missing skill: '+name)
        docs.append(doc)
    marker='LABFLOW'+uuid.uuid4().hex[:12]
    docs.append('# '+marker+'\nVerified queue '+queue+' '+marker)
    content='\n\n'.join(docs)
    tool(2,'ctx_index',content=content,source=marker)
    result=tool(3,'ctx_search',queries=[marker],source=marker)
    require('Verified queue '+queue in result and len(result)<len(content), 'retrieval mismatch')
    print('Context Mode retrieved current queue from four skills + checkpoint:',len(content.encode()),'bytes indexed,',len(result.encode()),'bytes returned')
    return queue

def status():
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(60):
        try:
            with opener.open('http://127.0.0.1:15777/api/status',timeout=2) as response:
                doc=json.load(response)
            require(doc['success'] and doc['data']['version']=='1.53.0' and not doc['data']['sessions'],'unsafe or unexpected manager state')
            print('Codeman 1.53.0, clean status OK')
            return
        except OSError: time.sleep(0.5)
    raise RuntimeError('manager not ready')

def browser(queue):
    require(queue=='api,ui', 'unexpected queue')
    class Fixture(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if self.path!='/': self.send_error(404); return
            html=('<!doctype html><title>WERK Lab</title><button id="run">Validate</button><output id="result"></output>'
                  '<script>document.querySelector("#run").onclick=()=>document.querySelector("#result").textContent='+json.dumps(queue)+'</script>').encode()
            self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(html)
    with HTTPServer(('127.0.0.1',0),Fixture) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            url='http://127.0.0.1:%d/'%srv.server_port
            subprocess.run(['bash',str(BASE.parent/'agent-browser'/'smoke.sh'),url],check=True,timeout=95)
        finally: srv.shutdown()

if __name__=='__main__':
    with (RUN/'manager.log').open('w') as log, child(['codeman','web','--host','127.0.0.1','--port','15777'],stdout=log,stderr=log) as manager, child(['context-mode','server','--agent','codex'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        status()
        queue=context(proc,flow())
        require(manager.poll() is None and proc.poll() is None, 'runtime exited')
        if sys.argv[1:]==['--core-only']:
            print('Core passed. Browser has not been verified in this run.')
        else:
            browser(queue)
            status()
            print('Integrated simulation OK. No production access.')
