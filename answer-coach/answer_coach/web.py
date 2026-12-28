"""A small local web page: type the question, record (or upload) your answer, get the report.
Runs only on your own computer (127.0.0.1). Nothing is uploaded anywhere."""
from __future__ import annotations

import html
import os
import tempfile
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .pipeline import analyse

PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>Answer Coach</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem}
textarea,input,button{font:inherit;width:100%;margin:.4rem 0}button{padding:.6rem;cursor:pointer}
#rec.on{background:#d0021b;color:#fff}small{color:#666}</style>
<h1>Answer Coach</h1>
<p>Type the question, answer it out loud once, and get a report on what you said and how you said it.</p>
<form id=f method=post action=/analyze enctype=multipart/form-data>
<label>Question<textarea name=question rows=2 required></textarea></label>
<button type=button id=rec>Start recording</button>
<small id=st>Or upload a voice memo:</small>
<input type=file name=audio id=file accept="audio/*,video/*">
<button>Analyse</button></form>
<p><small>The first run downloads the speech model (about 500 MB). An answer takes roughly
as long to analyse as it took to say.</small></p>
<script>
let mr,chunks=[],blob=null;const b=document.getElementById('rec'),st=document.getElementById('st');
b.onclick=async()=>{if(mr&&mr.state=='recording'){mr.stop();return}
 const s=await navigator.mediaDevices.getUserMedia({audio:true});mr=new MediaRecorder(s);chunks=[];
 mr.ondataavailable=e=>chunks.push(e.data);
 mr.onstop=()=>{blob=new Blob(chunks,{type:mr.mimeType});s.getTracks().forEach(t=>t.stop());
  b.textContent='Record again';b.classList.remove('on');st.textContent='Recorded '+Math.round(blob.size/1024)+' KB. Press Analyse.'};
 mr.start();b.textContent='Stop';b.classList.add('on');st.textContent='Recording...'};
document.getElementById('f').onsubmit=e=>{if(!blob)return;e.preventDefault();
 const fd=new FormData(e.target);fd.set('audio',blob,'answer.webm');st.textContent='Analysing...';
 fetch('/analyze',{method:'POST',body:fd}).then(r=>r.text()).then(h=>{document.open();document.write(h);document.close()})};
</script>"""


class Handler(BaseHTTPRequestHandler):
    model = "small.en"

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, PAGE)

    def do_POST(self):
        if self.path != "/analyze":
            return self._send(404, "not found")
        n = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(n)
        msg = BytesParser(policy=default).parsebytes(
            b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + raw)
        fields = {}
        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            fields[name] = (part.get_filename(), part.get_payload(decode=True))
        q = (fields.get("question", (None, b""))[1] or b"").decode().strip()
        fname, audio = fields.get("audio", (None, None))
        if not q or not audio:
            return self._send(400, "<p>Please give a question and a recording. <a href=/>Back</a>")
        suffix = os.path.splitext(fname or "answer.webm")[1] or ".webm"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as t:
            t.write(audio)
        try:
            res = analyse(t.name, q, model=self.model)
            body = res["html"] + f"<p><a href=/>Answer another question</a> · saved in {html.escape(res['dir'])}</p>"
            self._send(200, body)
        except Exception as e:  # show the error on the page rather than a blank screen
            self._send(500, f"<p>Something went wrong: {html.escape(str(e))}</p><a href=/>Back</a>")
        finally:
            os.remove(t.name)


def serve(port: int = 8765, model: str = "small.en"):
    Handler.model = model
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Answer Coach is running: open http://127.0.0.1:{port} in your browser (Ctrl+C to stop)")
    srv.serve_forever()
