#!/usr/bin/env python3
"""Allowlist CONNECT proxy. The agent container sits on an internal Docker network whose only
exit is this proxy, so the only reachable hosts are the model API and the CLI's sign-in refresh."""
import socket, threading, select, sys, time
ALLOW={'api.anthropic.com','platform.claude.com','console.anthropic.com'}
def pipe(a,b):
    try:
        while True:
            r,_,_=select.select([a,b],[],[],600)
            if not r: break
            for s in r:
                d=s.recv(65536)
                if not d: return
                (b if s is a else a).sendall(d)
    except OSError: pass
    finally:
        a.close(); b.close()
def handle(c):
    try:
        req=b''
        while b'\r\n\r\n' not in req:
            d=c.recv(4096)
            if not d: c.close(); return
            req+=d
        parts=req.split(b'\r\n')[0].decode('latin1').split()
        host,_,port=(parts[1] if len(parts)>1 else '').partition(':')
        ok=parts and parts[0]=='CONNECT' and host in ALLOW and port=='443'
        print(time.strftime('%H:%M:%S'),'ALLOW' if ok else 'DENY',' '.join(parts[:2]),flush=True)
        if not ok:
            c.sendall(b'HTTP/1.1 403 Forbidden\r\n\r\n'); c.close(); return
        u=socket.create_connection((host,443),timeout=30)
        c.sendall(b'HTTP/1.1 200 Connection established\r\n\r\n')
        pipe(c,u)
    except Exception as e:
        print('ERR',e,flush=True)
        try: c.close()
        except OSError: pass
s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('0.0.0.0',8888)); s.listen(64)
while True:
    c,_=s.accept(); threading.Thread(target=handle,args=(c,),daemon=True).start()
