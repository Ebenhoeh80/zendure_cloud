# Política de seguridad

> English primary version: [SECURITY.md](SECURITY.md) · Deutsche Fassung: [SECURITY.de.md](SECURITY.de.md) · Version française: [SECURITY.fr.md](SECURITY.fr.md) · Versión en español: [SECURITY.es.md](SECURITY.es.md)

Esta política se aplica a este repositorio.

## Versiones compatibles

Solo la **última versión publicada** recibe correcciones de seguridad. Actualiza primero y comprueba si el problema sigue existiendo.

## Notificar una vulnerabilidad

1. **No abras un issue público.**
2. Abre la pestaña **Security** del repositorio y elige **Report a vulnerability** (notificación privada de vulnerabilidades en GitHub).
3. Describe lo que has encontrado, cómo reproducirlo, qué versión está afectada y cuál es el impacto.

Trabajo en este proyecto en mi tiempo libre y respondo según mis posibilidades, normalmente en pocos días. Trabajaré contigo en una divulgación coordinada y, si lo deseas, te daré crédito por ello.

## Qué está incluido en el alcance

- El código de la integración en `custom_components/zendure_cloud` y su ZIP de versión.
- Cómo la integración almacena, registra y transmite la contraseña de la cuenta, los tokens y la clave pública de la aplicación.

Fuera del alcance: las vulnerabilidades del servicio en la nube del fabricante, del firmware de los dispositivos o de Home Assistant en sí. Notifícalas al fabricante o al proyecto correspondiente.

## Notas sobre esta integración

- La contraseña de la cuenta se guarda en el almacenamiento de configuración de Home Assistant. La clave RSA pública de la app está incluida en el código y en el ZIP publicado; es un dato público del protocolo, no una credencial de cuenta. Protege el acceso a tu configuración de Home Assistant y a las copias de seguridad, que contienen la contraseña.
- Las contraseñas, los tokens, los datos de la cuenta y los identificadores de dispositivo nunca deben aparecer en los registros ni en los diagnósticos. La descarga de diagnósticos los oculta. Si encuentras alguno que no esté oculto, es una vulnerabilidad: notifícalo en privado.
- La conexión MQTT en tiempo real usa TCP sin cifrado en el puerto 1883 por defecto. En 0.12.0 existe un modo TLS opcional en el puerto 8883, pero la verificación del certificado no está establecida y el modo solo cifra sin verificar la cadena de confianza. El código no utiliza TLS. No se ha comprobado si el broker ofrece TLS. Por tanto, la contraseña del broker y el token de sesión viajan sin cifrar por la red, y el token se usa como ID de cliente MQTT. Quien pueda leer el tráfico entre tu host de Home Assistant y el broker puede leer ambos. Que la integración pueda corregir esto depende de si el broker ofrece TLS.
- La clave pública de la app es pública por diseño. No publiques contraseñas, tokens de sesión o del broker, datos de cuenta ni identificadores de dispositivo en issues ni en pull requests.
