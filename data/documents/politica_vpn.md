---
topic: acceso_vpn
fecha: 2023-11-02
reliability: 0.9
---
# Política de acceso VPN

- Todo acceso remoto a la red interna debe hacerse mediante el cliente VPN
  corporativo (NimbusConnect).
- Es obligatorio tener activo el segundo factor de autenticación (MFA).
- La VPN corta la sesión automáticamente tras 8 horas de inactividad.
- Problemas de conexión comunes: certificado expirado (reinstalar cliente) o
  bloqueo de firewall del ISP en el puerto 1194 (UDP).
