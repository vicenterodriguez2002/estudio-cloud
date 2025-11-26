# Proyecto Cloud Python - API con FastAPI y MariaDB

## 📋 Descripción

Este proyecto es una aplicación web containerizada que consiste en una API REST desarrollada con **FastAPI** y una base de datos **MariaDB**. La aplicación proporciona un endpoint para consultar información de empleados almacenada en la base de datos.

## 🏗️ Arquitectura

El proyecto utiliza **Docker Compose** para orquestar dos servicios:

```
┌─────────────────────────────────────────┐
│  Servicio Web (FastAPI)                 │
│  Puerto: 8080                           │
│  Framework: FastAPI + Uvicorn           │
└──────────────┬──────────────────────────┘
               │
               │ Conexión MySQL
               ▼
┌─────────────────────────────────────────┐
│  Servicio DB (MariaDB 11)               │
│  Puerto: 3306 (interno)                 │
│  Base de datos: empresa                 │
└─────────────────────────────────────────┘
```

## 🚀 Componentes

### 1. Servicio Web (`web`)

- **Base**: Python 3.11 Alpine
- **Framework**: FastAPI
- **Servidor**: Uvicorn
- **Puerto**: 8080
- **Dependencias**:
  - `fastapi`: Framework web moderno y rápido
  - `uvicorn`: Servidor ASGI
  - `mysql-connector-python`: Conector para MariaDB/MySQL

**Endpoint disponible:**
- `GET /empleados`: Retorna la lista de todos los empleados en formato JSON

### 2. Servicio Base de Datos (`db`)

- **Imagen**: MariaDB 11
- **Contraseña root**: `1234`
- **Bases de datos**:
  - `testdb`: Base de datos por defecto
  - `empresa`: Base de datos principal con tabla de empleados
- **Volumen persistente**: Los datos se almacenan en el volumen `dbdata`
- **Healthcheck**: Verifica que la base de datos esté lista antes de iniciar el servicio web

## 📂 Estructura del Proyecto

```
cloud-python/
│
├── docker-compose.yml          # Orquestación de servicios
├── init.sql                    # Script de inicialización de BD
├── README.md                   # Esta documentación
│
├── web/
│   ├── Dockerfile             # Imagen de la aplicación Python
│   ├── app.py                 # Código principal de FastAPI
│   └── requirements.txt       # Dependencias Python
│
└── data/
    └── db/                    # Datos persistentes de MariaDB
```

## 🛠️ Instalación y Uso

### Prerrequisitos

- Docker Desktop instalado
- Docker Compose incluido

### Iniciar el proyecto

1. **Clonar o navegar al directorio del proyecto:**
   ```powershell
   cd C:\Users\vicen\Desktop\estudio-eva-cloud\cloud-python
   ```

2. **Levantar los servicios:**
   ```powershell
   docker compose up -d --build
   ```

3. **Verificar que los contenedores estén corriendo:**
   ```powershell
   docker compose ps
   ```

### Acceder a la aplicación

- **API Web**: http://localhost:8080/empleados
- **Documentación interactiva**: http://localhost:8080/docs

### Comandos útiles

**Ver logs:**
```powershell
# Todos los servicios
docker compose logs -f

# Solo el servicio web
docker compose logs -f web

# Solo la base de datos
docker compose logs -f db
```

**Acceder a la base de datos:**
```powershell
docker exec -it cloud-python-db-1 mariadb -uroot -p1234
```

**Detener los servicios:**
```powershell
docker compose down
```

**Detener y eliminar volúmenes (borra todos los datos):**
```powershell
docker compose down -v
```

**Reiniciar servicios:**
```powershell
docker compose restart
```

## 💾 Base de Datos

### Esquema de la tabla `empleados`

| Campo  | Tipo         | Descripción              |
|--------|--------------|--------------------------|
| id     | INT          | ID auto-incremental (PK) |
| nombre | VARCHAR(100) | Nombre del empleado      |
| cargo  | VARCHAR(100) | Cargo del empleado       |

