"""Local-only PaperFig Studio. No upload to a provider without explicit consent."""
import base64
import hmac
import json
import secrets
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
from .core import parse_json
from .manuscript import extract, normalize_source, brief, make_prompt, accept_spec, plan
from .editor import new_project, svg_and_geometry, inspect, export_bundle, check_project

DEMO_SOURCE = ("Development data selects and freezes a candidate rule.\n"
               "Independent audit data tests the frozen candidate; no audit data is used in selection.\n"
               "Accept the candidate on a pass; withhold the candidate on a fail.")
def demo(width=360, venue="ICML", palette="audit"):
    d=brief(venue,width,"audit protocol",palette)
    s={"version":1,"title":"Independent audit","caption":"Development selects a fixed rule. An independent test accepts or withholds it. Synthetic example.",
       "width_pt":width,"direction":"LR","phases":["development","audit","decision"],
       "nodes":[{"id":i,"label":l,"role":r,"phase":p,"evidence":e} for i,l,r,p,e in [
           ("dev","Development data","input","development","L1: Development data"),
           ("candidate","Frozen candidate","contribution","development","L1: freezes a candidate rule"),
           ("audit","Independent audit","input","audit","L2: Independent audit data"),
           ("test","Risk test","decision","audit","L2: tests the frozen candidate"),
           ("accept","Accept","output","decision","L3: Accept the candidate on a pass"),
           ("withhold","Withhold","output","decision","L3: withhold the candidate on a fail")]],
       "edges":[{"source":a,"target":b,"label":l,"kind":k,"evidence":e} for a,b,l,k,e in [
           ("dev","candidate","select / freeze","data","L1: Development data selects and freezes a candidate rule"),
           ("candidate","test","fixed rule","parameter","L2: tests the frozen candidate"),
           ("audit","test","audit data","data","L2: Independent audit data tests the frozen candidate"),
           ("test","accept","pass","control","L3: Accept the candidate on a pass"),
           ("test","withhold","fail","control","L3: withhold the candidate on a fail")]],
       "forbidden_paths":[{"source":"audit","target":"candidate","reason":"L2: no audit data is used in selection"}],
       "notes":["Synthetic demonstration, not empirical data."]}
    return new_project(s,DEMO_SOURCE,d,{"method":"author-imported","model":None})

def design_from(data):
    return brief(data["venue"],data["width_pt"],data["figure_type"],data["palette"],data.get("requirements",""))

def dispatch(path,data):
    if path=="/api/import":
        raw=base64.b64decode(data["base64"],validate=True)
        return {"source":extract(data["filename"],raw)}
    if path=="/api/demo": return {"project":demo()}
    if path in ("/api/brief","/api/prompt","/api/generate","/api/project"):
        d=design_from(data["design"])
        if path=="/api/brief": return d
        source=normalize_source(data["source"]) if data.get("source") else ""
        if path=="/api/prompt":
            if d["profile"]=="nature": raise ValueError("Nature AI planning disabled; author the diagram manually.")
            return {"prompt":make_prompt(source,d)}
        if path=="/api/generate":
            spec,gen=plan(normalize_source(source),d,data.get("consent"))
        else:
            spec=accept_spec(data["spec"],source,d)
            # Imported specifications may originate from an external AI; never assert human authorship.
            gen={"method":"external-import","model":None}
        return {"project":new_project(spec,source,d,gen,data.get("mode","auto"))}
    project=data["project"]
    if path in ("/api/redesign","/api/relayout"):
        redesign=path=="/api/redesign"
        current=design_from(data["design"]) if redesign else check_project(project)
        spec,source=project["spec"],project.get("source","")
        if redesign:
            check_project(project)
            spec=dict(spec,width_pt=current["width_pt"])
            source=data.get("source",source)
            source=normalize_source(source) if source else ""
        return {"project":new_project(spec,source,current,project.get("generation"),data.get("mode","auto"))}
    if path in ("/api/preview","/api/audit"):
        svg,geom=svg_and_geometry(project)
        if path=="/api/preview": return {"svg":svg,"geometry":geom}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"figure.svg";p.write_text(svg,encoding="utf-8")
            return inspect(project,p,geom)
    if path=="/api/export":
        return export_bundle(project,data.get("dpi",600))
    raise ValueError("Unknown Studio action")

def make_server(port=8765):
    token=secrets.token_urlsafe(32)
    resource=files("paperfig")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def allowed_host(self):
            return self.headers.get("Host")==("127.0.0.1:%d"%self.server.server_port)
        def send(self,status,body,mime,attachment=None):
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("X-Frame-Options","DENY")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data: blob:; font-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
            if attachment:self.send_header("Content-Disposition",'attachment; filename="%s"'%attachment)
            self.end_headers();self.wfile.write(body)
        def json(self,status,value):
            self.send(status,json.dumps(value,ensure_ascii=False,allow_nan=False).encode(),"application/json; charset=utf-8")
        def do_GET(self):
            if not self.allowed_host():return self.json(403,{"error":"Use the exact local Studio URL"})
            if self.path=="/":
                html=resource.joinpath("studio.html").read_text(encoding="utf-8").replace("__SESSION_TOKEN__",token)
                return self.send(200,html.encode(),"text/html; charset=utf-8")
            if self.path=="/studio.js":return self.send(200,resource.joinpath("studio.js").read_bytes(),"application/javascript; charset=utf-8")
            return self.json(404,{"error":"Not found"})
        def do_POST(self):
            origin="http://127.0.0.1:%d"%self.server.server_port
            if not self.allowed_host() or self.headers.get("Origin")!=origin or not hmac.compare_digest(self.headers.get("X-PaperFig-Token",""),token):
                return self.json(403,{"error":"Invalid local session"})
            if self.headers.get("Content-Type","").split(";")[0]!="application/json":
                return self.json(415,{"error":"Expected JSON"})
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=24*1024*1024:raise ValueError("Request too large or empty")
                raw=self.rfile.read(size)
                if len(raw)!=size:raise ValueError("Incomplete request")
                data=parse_json(raw)
                if not isinstance(data,dict):raise ValueError("Expected request object")
                out=dispatch(self.path,data)
                if isinstance(out,bytes):return self.send(200,out,"application/zip","paperfig-export.zip")
                return self.json(200,out)
            except Exception as exc:
                # Report bounded errors without dumping manuscript, provider bodies or credentials.
                import subprocess
                if isinstance(exc,subprocess.SubprocessError):
                    message="External rendering/extraction command failed; verify local dependencies and input."
                elif isinstance(exc,(ValueError,KeyError,TypeError,IndexError,UnicodeError)):
                    message=str(exc)[:500]
                else:
                    message="Studio operation failed: "+type(exc).__name__
                return self.json(400,{"error":message})
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    server.daemon_threads=True
    return server

def serve(port=8765, open_browser=True):
    server=make_server(port)
    url="http://127.0.0.1:%d/"%server.server_port
    print("PaperFig Studio: "+url,flush=True)
    print("Local session; model planning transmits text only after explicit consent.",flush=True)
    if open_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
    return 0
