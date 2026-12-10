# FastAPI: catálogo de películas

Proyecto escolar de Arquitectura Web. Incluye API REST con JWT, operaciones CRUD con SQLAlchemy/SQLite y una interfaz HTML/CSS/JavaScript servida por la misma aplicación.

## Ejecutar localmente

1. Crea el entorno e instala dependencias:
   ```powershell
   python -m venv vnv
   .\vnv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Copia `.env.example` como `.env` y configura `SECRET_KEY`, `ADMIN_EMAIL` y `ADMIN_PASSWORD`.
3. Inicia el servidor:
   ```powershell
   .\vnv\Scripts\python.exe -m uvicorn main:app --reload
   ```
4. Abre `http://127.0.0.1:8000/` para el frontend y `http://127.0.0.1:8000/docs` para Swagger.

La interfaz permite iniciar sesión, listar películas, crear, editar y eliminar registros. La API mantiene el token JWT en `sessionStorage` y lo envía como `Bearer` en las rutas protegidas.

## Publicar en Render

El archivo `render.yaml` define el servicio web. Conecta este repositorio en Render y configura las variables de entorno `SECRET_KEY`, `ADMIN_EMAIL` y `ADMIN_PASSWORD`. El despliegue sirve la interfaz desde el mismo dominio de la API. Al terminar, verifica `/docs` y `/` en la URL asignada.

La base SQLite del despliegue es temporal en plataformas con disco efímero: sus datos pueden reiniciarse al volver a desplegar o reiniciar el servicio. Para uso persistente, conecta PostgreSQL.
