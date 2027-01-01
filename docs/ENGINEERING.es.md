# Ingeniería: arquitectura, flujo de datos, errores y controles de calidad

> Español · English primary: [ENGINEERING.md](ENGINEERING.md) · Deutsch: [ENGINEERING.de.md](ENGINEERING.de.md) · Français: [ENGINEERING.fr.md](ENGINEERING.fr.md)

> **Implementación actual:** commit `2e5913d`, línea de release `v2.1.0`, solo consultas HTTPS a la nube. La evidencia histórica MQTT se conserva con fecha en changelogs/releases y no describe la arquitectura actual.

## Arquitectura

- `client/api.py`: inicio de sesión, lista propia/compartida, HEMS, SolarFlow y contador D0 mediante HTTPS `POST` firmado.
- `client/crypto.py`/`const.py`: clave pública incluida y firma de solicitudes.
- `client/mapping.py`: valores con estado `verified`, `derived` o `hypothesis`.
- `coordinator.py`: consulta, recuperación de dispositivos, valores retenidos 120 s, HEMS, integración energética y reautenticación.
- `sensor.py`/`entity.py`: entidades sensor e identificadores únicos estables.
- `diagnostics.py`: diagnóstico con datos sensibles redactados.
- Sin cliente MQTT, broker, topic, publicación ni control de dispositivos.

## Flujo de datos

```text
configuración/coordinador -> login HTTPS -> dispositivos propios -> sistemas compartidos
-> HEMS -> detalle SolarFlow/D0 -> mapping -> coordinador -> entidades
```

Cada consulta:

1. Inicia sesión si no existe una sesión activa.
2. Lee los dispositivos propios.
3. Lee los sistemas domésticos compartidos y combina por ID.
4. Recupera dispositivos conocidos del registro de Home Assistant si el descubrimiento los omite.
5. Lee detalles D0/SolarFlow aislando errores por dispositivo.
6. Lee los límites HEMS.
7. Integra las energías estimadas de batería/PV.
8. Conserva como máximo 120 s los valores conocidos de un dispositivo con detalle fallido.

## Sesiones y transporte

- Solo HTTPS, 30 s de espera por solicitud.
- Base predeterminada `https://app.zendure.tech/v2/`.
- Una URL regional solo se usa si comienza por `https://`.
- 401: un inicio de sesión nuevo y una única reconsulta.
- Segundo rechazo: reautenticación obligatoria.
- Los campos IoT heredados no se usan.

## HEMS y HEMS desactivado

`hems/system/list` lee los primeros 50 sistemas. `hems/system/detail` proporciona límites de carga, descarga y corriente.

Si el descubrimiento de HEMS omite un SolarFlow conocido, el coordinador recupera ID y modelo del registro HA y consulta directamente `device/solarFlow/detail`. El readback del 2027-01-01 mantuvo 55/55 entidades disponibles durante más de 14 horas, con HEMS de 1200 W/800 W/63 A.

## Errores

- Fallo global de nube: entidades no disponibles, siguiente intento con el intervalo normal.
- Fallo compartido: dispositivos propios activos, caché compartida 3600 s, ruta compartida pausada 600 s.
- Fallo de detalle de un dispositivo: valores retenidos como máximo 120 s.
- HEMS fallido: límites retenidos como máximo 120 s, D0/SolarFlow independientes.
- Datos de energía almacenados inválidos: totales reiniciados con aviso.

## Calidad

CI: Ruff, formato, pytest, consistencia de release, cobertura integración/cliente, MyPy, Hassfest, HACS y CodeQL. Mínimo: 224 pruebas + 5 subpruebas, cobertura >=95 %, ninguna fuga de credenciales.

## Opciones rechazadas

- Transporte MQTT eliminado.
- Escritura, control D0, control SolarFlow y arbitraje HEMS fuera del alcance.
- Sin superposición live: el polling HTTP es la fuente completa.

Véase [LESSONS_LEARNED.es.md](LESSONS_LEARNED.es.md), [API.es.md](API.es.md) y [entity-catalog.es.md](entity-catalog.es.md).
