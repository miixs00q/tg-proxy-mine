import os
import requests
from flask import Flask, request, Response

app = Flask(__name__)
API = "https://api.telegram.org"

@app.route("/", methods=["GET"])
def home():
    return "OK"

@app.route("/<path:path>", methods=["GET", "POST"])
def proxy(path):
    url = f"{API}/{path}"
    if request.query_string:
        url += "?" + request.query_string.decode()

    headers = {k: v for k, v in request.headers.items()
               if k.lower() not in ("host", "content-length", "content-type")}

    files = {}
    for k, f in request.files.items():
        files[k] = (f.filename, f.read(), f.content_type)

    data = request.form.to_dict()
    if not files and not data and request.get_data():
        data = request.get_data()

    try:
        r = requests.request(
            request.method, url, headers=headers, data=data,
            files=files or None, timeout=120, stream=True
        )
        rh = [(k, v) for k, v in r.headers.items()
              if k.lower() not in ("content-encoding", "transfer-encoding", "connection")]
        return Response(r.iter_content(8192), status=r.status_code, headers=rh)
    except Exception as e:
        return Response(str(e), status=502)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
