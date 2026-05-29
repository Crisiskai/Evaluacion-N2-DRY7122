#!/bin/bash

echo "Limpiando ejecuciones anteriores..."
docker rm -f samplerunning 2>/dev/null || true
rm -rf tempdir

echo "Creando estructura temporal..."
mkdir tempdir
mkdir tempdir/templates
mkdir tempdir/static

cp sample_app.py tempdir/.
cp -r templates/* tempdir/templates/.
cp -r static/* tempdir/static/.

echo "Creando Dockerfile..."
echo "FROM python:3.11-slim" >> tempdir/Dockerfile
echo "RUN pip install --no-cache-dir --progress-bar off flask" >> tempdir/Dockerfile
echo "COPY ./static /home/myapp/static/" >> tempdir/Dockerfile
echo "COPY ./templates /home/myapp/templates/" >> tempdir/Dockerfile
echo "COPY sample_app.py /home/myapp/" >> tempdir/Dockerfile
echo "EXPOSE 9999" >> tempdir/Dockerfile
echo "CMD python3 /home/myapp/sample_app.py" >> tempdir/Dockerfile

cd tempdir

echo "Construyendo imagen Docker..."
docker build -t sampleapp .

echo "Ejecutando contenedor en puerto 9999..."
docker run -t -d -p 9999:9999 --security-opt seccomp=unconfined --name samplerunning sampleapp

echo "Contenedores actuales:"
docker ps -a
