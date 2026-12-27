#!/usr/bin/env python3
"""Celular em casa (Termux): le o gatilho pela API do GitHub a cada 10s
(com ETag: respostas 304 nao contam no limite da API) e envia magic packet
em broadcast local quando muda."""
import socket, time, urllib.request, urllib.error

URL = "https://api.github.com/repos/Centraldoedu/acordar-gatilho/contents/gatilho.txt"
MAC = "C8-7F-54-D1-40-23"
DESTINOS = [("10.0.0.255", 9), ("10.0.0.249", 9), ("255.255.255.255", 9)]
INTERVALO = 10
packet = b"\xff" * 6 + bytes.fromhex(MAC.replace("-", "")) * 16

def acordar():
    for _ in range(5):
        for ip, porta in DESTINOS:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.sendto(packet, (ip, porta)); s.close()
        time.sleep(0.5)
    print("Magic packet enviado", time.strftime("%H:%M:%S"), flush=True)

etag = None
ultimo = None
print("Escutando gatilho (10s)...", flush=True)
while True:
    try:
        headers = {"Accept": "application/vnd.github.raw", "User-Agent": "acordar-celular"}
        if etag:
            headers["If-None-Match"] = etag
        req = urllib.request.Request(URL, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                etag = r.headers.get("ETag", etag)
                atual = r.read().decode().strip()
        except urllib.error.HTTPError as e:
            if e.code == 304:
                atual = ultimo
            else:
                raise
        if ultimo is None:
            ultimo = atual; print("Gatilho inicial:", atual, flush=True)
        elif atual != ultimo:
            ultimo = atual; print("Gatilho novo:", atual, flush=True); acordar()
    except Exception as e:
        print("Erro (tentando de novo):", e, flush=True)
    time.sleep(INTERVALO)
