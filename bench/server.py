"""The made-up GitLab for measuring: the same routes as test/fake_gitlab.py, with sized payloads and
cached replies. Started by bench/run.sh through test/with_tls.sh as `server.py --tls CERT`.

Sizes come from the request: per_page/page for lists, iid // 1000 for comment counts and diff
kilobytes (merge request 300012 has 300 KB of diff, issue 30012 has 30 comments), and project totals
are large (3000 merge requests, issues, pipelines and releases) so per_page=1000 and 10-page
pagination rows have something to read. `last=K` (not a real GitLab parameter) limits a list to K
pages, for the pagination row. The first time a URL is asked, the reply is built in full; after that
the finished bytes are sent from memory, so the server's Python cost stays out of the measurements.
"""
import io
import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "test"))
import fake_gitlab as fake  # noqa: E402

fake.KNOBS.update(mr_total=3000, issue_total=3000, pipeline_total=3000, release_total=3000, any_iid=True)
fake.WIRE_BENCH = True
fake.Handler.timeout = 8

KEPT = {}
LOCK = threading.Lock()


class Handler(fake.Handler):
    def send(self, status, body, kind="application/json; charset=utf-8", headers=(), ask=True):
        if isinstance(body, (dict, list)):
            body = self.dump(body, None)
        elif isinstance(body, str):
            body = body.encode()
        if ask and fake.asked_fd():
            tok = (getattr(self, "token", "") or "-").replace(" ", "_")
            try:
                os.write(fake.asked_fd(), ("%s %s %d %s\n" % (self.command, self.path, status, tok)).encode("utf-8", "replace"))
            except OSError:
                pass
        key = (self.command, self.path, self.headers.get("Accept-Encoding"), self.headers.get("Range"))
        with LOCK:
            data = KEPT.get(key)
        if data is None:
            real, self.wfile = self.wfile, io.BytesIO()
            try:
                super().send(status, body, kind, headers, ask=False)
                data = self.wfile.getvalue()
            finally:
                self.wfile = real
            with LOCK:
                KEPT[key] = data
        try:
            self.connection.sendall(data)
        except OSError:
            self.close_connection = True


fake.TlsServer.handler_class = Handler

if __name__ == "__main__":
    args = sys.argv[1:]
    port = int(os.environ.get("FAKE_PORT", "443"))
    if args[:1] == ["--tls"] or "--tls" in args:
        import ssl
        cert = args[args.index("--tls") + 1]
        fake.TlsServer.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        fake.TlsServer.tls.load_cert_chain(cert)
        fake.TlsServer(("127.0.0.1", port), Handler).serve_forever()
    else:
        fake.PlainServer(("127.0.0.1", port), Handler).serve_forever()
