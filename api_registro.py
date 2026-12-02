from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional

# Inicializar la aplicación FastAPI
app = FastAPI(title="API de Registro de Usuarios", version="1.0.0")

# Simulación de base de datos en memoria
usuarios_db: dict[str, dict] = {}


class Rol(str, Enum):
    """Enum para definir los roles permitidos."""
    USUARIO = "usuario"
    ADMIN = "admin"


class UsuarioCreate(BaseModel):
    """Modelo de Pydantic para validar los datos de creación de usuario."""
    nombre: str
    email: EmailStr
    contrasena: str
    rol: Rol = Rol.USUARIO  # Por defecto es 'usuario'

    @field_validator("contrasena")
    @classmethod
    def validar_contrasena(cls, v: str) -> str:
        """Valida que la contraseña tenga al menos 8 caracteres."""
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("nombre")
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        """Valida que el nombre no esté vacío."""
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()


@app.post("/usuarios", status_code=201, response_model=dict)
def registrar_usuario(usuario: UsuarioCreate):
    """
    Endpoint para registrar un nuevo usuario.

    - **email**: Email válido (validado por Pydantic EmailStr)
    - **contrasena**: Contraseña de al menos 8 caracteres
    - **rol**: Rol del usuario, por defecto 'usuario', solo puede ser 'usuario' o 'admin'
    """
    # Verificar si el usuario ya existe
    if usuario.email in usuarios_db:
        raise HTTPException(
            status_code=409,
            detail="El usuario con este email ya existe"
        )

    # Guardar el usuario en la base de datos simulada
    usuarios_db[usuario.email] = {
        "nombre": usuario.nombre,
        "email": usuario.email,
        "rol": usuario.rol.value,
        # En producción, la contraseña debería ser hasheada (ej: bcrypt)
        "contrasena": usuario.contrasena
    }

    # Retornar mensaje de éxito
    return {
        "mensaje": "Usuario registrado exitosamente",
        "usuario": {
            "nombre": usuario.nombre,
            "email": usuario.email,
            "rol": usuario.rol.value
        }
    }


@app.get("/usuarios", response_model=list)
def listar_usuarios():
    """
    Endpoint para listar todos los usuarios registrados.
    Útil para verificar que el registro funcionó correctamente.
    """
    return list(usuarios_db.values())


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
#
# 1. INSTALAR DEPENDENCIAS:
#    pip install fastapi uvicorn pydantic[email]
#
# 2. EJECUTAR EL SERVIDOR CON UVICORN:
#    uvicorn main:app --reload --host 0.0.0.0 --port 8000
#
#    - `main` es el nombre del archivo (main.py)
#    - `app` es el nombre de la instancia de FastAPI
#    - `--reload` reinicia el servidor automáticamente al guardar cambios
#    - `--host 0.0.0.0` permite acceso desde otras máquinas
#    - `--port 8000` puerto donde se ejecuta el servidor
#
# 3. DOCUMENTACIÓN INTERACTIVA:
#    Una vez iniciado el servidor, abre en tu navegador:
#    - Swagger UI: http://localhost:8000/docs
#    - ReDoc: http://localhost:8000/redoc
#
# 4. PROBAR EL ENDPOINT CON CURL:
#
#    a) Registrar un usuario con rol por defecto ('usuario'):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "contrasena": "miClave123"
#         }'
#
#    b) Registrar un usuario con rol 'admin':
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Ana García",
#             "email": "ana.garcia@example.com",
#             "contrasena": "otraClave456",
#             "rol": "admin"
#         }'
#
#    c) Intentar registrar un usuario duplicado (debe devolver error 409):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "contrasena": "miClave123"
#         }'
#
#    d) Intentar registrar con contraseña inválida (menos de 8 caracteres):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Carlos López",
#             "email": "carlos@example.com",
#             "contrasena": "123"
#         }'
#
#    e) Intentar registrar con un rol inválido:
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "María Ruiz",
#             "email": "maria@example.com",
#             "contrasena": "claveValida1",
#             "rol": "superadmin"
#         }'
#
# 5. PROBAR DESDE EL NAVEGADOR:
#    - Ve a http://localhost:8000/docs
#    - Busca el endpoint POST /usuarios
#    - Haz clic en "Try it out"
#    - Ingresa los datos en el campo "Body"
#    - Haz clic en "Execute"
#    - Revisa la respuesta en la sección "Response Body"
#
# 6. LISTAR USUARIOS REGISTRADOS:
#    curl http://localhost:8000/usuarios
#
# =============================================================================