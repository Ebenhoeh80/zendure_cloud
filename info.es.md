# Zendure Cloud (solo lectura)

> English primary version: [English](info.md) · Deutsche Fassung: [Deutsch](info.de.md) · Version française: [Français](info.fr.md) · Versión en español: **Español**

Integración de Home Assistant solo de lectura para dispositivos Zendure de tu cuenta de Zendure. Usa el mismo servicio en la nube que la app de Zendure. Estado: 1.0.1 estable de solo lectura; la interfaz de la nube no está documentada oficialmente. No está afiliada a Zendure.

## Funciones

- **Smart Meter D0:** potencia total, potencia por fase, energía total y exportación, energía de hoy.
- **SolarFlow 800 Pro2:** estado de carga y límites de la batería, temperatura de la batería, límite de salida, potencia máxima del inversor.
- **Dispositivos propios y compartidos:** también se encuentran los dispositivos compartidos con tu cuenta (acceso de invitado o acceso familiar a través del sistema del hogar). Una cuenta de invitado funciona cuando el sistema se comparte con ella.
- **Valores en vivo:** el broker MQTT de la nube de Zendure entrega valores en vivo del Smart Meter y del SolarFlow, entre las consultas (60 segundos por defecto). La integración solo los lee.
- Los valores no confirmados (hipótesis) se crean, pero están desactivados por defecto. Cada sensor tiene el atributo `evidence_status` (`verified`, `derived` o `hypothesis`).

## Configuración

1. Ajustes, Dispositivos y servicios, **Añadir integración**, buscar "Zendure Cloud (read-only)".
2. Introduce la cuenta, la contraseña y la clave pública de la app de Zendure. La clave no forma parte de este proyecto; tienes que obtenerla tú mismo.
3. Opcional: cambia el intervalo de consulta en Ajustes > Dispositivos y servicios > Zendure Cloud (solo lectura) > Configurar. Predeterminado: 60 segundos; rango de 10 a 300 segundos. Los intervalos más cortos envían más solicitudes a la nube.

## Límites

- Solo lectura: la integración no puede cambiar ajustes ni controlar dispositivos.
- Una sesión activa por cuenta: en nuestras pruebas, iniciar sesión aquí cerró la sesión de la app de Zendure.
- Zendure no documenta esta API de la nube. Puede cambiar sin previo aviso y entonces la integración deja de funcionar.
- Los valores no están calibrados. No los uses para facturación.
- Seguridad: la contraseña de la cuenta y la clave pública de la app se guardan en texto plano en la entrada de configuración de Home Assistant.
- Seguridad: la conexión MQTT en vivo es TCP simple en el puerto 1883, sin TLS. La contraseña del broker y el token de sesión viajan sin cifrar. El token de sesión se usa como ID de cliente MQTT.

Documentación completa, solución de problemas y riesgos: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.es.md).
