#!/usr/bin/env python3
"""Consola virtual iDRAC 7 en Windows sin JNLP.

Descarga los componentes de la consola desde un proxy local (o directamente
de la iDRAC) y los abre con un Java 8 portable, sin instalar Java antiguo
en todo el sistema.

Uso:
    py consola.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
    py consola.py --idrac 192.168.1.120 --user admin --port 5800

La contrasena se pide oculta y no se imprime ni se guarda.
"""
import argparse
import getpass
import os
import pathlib
import ssl
import subprocess
import sys
import urllib.request
import zipfile

parser = argparse.ArgumentParser(description="Consola virtual iDRAC 7 sin JNLP")
parser.add_argument("--idrac", required=True, help="IP de la iDRAC")
parser.add_argument("--proxy", default="",
                    help="Proxy local que sirve /software/ (opcional)")
parser.add_argument("--user", default="admin", help="Usuario iDRAC (defecto: admin)")
parser.add_argument("--port", default="5800",
                    help="Puerto de presencia remota (defecto: 5800)")
args = parser.parse_args()

base = pathlib.Path.home() / "java" / "idrac7"
lib = base / "lib"
lib.mkdir(parents=True, exist_ok=True)


def find_java8():
    candidates = []
    if os.environ.get("JAVA8_HOME"):
        candidates.append(pathlib.Path(os.environ["JAVA8_HOME"]) / "bin" / "java.exe")
    here = pathlib.Path(__file__).resolve().parent
    candidates.extend(sorted(here.glob("**/jdk8*/bin/java.exe"), reverse=True))
    for root in (pathlib.Path(r"C:\Program Files\Eclipse Adoptium"),
                 pathlib.Path(r"C:\Program Files\Java")):
        if root.exists():
            candidates.extend(sorted(root.glob("*8*/bin/java.exe"), reverse=True))
    for downloads in (pathlib.Path.home() / "Downloads",
                      pathlib.Path.home() / "Descargas"):
        if downloads.exists():
            candidates.extend(sorted(downloads.glob("**/jdk8*/bin/java.exe"), reverse=True))
    for c in candidates:
        if c.exists():
            return c
    return None


java = find_java8()
if not java:
    sys.exit("No encuentro Java 8. Descarga Temurin 8 JRE x64 y deja la carpeta "
             "jdk8u*-jre junto a este script.")
print(f"Java 8: {java}")

source = args.proxy.rstrip("/") if args.proxy else f"https://{args.idrac}"
ctx = None
if not args.proxy:
    # iDRAC 7: TLS antiguo y certificado autofirmado, solo para tu red local.
    ctx = ssl._create_unverified_context()
    ctx.set_ciphers("ALL:!aNULL:!DH")
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1
    except Exception:
        pass

for name in ("avctKVM.jar", "avctKVMIOWin64.jar", "avctVMAPI_DLLWin64.jar"):
    dest = base / name
    if not (dest.exists() and dest.stat().st_size):
        print(f"Descargando {name}...")
        with urllib.request.urlopen(f"{source}/software/{name}",
                                    context=ctx, timeout=30) as r:
            dest.write_bytes(r.read())
    if name != "avctKVM.jar":
        with zipfile.ZipFile(dest) as z:
            z.extractall(lib)

sec = base / "java_security_overrides"
sec.write_text(
    "jdk.tls.disabledAlgorithms=RC4, DES, MD5withRSA, DH keySize < 1024, EC keySize < 224\n"
)
passwd = getpass.getpass("Contrasena de la iDRAC (no se muestra): ")
cmd = [
    str(java), "-cp", str(base / "avctKVM.jar"),
    f"-Djava.library.path={lib}",
    f"-Djava.security.properties={sec}",
    "com.avocent.idrac.kvm.Main",
    f"ip={args.idrac}", f"kmport={args.port}", f"vport={args.port}",
    f"user={args.user}", f"passwd={passwd}",
    "apcp=1", "version=2", "reconnect=2", "vmprivilege=true",
    f"helpurl=https://{args.idrac}/help/contents.html",
]
print("Lanzando consola (la contrasena no se imprime)...")
raise SystemExit(subprocess.call(cmd))