### Datos iniciales

El archivo `init.sql` crea la base de datos `empresa` y la tabla `empleados` con 3 registros de ejemplo:

```sql
+----+--------------+---------------+
| id | nombre       | cargo         |
+----+--------------+---------------+
|  1 | Carlos Soto  | Administrador |
|  2 | Ana Ruiz     | Diseñadora    |
|  3 | Pedro Castro | Desarrollador |
+----+--------------+---------------+
```

## 🔧 Configuración

### Variables de entorno

El servicio `db` utiliza las siguientes variables:
- `MYSQL_ROOT_PASSWORD`: Contraseña del usuario root (1234)
- `MYSQL_DATABASE`: Base de datos por defecto (testdb)

### Healthcheck

El servicio de base de datos incluye un healthcheck que:
- Verifica la conexión cada 5 segundos
- Espera hasta 10 segundos por respuesta
- Reintenta hasta 10 veces
- Tiene un período de inicio de 20 segundos

Esto asegura que el servicio web solo inicie cuando la base de datos esté completamente operativa.

## 🐛 Solución de Problemas

### El contenedor `db` falla el healthcheck

**Causa**: MariaDB 11 usa `healthcheck.sh` en lugar de `mysqladmin`.

**Solución**: El `docker-compose.yml` ya está configurado correctamente con:
```yaml
healthcheck:
  test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
```

### Error de conexión desde el servicio web

**Verificar**:
1. Que el servicio `db` esté saludable: `docker compose ps`
2. Que el nombre del host sea `db` en `app.py`
3. Que las credenciales sean correctas (root/1234)



## 🧩 Código de Docker (comentado)

### docker-compose.yml

```yaml
services:

  web:
    build: ./web                 # Construye la imagen usando el Dockerfile del directorio ./web
    ports:
      - "8080:8080"            # Mapea 8080 del host -> 8080 del contenedor
    depends_on:
      db:
        condition: service_healthy  # Espera a que la BD esté healthy antes de levantar "web"

  db:
    image: mariadb:11            # Imagen oficial de MariaDB v11
    restart: always              # Reinicia automáticamente si se detiene
    environment:
      MYSQL_ROOT_PASSWORD: 1234  # Contraseña del usuario root (solo desarrollo)
      MYSQL_DATABASE: testdb     # Crea la BD inicial "testdb" en el primer arranque
    volumes:
      - dbdata:/var/lib/mysql    # Volumen nombrado para persistencia de datos
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql  # Script SQL que se ejecuta solo la primera vez
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"] # Healthcheck nativo de la imagen
      interval: 5s               # Frecuencia de chequeo
      timeout: 10s               # Tiempo máximo de espera por chequeo
      retries: 10                # Número de reintentos antes de marcar "unhealthy"
      start_period: 20s          # Tiempo de gracia para el arranque inicial

volumes:
  dbdata:                        # Declaración del volumen nombrado
```

### web/Dockerfile

```dockerfile
# Imagen base ligera de Python 3.11 (Alpine)
FROM python:3.11-alpine

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copia primero las dependencias para aprovechar la caché de Docker
COPY requirements.txt .

# Instala dependencias de Python
RUN pip install -r requirements.txt

# Copia el resto del código de la aplicación
COPY . .

# Expone el puerto donde escucha Uvicorn dentro del contenedor
EXPOSE 8080

# Comando por defecto: inicia el servidor ASGI de FastAPI
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
```

Con estos archivos, `docker compose up -d --build` levanta la base de datos y, cuando está lista, arranca la API FastAPI accesible en `http://localhost:8080/empleados`.

## 🔐 Seguridad

⚠️ **Importante**: Este proyecto es para desarrollo/aprendizaje. Para producción:
- Cambiar las contraseñas por defecto
- Usar variables de entorno para credenciales
- No exponer el puerto de la base de datos
- Implementar autenticación en la API
- Usar HTTPS/TLS

