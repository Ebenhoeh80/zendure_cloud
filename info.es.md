# Zendure Cloud (solo lectura)

> English primary version: [English](info.md) · Deutsche Fassung: [Deutsch](info.de.md) · Version française: [Français](info.fr.md) · Versión en español: **Español**

Integración de Home Assistant solo de lectura para dispositivos Zendure de tu cuenta de Zendure. Usa el mismo servicio en la nube que la app de Zendure. Estado: 2.1.0 estable de solo lectura; la interfaz de la nube no está documentada oficialmente. No está afiliada a Zendure.

## Funciones

- **Smart Meter D0:** potencia total, potencia por fase, energía total y exportación, energía de hoy.
- **SolarFlow 800 Pro2:** estado de carga y límites de la batería, temperatura de la batería, límite de salida, potencia máxima del inversor.
- **Sistema HEMS:** límite máximo de carga, límite máximo de descarga y corriente máxima en solo lectura.
- **Dispositivos propios y compartidos:** también se encuentran los dispositivos compartidos con tu cuenta (acceso de invitado o acceso familiar a través del sistema del hogar). Una cuenta de invitado funciona cuando el sistema se comparte con ella.
- **Solo consulta HTTPS:** los valores se leen de la nube de Zendure mediante consultas HTTPS (60 segundos por defecto). La integración no se conecta a ningún broker MQTT.
- Los valores no confirmados (hipótesis) se crean, pero están desactivados por defecto. Cada sensor tiene el atributo `evidence_status` (`verified`, `derived` o `hypothesis`).

## Configuración

1. Ajustes, Dispositivos y servicios, **Añadir integración**, buscar "Zendure Cloud (read-only)".
2. Introduce la cuenta y la contraseña. La clave pública de la app de Zendure está incluida en este proyecto y no es una credencial de cuenta.
3. Opcional: cambia el intervalo de consulta en Ajustes > Dispositivos y servicios > Zendure Cloud (solo lectura) > Configurar. Predeterminado: 60 segundos; rango de 10 a 300 segundos. Los intervalos más cortos envían más solicitudes a la nube.

## Límites

- Solo lectura: la integración no puede cambiar ajustes ni controlar dispositivos.
- Una sesión activa por cuenta: en nuestras pruebas, iniciar sesión aquí cerró la sesión de la app de Zendure.
- Zendure no documenta esta API de la nube. Puede cambiar sin previo aviso y entonces la integración deja de funcionar.
- Los valores no están calibrados. No los uses para facturación.
- Seguridad: la contraseña de la cuenta y la clave pública de la app se guardan en texto plano en la entrada de configuración de Home Assistant.
- Seguridad: la integración usa únicamente consultas HTTPS a la nube y no se conecta a ningún broker MQTT.

Documentación completa, solución de problemas y riesgos: [README](https://github.com/Ebenhoeh80/zendure_cloud/blob/main/README.es.md).
