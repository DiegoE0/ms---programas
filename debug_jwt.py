#!/usr/bin/env python3
"""
Script para depurar y generar tokens JWT válidos.
"""
import sys
from datetime import datetime, timedelta, timezone
from app.core.config import get_settings
from app.core.security import create_access_token, decode_access_token

settings = get_settings()

print("=" * 60)
print("DEBUG JWT — ms-programas")
print("=" * 60)
print(f"\n✓ JWT_SECRET_KEY: {settings.JWT_SECRET_KEY}")
print(f"✓ JWT_ALGORITHM: {settings.JWT_ALGORITHM}")
print(f"✓ EXPIRACIÓN: ∞ (Sin límite - token indefinido)")

# Generar un token de prueba
print("\n" + "=" * 60)
print("1. GENERAR TOKEN DE PRUEBA")
print("=" * 60)

payload = {
    "sub": "usuario123",
    "email": "usuario@example.com",
    "nombre": "Usuario Test",
}

token = create_access_token(payload)
print(f"\n✓ Token generado:\n{token}\n")

# Intentar decodificar
print("=" * 60)
print("2. VERIFICAR DECODIFICACIÓN")
print("=" * 60)

try:
    decoded = decode_access_token(token)
    print(f"\n✓ Token decodificado exitosamente:")
    for key, value in decoded.items():
        print(f"  - {key}: {value}")
except Exception as e:
    print(f"\n✗ Error al decodificar: {e}")
    sys.exit(1)

# Verificar headers de curl
print("\n" + "=" * 60)
print("3. COMANDO CURL PARA PROBAR")
print("=" * 60)
print(f"\ncurl -H \"Authorization: Bearer {token}\" \\")
print(f"     http://127.0.0.1:8005/api/v1/programas\n")

print("=" * 60)
print("INSTRUCCIONES:")
print("=" * 60)
print("""
1. Copia el token de arriba
2. Ejecuta el comando curl con el header Authorization: Bearer <token>
3. Si recibe 401 "Token JWT inválido o expirado":
   
   a) VERIFICAR JWT_SECRET_KEY:
      - Confirma que en .env tienes: JWT_SECRET_KEY=OejqeS_24a_jrjAyIFEtZFgoAnv-TrNi3Vsrj4W1G7Q
      - Si cambió la secret key, los tokens antiguos no funcionarán
   
   b) VERIFICAR EXPIRACIÓN:
      - Los tokens expiran cada 60 minutos (JWT_EXPIRATION_MINUTES)
      - Usa un token recién generado
   
   c) VERIFICAR HEADER:
      - Debe ser exactamente: "Authorization: Bearer <token>"
      - Sin saltos de línea ni caracteres extra
""")
