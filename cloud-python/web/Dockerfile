# Selecciona una imagen de python
FROM python:3.11-alpine
# Establece el directorio de trabajo
WORKDIR /app
# Copia los archivos necesarios al contenedor
COPY requirements.txt . 
# RUN instala las dependencias
RUN pip install -r requirements.txt
# Copia el resto de los archivos de la aplicación
COPY . .
# Expone el puerto 8080
EXPOSE 8080

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]