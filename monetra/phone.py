"""One upload per local pairing session."""

from pathlib import Path
import secrets, socket, threading, time, ipaddress, tempfile
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
import qrcode, uvicorn
from .images import MAX_BYTES, import_photo


def local(addr):
    ip = ipaddress.ip_address(addr)
    return any(
        ip in ipaddress.ip_network(net)
        for net in ("192.168.0.0/16", "172.16.0.0/12", "10.0.0.0/8")
    )


class Pair:
    def __init__(self, folder, receive):
        self.key = secrets.token_urlsafe(32)
        self.until = time.monotonic() + 300
        self.used = False
        self.folder = Path(folder)
        self.receive = receive
        self.app = app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        self.server = None

        @app.middleware("http")
        async def guard(req, call_next):
            from fastapi.responses import Response

            if (
                not local(req.client.host)
                or not secrets.compare_digest(
                    req.url.path.encode(), ("/" + self.key).encode()
                )
                or self.used
                or time.monotonic() > self.until
            ):
                return Response(status_code=403)
            if req.method == "POST":
                size = req.headers.get("content-length", "")
                if (
                    not size.isdecimal()
                    or int(size) > 2 * MAX_BYTES + 65536
                    or "transfer-encoding" in req.headers
                ):
                    return Response(status_code=413)
            response = await call_next(req)
            response.headers["Cache-Control"] = "no-store"
            response.headers["Referrer-Policy"] = "no-referrer"
            return response

        @app.get("/{token}", response_class=HTMLResponse)
        async def home():
            return """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font:18px system-ui;background:#111827;color:white;padding:6vw}input,button{display:block;margin:14px 0 32px;padding:16px;background:#27354c;color:white;border:0;border-radius:12px;max-width:90%}button{background:#2360cf;font-size:18px}</style><h1>Monetra</h1><form method="post" enctype="multipart/form-data">Ön yüz<input name="front" required type="file" accept="image/*">Arka yüz (isteğe bağlı)<input name="back" type="file" accept="image/*"><button>Bilgisayara gönder</button></form></html>"""

        @app.post("/{token}", response_class=HTMLResponse)
        async def upload(request: Request):
            async with request.form(max_files=2, max_fields=2) as form:
                if self.used or time.monotonic() > self.until:
                    raise HTTPException(403)
                result = []
                with tempfile.TemporaryDirectory() as tmp:
                    for face in ("front", "back"):
                        f = form.get(face)
                        if not getattr(f, "filename", None):
                            if face == "front":
                                raise HTTPException(400)
                            result.append("")
                            continue
                        p = Path(tmp) / face
                        p.write_bytes(await f.read(MAX_BYTES + 1))
                        try:
                            rel, _ = import_photo(p, self.folder)
                        except Exception:
                            raise HTTPException(400, "Fotoğraf geçersiz.")
                        result.append(str(self.folder / rel))
                if self.used or time.monotonic() > self.until:
                    raise HTTPException(403)
                self.used = True
                self.receive(*result)
                return '<meta charset="utf-8">Aktarıldı. Monetra üzerinden kontrol edip kaydedin.'

    def start(self, ip):
        if not local(ip):
            raise ValueError("Özel ağdaki bilgisayar IPv4 adresini girin.")
        sock = socket.socket()
        sock.bind((ip, 0))
        sock.listen(4)
        url = f"http://{ip}:{sock.getsockname()[1]}/{self.key}"
        self.folder.mkdir(parents=True, exist_ok=True)
        qr = self.folder / "pair.png"
        qrcode.make(url).save(qr)
        self.server = uvicorn.Server(
            uvicorn.Config(
                self.app, access_log=False, log_config=None, limit_concurrency=5
            )
        )
        threading.Thread(
            target=self.server.run, kwargs={"sockets": [sock]}, daemon=True
        ).start()
        timer = threading.Timer(300, self.stop)
        timer.daemon = True
        timer.start()
        return qr.as_uri()

    def stop(self):
        self.used = True
        if self.server:
            self.server.should_exit = True
        (self.folder / "pair.png").unlink(missing_ok=True)
