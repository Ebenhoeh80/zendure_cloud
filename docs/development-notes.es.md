# Notas de desarrollo

> English primary version: [development-notes.md](development-notes.md) · Deutsche Fassung: [development-notes.de.md](development-notes.de.md) · Version française: [development-notes.fr.md](development-notes.fr.md) · Versión en español: [development-notes.es.md](development-notes.es.md)

Estas notas van dirigidas a colaboradores y mantenedores. Para usuarios, véase el [README](../README.es.md).

## 1. Arquitectura

El repositorio tiene dos capas.

**Biblioteca cliente** (`custom_components/zendure_cloud/client/`):

- `crypto.py`: procesa la clave pública incluida de la aplicación (Base64, SPKI), construye la firma de las solicitudes y el cifrado RSA usado para el inicio de sesión.
- `api.py`: cliente HTTP (`ZendureApi`), gestión de sesiones, búsqueda de dispositivos, tipos de error `ApiError` y `AuthError`.
- `mapping.py`: convierte los datos brutos de la nube en objetos `Measurement` con clave, valor, unidad, estado de evidencia y una breve nota de origen.
- `mqtt_feed.py`: analizador de los mensajes en vivo `/report` y de energía, y el enrutamiento de los temas. Cubierto por pruebas.
- `mqtt_live.py`: flujo en vivo a través del broker MQTT de la nube (paho-mqtt), TCP sin cifrar en el puerto 1883 por defecto; TLS opcional en el puerto 8883 con preflight de RootCA/hoja/emisor/firmas y verificación de cadena Paho. Solo se suscribe y nunca publica.

El paquete cliente no importa Home Assistant. Esto es lo que permite ejecutar las pruebas de la biblioteca sin Home Assistant (véase la sección 2).

**Integración de Home Assistant** (`custom_components/zendure_cloud/`):

- `coordinator.py`: un `DataUpdateCoordinator` que sondea con el intervalo configurado (60 segundos por defecto, `DEFAULT_POLL_INTERVAL_S` en `const.py`; rango de 10 a 300 segundos, `MIN_POLL_INTERVAL_S` y `MAX_POLL_INTERVAL_S`). Las llamadas bloqueantes del cliente se ejecutan en el ejecutor.
  - Un inicio de sesión por sesión. Los tipos de dispositivo no compatibles se omiten.
  - Tras el inicio de sesión, el coordinador inicia el flujo MQTT si la respuesta contiene datos del broker. Los valores en vivo con más de 120 segundos (`MQTT_MAX_AGE_S`) dejan de utilizarse. Un flujo con fallos no detiene el sondeo. Si falla la solicitud de detalle de un dispositivo, este conserva sus últimos valores durante 120 segundos como máximo (`DETAIL_MAX_AGE_S`); después, el dispositivo sale del resultado y sus entidades muestran «no disponible».
  - Si la nube rechaza la sesión (`AuthError`), el coordinador inicia sesión una vez más y repite la consulta.
  - Si el segundo intento también es rechazado, lanza `ConfigEntryAuthFailed`. Home Assistant inicia entonces el flujo de reautenticación.
  - Otros errores de API y de red lanzan `UpdateFailed`, de modo que las entidades quedan no disponibles hasta el siguiente sondeo exitoso.
  - Un inicio de sesión rechazado detiene el flujo MQTT (`_auth_failed`), porque el flujo sigue usando el token rechazado. La reautenticación vuelve a cargar la entrada.
  - Los errores están aislados por dispositivo. Un error de API o datos inesperados en la respuesta de un dispositivo no detienen a los demás. Los datos inesperados se registran una vez por dispositivo.
  - Dispositivos compartidos (acceso de invitado o familiar): un fallo se registra una vez, a nivel informativo. La parte compartida no se vuelve a solicitar durante 10 minutos (`SHARED_RETRY_S` en `client/api.py`). Los dispositivos compartidos del último éxito se conservan durante 3600 segundos como máximo (`SHARED_CACHE_MAX_S`).
- `config_flow.py`: solicita la cuenta y la contraseña, y comprueba el inicio de sesión y la lista de dispositivos con la clave incluida. También contiene el paso de reautenticación para una contraseña cambiada. En las entradas de versión 1 se elimina la copia de la clave si coincide con la integrada; las claves antiguas personalizadas y distintas se conservan por compatibilidad.
- `sensor.py`: un sensor por clave de medición. Cada sensor lleva el atributo `evidence_status`. La plataforma recuerda los IDs únicos que ha creado. Una entidad eliminada del registro de entidades se vuelve a crear en la siguiente actualización, siempre que el dispositivo siga entregando su valor. `PARALLEL_UPDATES = 0`, porque las entidades solo leen datos del coordinador.
- `translations/`, `strings.json`: textos de la interfaz en inglés, alemán, francés y español.

### Estado de evidencia

| Estado | Significado |
|---|---|
| `verified` | Comparado con el valor que muestra la aplicación Zendure. |
| `derived` | Se deduce de la estructura de la respuesta o de una medición coherente. No comparado con la aplicación. |
| `hypothesis` | Plausible según los nombres de campo o las etiquetas. No validado. |

