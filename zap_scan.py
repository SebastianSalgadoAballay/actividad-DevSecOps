import os
import time
import json
import urllib.request
import urllib.parse

ZAP = "http://zap:8080"
TARGET = "http://flask-dso:5000/hello?name=TEST"
API_KEY = os.environ["ZAP_API_KEY"]

def api(path, **params):
    params["apikey"] = API_KEY
    url = ZAP + path + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.loads(response.read())

print("Verificando conexion con ZAP")
print(api("/JSON/core/view/version/"))

print("Iniciando analisis de la aplicacion local")
scan = api("/JSON/spider/action/scan/", url=TARGET)["scan"]

while True:
    progress = int(api(
        "/JSON/spider/view/status/", scanId=scan
    )["status"])
    print(f"Progreso Spider: {progress}%")
    if progress >= 100:
        break
    time.sleep(5)

while int(api("/JSON/pscan/view/recordsToScan/")["recordsToScan"]) > 0:
    time.sleep(5)

alerts = api(
    "/JSON/core/view/alerts/",
    baseurl="http://flask-dso:5000"
)

os.makedirs("reportes-seguridad", exist_ok=True)

with open("reportes-seguridad/zap-report.json", "w") as report:
    json.dump(alerts, report, indent=4)

for alert in alerts["alerts"]:
    print(alert["risk"], "-", alert["alert"])

print("Analisis ZAP completado")
API_KEY = os.environ["ZAP_API_KEY"].strip()

def api(path, **params):
    url = ZAP + path + "?" + urllib.parse.urlencode(params)

    req = urllib.request.Request(
        url,
        headers={"X-ZAP-API-Key": API_KEY}
    )

    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read())
