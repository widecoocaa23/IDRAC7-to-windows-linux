# Consola virtual iDRAC 7 en Windows y Linux sin JNLP

Lanzador portable para abrir la consola virtual de una iDRAC 7 en Windows
y Linux actuales, sin pelearte con Java Web Start ni con el TLS antiguo
de la iDRAC. Probado en Windows y en Debian 13 contra una iDRAC 7 real.

## El problema

La consola virtual de la iDRAC 7 exige Java antiguo y un lanzador JNLP que
los sistemas actuales ya no traen. Además, la iDRAC negocia un TLS tan
viejo que los navegadores modernos lo rechazan.

## La solución

Este script:

1. Descarga los componentes de la consola (`avctKVM.jar` y las librerías
   nativas de tu sistema) desde un proxy local de tu red, o directamente
   de la propia iDRAC.
2. Los abre con un **Java 8 portable** en su propia carpeta, sin instalar
   Java antiguo en todo el sistema.
3. Conecta con el puerto de presencia remota de la iDRAC (5800 por defecto).

Sin excepciones de seguridad en el navegador y sin exponer la iDRAC a
internet: todo ocurre dentro de tu red local o tu red privada.

## Requisitos

- Windows 64 bits o Linux 64 bits
- Python 3
- Temurin 8 JRE x64 portable: descarga el ZIP o el tar.gz desde
  [Adoptium](https://adoptium.net/temurin/releases/?version=8) y deja la
  carpeta `jdk8u*-jre` junto al script o en `~/java/` en Linux.

## Uso en Windows

```bat
py consola.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
```

## Uso en Linux

```bash
python3 consola-linux.py --idrac 192.168.1.120 --proxy http://192.168.1.10:18080
```

El `consola.sh` incluido es el lanzador equivalente al `.bat`: edítalo
con tu IP y tu proxy, dale permiso de ejecución con `chmod +x consola.sh`
y ejecútalo.

- `--idrac`: IP de tu iDRAC (obligatorio).
- `--proxy`: proxy local que sirve los archivos de `/software/` de la
  iDRAC con TLS moderno (opcional; sin proxy descarga directo de la iDRAC
  negociando su TLS heredado).
- `--user`: usuario de la iDRAC (por defecto `admin`).
- `--port`: puerto de presencia remota (por defecto `5800`; míralo en
  Consola/Medios → Configuración de tu iDRAC).

La contraseña se pide oculta al lanzar y no se guarda en ningún sitio.

El `consola.bat` incluido es un lanzador de doble clic: edítalo con tu IP
y tu proxy.


## Seguridad

- No expongas nunca la iDRAC a internet con un puerto abierto. Úsala en
  red local o a través de una VPN/red privada tipo Tailscale.
- Java 8 queda aislado en su carpeta y solo se usa para esta consola.
- Los JAR se descargan de tu propia iDRAC o de tu proxy local, no de
  terceros.

## Licencia

MIT. Úsalo, compártelo y mejóralo.