Las hipótesis se crean, pero **desactivadas por defecto** (`entity_registry_enabled_default` en `sensor.py`). Motivos:

- Su significado (convención de signos, asignación de los canales PV2 y PV4, qué etiqueta indica qué flujo) no está validado.
- Varias de ellas eran cero durante las pruebas, por lo que las pruebas no muestran si funcionan.
- Las automatizaciones basadas en un valor erróneo actuarían sobre datos incorrectos sin ningún error visible.

## 2. Configuración de las pruebas

Dos conjuntos de pruebas, ambos configurados en `pytest.ini` (`testpaths = tests_ha tests`).

### Pruebas de la biblioteca (`tests/`)

```
pip install -r requirements-test.txt
python -m pytest tests
```

`tests/_client.py` carga el paquete cliente directamente desde su directorio con el nombre `zendure_client`. Para estas pruebas no es necesaria una instalación de Home Assistant.

### Pruebas de integración (`tests_ha/`)

Las pruebas de integración usan el arnés de pruebas de Home Assistant (`pytest-homeassistant-custom-component`). Este arnés requiere Linux, porque usa `fcntl`. En Windows, use WSL o una máquina Linux.

- La dependencia está fijada en `pytest-homeassistant-custom-component>=0.13.375,<0.14`.
- La versión 0.13.375 se usó para las pruebas. La afirmación de que es compatible con Home Assistant hasta 2026.10.4 no está verificada en este repositorio. Las versiones más nuevas de Home Assistant podrían no funcionar aún con ella. Si hay instalada una versión más nueva de Home Assistant, compruebe primero la versión del arnés.

### Integración continua

- `.github/workflows/tests.yml` ejecuta `python -m pytest` en `ubuntu-latest` solo con Python 3.14. Este comando ejecuta ambos conjuntos.
- `.github/workflows/hacs.yml` ejecuta la validación de HACS en cada push, en cada pull request y una vez por semana. Se omite en repositorios privados.

## 3. Límites conocidos

- **Contadores diarios:** el reinicio a medianoche UTC se verificó en directo los días 13 y 14 de diciembre de 2026 para consumo e exportación de red. Ambas entidades usan `TOTAL` con `last_reset` a `00:00:00 UTC`; las estadísticas negativas antiguas no se reescriben retroactivamente.
- **Límites de las pruebas:** PV1 y PV3 están `verified` mediante una lectura de la app para cada una; PV2 y PV4 están `derived` solo a 0 W, pendientes de comparación con valores distintos de cero. La potencia FV total (`solarInputPower`) y la salida a la casa (`outputHomePower`) están cada una `verified` mediante una comparación aproximadamente simultánea con la app; la salida a la casa no es el consumo total ni solo la potencia de la batería. Estas observaciones no demuestran la igualdad entre la potencia FV total y los canales ni el sentido de consumo o inyección de la red.
- **Otras mediciones:** la potencia de carga de la batería está `verified` frente a un valor de la app (11 W cargando); la potencia de descarga es `derived`, no verificada con la app. La entrada CA total de SolarFlow (`gridInputPower`) es `derived` de una fase de carga comparada con un enchufe medidor, sin comparación con la app; otros modos siguen pendientes. La suma de potencia de la batería y la energía del día siguen siendo `hypothesis`; otros campos no verificados y las comparaciones de energía diaria siguen pendientes. La energía FV calculada integra PV1–PV4 y no se ha comparado con el total solar diario de la app. Véase [FINDINGS.es.md](FINDINGS.es.md), secciones 7 y 17.
- **Límite de salida:** el valor del límite de salida cambió entre las pruebas. Se desconoce la causa.
- **Sesión única:** en nuestras pruebas, iniciar sesión con la integración cerró la sesión de la aplicación Zendure en el teléfono.
- **Endpoints no documentados:** Zendure no documenta los endpoints ni el esquema de firma. Un cambio en el servidor puede romper la integración sin aviso.

## 4. Lecciones aprendidas

- El dominio de una integración personalizada debe ser único entre todas las integraciones personalizadas instaladas. Un conflicto provoca problemas de configuración difíciles de rastrear.
- Los scripts auxiliares de despliegue deben comprobarse con el dominio correcto antes de usarlos.
- La validación de HACS solo se ejecuta en repositorios públicos. Un repositorio privado pasa el flujo de trabajo sin validarse.
- Mantener un solo flujo por prueba de config flow. Compruebe el estado de la instancia de prueba de Home Assistant antes de reintentar una prueba fallida, para que el reintento no se ejecute sobre restos de un estado anterior.

## 5. Nota metodológica

La firma de las solicitudes y el comportamiento de los endpoints se dedujeron de la app de Android de Zendure distribuida públicamente y se comprobaron frente a respuestas de la nube. La clave RSA pública del protocolo de la app versión 7.2.0 está incluida en este repositorio; es un dato público del protocolo, no una credencial de cuenta. El repositorio no contiene código de la app, claves privadas, credenciales de cuenta ni tráfico capturado. Una rotación de clave o cambio del protocolo del servidor requerirá actualizar la integración.

Licencia: Apache License 2.0 (véase [LICENSE](../LICENSE)).
