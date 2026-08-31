
Proyecto de monitorización de servicios mediante Docker. El sistema utiliza un contenedor con Python para comprobar periódicamente el estado de un servidor web Nginx, almacenar los resultados y ofrecer una API para consultar el estado del servicio.

1. Crear la estructura del proyecto

Creamos la carpeta principal y las carpetas app y data:

sudo mkdir docker-monitor
cd docker-monitor
sudo mkdir app
sudo mkdir data

La estructura inicial es:

docker-monitor/
├── app/
└── data/
2. Crear el monitor en Python

Dentro de app creamos monitor.py:

cd app
sudo nano monitor.py

monitor.py realiza las siguientes funciones:

Comprueba periódicamente el servicio web.
Mide el tiempo de respuesta.
Registra el código HTTP recibido.
Guarda los resultados en status.json.
Guarda un histórico en monitor.log.
Utiliza las variables de entorno INTERVAL y TARGET_URL.
3. Crear la API

En la misma carpeta creamos server.py:

sudo nano server.py

La API proporciona dos endpoints:

/health: comprueba que la API está funcionando.
/status: muestra el último resultado registrado por monitor.py.

La API escucha en el puerto 8000.

4. Crear el Dockerfile

Volvemos a la carpeta principal:

cd ..
sudo nano Dockerfile

El Dockerfile utiliza Python 3.12 sobre Alpine, copia los archivos de la aplicación al contenedor y establece monitor.py como programa predeterminado:

FROM python:3.12-alpine

WORKDIR /app

COPY app/ /app/

RUN mkdir -p /app/data

EXPOSE 8000

CMD ["python", "monitor.py"]
5. Construir la imagen

Desde la carpeta docker-monitor construimos la imagen:

sudo docker build -t server-monitor:1.0 .

Comprobamos que se ha creado correctamente:

sudo docker images
6. Crear la red Docker

Creamos una red para permitir la comunicación entre los contenedores:

sudo docker network create monitor-net

Comprobamos la red:

sudo docker network ls
7. Crear el servidor web Nginx

Creamos el contenedor web utilizando la imagen nginx:alpine:

sudo docker run -d --name web --network monitor-net nginx:alpine

Comprobamos que está funcionando:

sudo docker ps

También podemos comprobar Nginx desde el propio contenedor:

sudo docker exec web wget -qO- http://localhost
8. Crear el volumen para los datos

Creamos un volumen Docker para conservar los resultados aunque eliminemos el contenedor:

sudo docker volume create monitor-data

Comprobamos su creación:

sudo docker volume ls
9. Crear el contenedor monitor

Creamos el contenedor que ejecutará monitor.py:

sudo docker run -d \
  --name monitor \
  --network monitor-net \
  -v monitor-data:/app/data \
  -e INTERVAL=30 \
  -e TARGET_URL=http://web \
  server-monitor:1.0

El monitor comprueba el servicio web cada 30 segundos.

Podemos consultar sus logs:

sudo docker logs monitor

Y comprobar los archivos generados:

sudo docker exec -it monitor sh
ls -l /app/data
cat /app/data/status.json
10. Crear el contenedor de la API

Utilizamos la misma imagen, pero sobrescribimos el CMD del Dockerfile para ejecutar server.py:

sudo docker run -d \
  --name monitor-api \
  --network monitor-net \
  -v monitor-data:/app/data \
  -p 8000:8000 \
  server-monitor:1.0 \
  python server.py

Comprobamos los contenedores:

sudo docker ps
11. Comprobar la API

Comprobamos el endpoint /health:

sudo curl http://localhost:8000/health

Respuesta esperada:

{"status":"OK"}

A continuación consultamos /status:

sudo curl http://localhost:8000/status

Este endpoint muestra la información registrada por monitor.py sobre el servicio web monitorizado.

También podemos acceder desde un navegador mediante:

http://IP_DE_LA_VM:8000/status
12. Probar la detección de errores

Detenemos temporalmente el servidor web:

sudo docker stop web

Esperamos aproximadamente 30 segundos y consultamos los logs:

sudo docker logs monitor

El monitor debe registrar un error al no poder acceder al servicio web.

Volvemos a iniciar Nginx:

sudo docker start web

Después de la siguiente comprobación, los logs deberían mostrar que el servicio vuelve a responder correctamente, normalmente con un código HTTP 200.

13. Comprobar el DNS de Docker

La red monitor-net permite que los contenedores se comuniquen utilizando sus nombres.

Comprobamos la resolución del nombre web desde monitor:

sudo docker exec monitor ping -c 3 web

Esto demuestra que Docker DNS permite localizar el contenedor web mediante su nombre.

14. Comprobar las variables de entorno

Podemos consultar las variables del contenedor:

sudo docker exec monitor env

Entre ellas encontraremos:

INTERVAL=30
TARGET_URL=http://web
15. Comprobar la persistencia del volumen

Eliminamos el contenedor monitor:

sudo docker rm -f monitor

El volumen monitor-data no se elimina, por lo que los datos permanecen almacenados.

Creamos nuevamente el contenedor utilizando el mismo volumen:

sudo docker run -d \
  --name monitor \
  --network monitor-net \
  -v monitor-data:/app/data \
  -e INTERVAL=30 \
  -e TARGET_URL=http://web \
  server-monitor:1.0

Comprobamos que los archivos siguen disponibles:

sudo docker exec monitor cat /app/data/status.json

Y:

sudo docker exec monitor cat /app/data/monitor.log

Esto demuestra que los datos almacenados en el volumen monitor-data son independientes del ciclo de vida del contenedor y permanecen aunque el contenedor monitor sea eliminado.

Arquitectura final
                         monitor-net
                              │
              ┌───────────────┼───────────────┐
              │               │               │
         ┌────▼────┐    ┌─────▼─────┐   ┌────▼──────┐
         │   web   │◄───│  monitor  │   │monitor-api│
         │  Nginx  │    │ monitor.py│   │ server.py │
         └─────────┘    └─────┬─────┘   └─────┬──────┘
                              │               │
                              └───────┬───────┘
                                      │
                               ┌──────▼──────┐
                               │ monitor-data│
                               │   volumen   │
                               └─────────────┘
