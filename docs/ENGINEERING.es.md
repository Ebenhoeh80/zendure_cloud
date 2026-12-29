# Notas de ingeniería: arquitectura, flujo de datos, modos de fallo, controles de calidad

> **Evidencia histórica:** Esta página documenta el estado en su fecha original. El feed MQTT en vivo, el sensor binario HEMS y las entidades solo en vivo `sf_output_power_w`/`sf_charge_power_w` se eliminaron el 2026-12-29; la integración usa ahora únicamente consultas HTTPS a la nube.

> English primary version: [ENGINEERING.md](ENGINEERING.md) · Deutsche Fassung: [ENGINEERING.de.md](ENGINEERING.de.md) · Version française: [ENGINEERING.fr.md](ENGINEERING.fr.md) · Versión en español: [ENGINEERING.es.md](ENGINEERING.es.md)

Interfaz en la nube: [API.es.md](API.es.md).

Esta página describe cómo funciona la integración: sus componentes y su flujo de datos, sus constantes de tiempo, sus hilos, qué puede fallar y cómo se recupera, cómo se clasifican los datos, qué comprobaciones se ejecutan y qué opciones se descartaron. El comportamiento procede del código fuente en el código fuente de la versión 0.5.1 (última actualización el 2026-12-10). Las mediciones llevan fecha. Todo lo que no tenga origen en el código ni en una medición fechada está marcado como *no verificado*.

## 1. Arquitectura y flujo de datos

### Componentes

| Componente | Archivo | Función |
|---|---|---|
| Cliente HTTP | `client/api.py` | Solicitudes firmadas, de solo lectura, a la nube (inicio de sesión, listas de dispositivos, detalles). Usa la sesión aiohttp que comparte Home Assistant. |
| Clave y firma | `client/crypto.py`, `const.py` | Procesa la clave RSA pública incluida del protocolo de la app de Android de Zendure y construye el encabezado de firma de cada solicitud. Es un dato público del protocolo, no una credencial. |
| Flujo en vivo | `client/mqtt_live.py`, `client/mqtt_feed.py` | Se suscribe al broker MQTT de la nube con paho-mqtt en su propio hilo. Analiza los mensajes. Nunca publica. |
| Asignación | `client/mapping.py` | Convierte los datos brutos en objetos `Measurement` con clave, unidad y estado de evidencia. |
| Coordinador | `coordinator.py` | Consulta con el intervalo configurado (60 s por defecto), gestiona la sesión, inicia y detiene el flujo en vivo, mantiene los valores y activa la reparación y el flujo de reautenticación. |
| Entidades | `sensor.py`, `entity.py` | Una entidad por dispositivo y clave de medición. Disponibilidad e identificadores únicos. |
| Flujo de configuración | `config_flow.py` | Configuración, reautenticación y reconfiguración. Comprueba la clave, el inicio de sesión y la lista de dispositivos antes de guardar. |
| Reparaciones | `repairs.py` | Problema reparable `reauth_required` tras rechazar la contraseña guardada. |
| Diagnóstico | `diagnostics.py` | Descarga con los valores de medición y su estado. Las credenciales e identificadores se ocultan. |
| Configuración de la entrada | `__init__.py` | Crea el coordinador, ejecuta la primera actualización y configura la plataforma de sensores. |

El paquete `client/` no importa Home Assistant, por lo que sus pruebas se ejecutan sin él (sección 6).

### Flujo de datos

```
 Home Assistant (event loop)                                  Zendure cloud (outside)
 ---------------------------                                  -----------------------
 config flow ---------> ZendureApi ---- HTTPS POST ---------> sign-in, device lists, details
                           ^
 coordinator (every 60 s)--+   one sign-in per session
     |  device list -> shared path (unless paused) -> detail per supported device
     |  mapping -> held values (max. 120 s) -> fresh live values overlay (max. 120 s)
     v
 coordinator.data --------> sensor entities (one per device and key)
     ^
     | call_soon_threadsafe
 paho network thread <----- ZendureMqttFeed <--- TCP port 1883 (subscribe only) ---> broker
 coordinator, sign-in rejected ----> repair issue + reauthentication flow
 diagnostics download <----- coordinator.data + entry data (redacted)
```

Una consulta, paso a paso:

1. Si no hay sesión, iniciar sesión. La respuesta de inicio de sesión también contiene los datos del broker.
2. Leer la lista de dispositivos del consumidor. Si falla, la consulta falla.
3. Salvo que la ruta compartida esté en pausa, leer los sistemas domésticos y sus listas de dispositivos. Fusionar por ID de dispositivo, primero los dispositivos propios.
4. Iniciar o reiniciar el flujo en vivo si ha cambiado su firma (sección 3).
5. Solicitar los detalles de cada dispositivo compatible (smart meter o SolarFlow), asignar la respuesta y, si hay un error, conservar brevemente los últimos valores (sección 4).
6. Superponer los valores MQTT en vivo de como máximo 120 s de antigüedad, guardar el resultado y actualizar las entidades.

Solicitudes por consulta (deducidas del código, no medidas): normalmente 2 + S + D, donde S es el número de sistemas domésticos de la primera página y D el número de dispositivos compatibles. Durante la pausa de 600 s tras un fallo de la ruta compartida: 1 + D.

## 2. Constantes de tiempo

Todos los valores se leen del código.

| Constante | Valor | Ubicación | Función |
|---|---|---|---|
| `DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S` | 60 s por defecto, de 10 s a 300 s | `const.py` | Valor por defecto y rango del intervalo de consulta a la nube, ajustable en Configurar. |
| `REQUEST_TIMEOUT_S` | 30 s | `client/api.py` | Tiempo de espera total de cada solicitud HTTP. |
| `VALIDATE_TIMEOUT_S` | 65 s | `const.py` | Tiempo total del inicio de sesión y de la lista de dispositivos en el flujo de configuración. |
| `SHARED_RETRY_S` | 600 s | `client/api.py` | Pausa antes de volver a solicitar la ruta compartida tras un fallo. |
| `SHARED_CACHE_MAX_S` | 3600 s | `client/api.py` | Antigüedad máxima de la última lista de dispositivos compartidos correcta que aún se usa durante los fallos. |
| `DETAIL_MAX_AGE_S` | 120 s | `coordinator.py` | Tiempo máximo que se conservan los últimos valores de un dispositivo tras una solicitud de detalle fallida. |
| `MQTT_MAX_AGE_S` | 120 s | `coordinator.py` | Antigüedad máxima de un valor MQTT en vivo que aún se muestra. |
| `KEEPALIVE_S` | 30 s | `client/mqtt_live.py` | Intervalo de keepalive de MQTT. |
| `RECONNECT_MIN_S` | 1 s | `client/mqtt_live.py` | Retraso mínimo antes de un intento de reconexión MQTT. |
| `RECONNECT_MAX_S` | 300 s | `client/mqtt_live.py` | Retraso máximo entre intentos de reconexión MQTT. |

Otros valores fijos: `MQTT_PORT` es 1883 (`client/mqtt_live.py`). `NO_ESTIMATE_MINUTES` es 59940 (999 h) en `client/mapping.py`; un valor de tiempo restante igual o superior se muestra como no disponible.

## 3. Concurrencia y ciclo de vida

- **Un solo bucle de eventos.** El flujo de configuración, el coordinador, las entidades y el diagnóstico se ejecutan en el bucle de eventos de Home Assistant. El cliente HTTP es asíncrono (aiohttp). El estado del coordinador (valores, marcas de tiempo de los detalles, handle del flujo) solo se escribe en el bucle de eventos. El único trabajo en el executor es `feed.stop`, porque desconectar el cliente paho bloquea.
- **Hilo MQTT.** `client.loop_start()` inicia el bucle de red de paho en su propio hilo. Los callbacks de conexión y de mensaje se ejecutan allí. Las suscripciones se crean en el callback de conexión y, por tanto, se renuevan tras cada reconexión.
- **Traspaso al bucle.** Un mensaje analizado se pasa con `hass.loop.call_soon_threadsafe` a `_async_apply_live`, un callback en el bucle. Guarda el valor con una marca de tiempo, reconstruye los datos del coordinador y notifica a las entidades. **No** llama a `async_set_updated_data`, porque eso reiniciaría el temporizador de consulta de 60 s en cada mensaje. El manejador de mensajes captura sus propias excepciones en el hilo MQTT, porque una excepción no capturada terminaría el hilo de red de paho y, con él, el flujo en vivo.
- **Firma del flujo.** El flujo solo se reinicia si cambia su firma: (generación de inicio de sesión, IDs ordenados de los dispositivos compatibles). La generación de inicio de sesión aumenta con cada inicio de sesión, así que un nuevo inicio de sesión obtiene un flujo con los nuevos datos de acceso al broker. Un flujo sin cambios se mantiene entre consultas.
- **Puntos de parada.** El flujo se detiene (a) al descargar la entrada de configuración (registrado con `async_on_unload`), (b) cuando cambia la firma y (c) cuando se rechaza un inicio de sesión. En el caso (c), `_auth_failed` programa la parada como tarea, porque el flujo todavía usa el token rechazado. La reautenticación recarga después la entrada.
- **Fallo al iniciar.** Si el flujo no puede iniciarse, se registra una advertencia y la consulta a la nube continúa. La firma no se guarda, así que la siguiente consulta lo vuelve a intentar.
- **Orden.** Al detener, primero se vacían los valores en vivo y luego se desconecta. Un mensaje que el hilo MQTT pasó antes de la parada aún puede aplicarse después (sección 8).

## 4. Modos de fallo y recuperación

| Fallo | Efecto | Recuperación |
|---|---|---|
| Error de red o tiempo de espera agotado en una solicitud de la consulta | La consulta falla (`UpdateFailed`). Todas las entidades de la entrada quedan no disponibles. | La siguiente consulta, tras el intervalo de consulta. No hay reintento dentro de la misma consulta. |
| Error HTTP o código de respuesta inesperado | Igual que arriba. El registro solo contiene el código. | La siguiente consulta. |
| Sesión rechazada durante una consulta (HTTP 401 o código 401) | Un nuevo inicio de sesión y un reintento de la consulta. | Automático. Si el reintento también se rechaza, se aplica la fila de reautenticación. |
| Contraseña guardada rechazada (al iniciar sesión o tras el reintento) | `ConfigEntryAuthFailed`. Problema de reparación `reauth_required`. Flujo en vivo detenido. La consulta termina. | La persona usuaria confirma la reparación e introduce la contraseña. La reautenticación recarga la entrada. |
| Respuesta de inicio de sesión sin token de acceso | Error con código 200. La consulta falla. | La siguiente consulta vuelve a iniciar sesión. |
| Falla la ruta compartida (sistemas domésticos o sus listas de dispositivos) | Solo se consultan los dispositivos propios. Una entrada de información en el registro. | La ruta compartida se pausa 600 s. Hasta que caduque la caché (3600 s) se usa la última lista de dispositivos compartidos. La recuperación se registra una vez. |
| Falla la solicitud de detalle de un dispositivo | Sus últimos valores se conservan como máximo 120 s. Los demás dispositivos se actualizan con normalidad. | La siguiente solicitud de detalle correcta. Tras 120 s, las entidades del dispositivo no están disponibles. |
| Estructura inesperada en la respuesta de un dispositivo | Igual que arriba. Una advertencia por dispositivo, que solo indica el tipo de excepción. | La siguiente respuesta correcta de ese dispositivo. |
| Elementos inesperados en la lista de dispositivos del consumidor | Los elementos sin las claves esperadas se omiten en silencio. | La siguiente consulta. |
| La consulta a la nube falla mientras siguen llegando valores MQTT en vivo | Los valores en vivo se guardan, pero las entidades siguen no disponibles porque la última consulta falló. | La siguiente consulta correcta. |
| El broker MQTT rechaza la conexión o no es accesible | La consulta continúa. Los rechazos solo se registran a nivel debug. | paho reintenta con un retraso entre 1 s y 300 s. |
| El flujo MQTT no puede iniciarse | Una advertencia por consulta. La consulta continúa. | La siguiente consulta lo vuelve a intentar. |
| El mensaje MQTT no es JSON ni un objeto JSON | Mensaje ignorado (registro debug). | No es necesaria. |
| Valor en vivo de más de 120 s | No se muestra. Se usa el valor de la nube si existe. Las entidades de SolarFlow que solo dependen de datos en vivo quedan no disponibles. | El siguiente mensaje en vivo. |
| Respuesta de inicio de sesión sin datos del broker utilizables, o contraseña del broker que no se puede descifrar | Sin flujo. Solo consulta a la nube. | Los datos del broker se leen de nuevo en el siguiente inicio de sesión. |
| La URL regional de la respuesta de inicio de sesión no es HTTPS | Se usa la URL base por defecto. | No es necesaria. |
| El flujo de configuración tarda más de 65 s | Error `cannot_connect`. | La persona usuaria envía de nuevo el formulario. |
| La clave de aplicación guardada no se puede leer | Error de configuración (`ConfigEntryError`). | Reconfigurar con una clave válida. |

Si no se puede leer la lista de dispositivos, los dispositivos quedan no disponibles de inmediato (comportamiento por defecto de Home Assistant). El plazo de retención de 120 s se aplica solo a una solicitud de detalle fallida de un único dispositivo.

## 5. Semántica de los datos y modelo de estado

Cada medición tiene uno de tres estados de evidencia. El estado se define campo por campo en `client/mapping.py`.

| Estado | Significado | Entidad creada habilitada |
|---|---|---|
| `verified` | Comparado con un valor que muestra la aplicación de Zendure. | sí |
| `derived` | Se deriva de la estructura de la carga útil o de una medición coherente. No comparado con la aplicación. | sí |
| `hypothesis` | Plausible según el nombre o la etiqueta de un campo. No validado. | no |

Reglas:

- El estado se expone como atributo de entidad `evidence_status`.
- Las entidades de hipótesis se crean deshabilitadas (`entity_registry_enabled_default`, `sensor.py`). Su nombre visible lleva la marca «(no verificado)» (inglés: «(unverified)»; alemán: «(unbestätigt)»; francés: «(non vérifié)»). La suma de potencia de la batería es la única excepción: su nombre indica la convención de signo («positive = charging») y no lleva marca.
- Las entidades conservan su clave e identificador único (`<deviceId>_<key>`) cuando cambia un nombre visible.
- Una medición con valor `None` deja la entidad disponible con el estado «desconocido». Una medición ausente la deja no disponible.
- Sentido de la batería: el flujo A (`outputPackPower`) es la potencia de carga, verificada con un valor de la aplicación. El flujo B (`packInputPower`) es la potencia de descarga, derivada. Su diferencia es una hipótesis. Detalles: [entity-catalog.md](entity-catalog.es.md).
- El estado de cada campo, con su motivo, figura en [entity-catalog.md](entity-catalog.es.md). Las pruebas que respaldan cada estado están en [FINDINGS.md](FINDINGS.es.md).

### Mediciones

| Fecha | Medición | Resultado |
|---|---|---|
| 2026-12-10 | SolarFlow: serie MQTT de 600 s (69 mensajes) y 11 muestras de Home Assistant a intervalos de 60 s | Un evento de salida de unos 25 s a unos 800 W. Todos los demás campos constantes o a cero. No se observó carga ni sol. |
| 2026-12-10 | Smart meter: potencia integrada durante 603 s frente al contador de energía | 2255 Wh integrados, aumento del contador de 2141 Wh: desviación de unos -5 %. |
| 2026-12-10 | Ejecución local de la suite de pruebas del repositorio | 131 pruebas superadas. Comprobación de Ruff y de formato sin errores. |
| no registrado | Carga, comparada con la aplicación | 11 W, estado verificado. Fuente: [entity-catalog.md](entity-catalog.es.md). |
| no registrado | Evento de descarga | Unos 799 W con caída de tensión. El flujo B coincidió; el estado de carga subió en el mismo minuto. |
| no registrado | Contador de energía diaria durante una descarga de 10 minutos | 0,57 Wh, no igual al balance diario de la aplicación. Estado hipótesis. |

## 6. Controles de calidad

### Integración continua

| Tarea | Workflow | Comprobaciones |
|---|---|---|
| lint | `tests.yml` | `ruff check` y `ruff format --check` sobre `custom_components`, `tests` y `tests_ha`. Python 3.14. |
| test | `tests.yml` | `pytest`, que ejecuta ambas suites. Python 3.14 en Ubuntu. |
| Validación de HACS | `hacs.yml` | Acción de HACS (categoría integration) en cada push, en cada pull request y semanalmente. Se omite en repositorios privados. |
| release | `release.yml` | Publicación ZIP para las etiquetas de versión `v*`. Las notas de versión en alemán se añaden desde `CHANGELOG.de.md`. |

Los workflows no contienen ningún paso de mypy ni umbral de cobertura.

### Tipos de pruebas

- **Pruebas de biblioteca (`tests/`)** cargan `client/` directamente, sin Home Assistant. Los sockets de red se desactivan con `pytest-socket`. El módulo de pruebas de la API solo vuelve a habilitar la dirección de bucle local para un servidor de pruebas local.
- **Pruebas de integración (`tests_ha/`)** usan el arnés de pruebas de Home Assistant `pytest-homeassistant-custom-component` (rango de versiones `>=0.13.375,<0.14`, archivo `requirements-test.txt`). Según [development-notes.md](development-notes.es.md), el arnés necesita Linux o WSL, porque usa `fcntl`.

### Requisitos mínimos para un cambio

- El lint y las pruebas pasan en la CI.
- La documentación y el CHANGELOG se actualizan en cada versión lingüística que tenga el repositorio.
- Ningún dato de cuenta, identificador de dispositivo, número de serie, token ni clave de aplicación en el código, la documentación, las pruebas o los registros (plantilla de pull request).

## 7. Opciones descartadas

- **Una segunda ruta de datos fuera de la nube de Zendure.** Descartada. La integración solo lee la nube de Zendure (HTTP y MQTT de la nube). Las demás rutas no están implementadas, y la hoja de ruta sitúa el control de dispositivos fuera de esta integración.
- **Consulta solo por MQTT.** Descartada. El flujo en vivo asigna tres valores del smart meter y dos campos de SolarFlow (`map_mqtt_report`, `map_mqtt_energy`). Todas las demás entidades necesitan el detalle por HTTP. Además, los mensajes en vivo tienen huecos, así que la consulta es la fuente completa.
- **`async_set_updated_data` en cada mensaje MQTT.** Descartada. Reinicia el temporizador de consulta de 60 s en cada mensaje, así que los mensajes frecuentes retrasarían la consulta a la nube.
- **Inicio de sesión en cada consulta.** Descartada. Se observa una sola sesión por cuenta (véase [API.es.md](API.es.md), sección 7). Cada inicio de sesión reemplazaría la sesión, y la aplicación cerraría sesión en cada consulta.
- **Conservar valores antiguos sin límite de antigüedad.** Descartada. Los valores obsoletos parecerían actuales, y las automatizaciones actuarían sobre ellos. Límites: 120 s para los valores de detalle, 120 s para los valores en vivo.
- **Mantener los valores de invitado como actuales mientras la ruta compartida está caída.** Descartada. Los dispositivos de invitado siguen en la lista de dispositivos, así que sus detalles se siguen solicitando. Sus valores se conservan como máximo 120 s tras una solicitud de detalle fallida; después quedan no disponibles.
- **Reintentar la ruta compartida en cada consulta tras un fallo.** Descartada. La parte compartida es opcional. El código la pausa 600 s, así que una ruta compartida con fallos no añade solicitudes cada minuto.
- **Intercambiar los campos de flujo de la batería sin medición.** Descartada. Un evento de descarga se contradice en los valores de flujo, y un intercambio cambiaría valores y automatizaciones sin una medición que lo respalde.
- **Renombrar las claves de entidad.** Descartada. Las claves forman los identificadores únicos (`<deviceId>_<key>`). Un cambio de nombre crea entidades nuevas y deja huérfanas a las existentes, con su historial. Los nombres visibles pueden cambiar; las claves no.

## 8. Límites conocidos y puntos abiertos

- **Sentido de la batería.** La carga desde el excedente FV o la red, y la descarga bajo una carga conocida, no se comparan con la aplicación. Véanse los puntos abiertos en [entity-catalog.md](entity-catalog.es.md).
- **Canales FV.** Hasta ahora, todos los valores FV eran cero en los datos (diciembre). La asignación de canales no está validada.
- **Energía diaria.** `todayEnergy` no coincide con el balance diario de la aplicación. Estado hipótesis.
- **Contadores diarios del smart meter.** El reinicio a medianoche UTC se verificó en vivo los días 13 y 14 de diciembre de 2026. Consumo e exportación usan `TOTAL` con `last_reset = 00:00 UTC`; las estadísticas negativas antiguas no se reescriben retroactivamente. Un valor acumulado como `19859 kWh` equivale a `19,859 MWh` y representa la base acumulada del contador, no el consumo de hoy ni del año.
- **Límite de salida.** El valor cambió entre pruebas; se desconoce la causa.
- **Valores en vivo.** El sentido de los valores en vivo de SolarFlow no está validado.
- **Acceso de invitado y compartido.** Verificado mediante una prueba del mantenedor en una instancia en producción, no reproducible desde el repositorio.
- **Sesiones.** En las pruebas se observa una sola sesión activa por cuenta. No verificado de forma independiente.
- **Transporte MQTT.** TCP sin cifrar en el puerto 1883 sigue siendo el modo de compatibilidad. El puerto 8883 es opcional y hace un preflight de los hosts Zendure autorizados, la RootCA privada fijada, leaf/emisor y firmas RSA. Paho exige además una cadena firmada por la RootCA fijada; la comprobación pública del nombre de host se desactiva porque el certificado live no tiene SAN DNS público. El token de sesión sigue siendo el ID de cliente MQTT.
- **Paginación de la ruta compartida.** Solo se lee la primera página de sistemas domésticos (50 entradas).
- **Token rechazado en la ruta compartida.** Se trata como un fallo de la ruta compartida (pausa), no como un desencadenante de inicio de sesión.
- **Respuesta no JSON a la lista de dispositivos del consumidor.** Se notifica como «no accesible».
- **Lista de dispositivos vacía.** Se acepta como resultado válido. Todas las entidades quedan no disponibles hasta que llega una lista con dispositivos.
- **Mensajes en vivo tardíos.** Un mensaje pasado antes de detener el flujo aún puede aplicarse después. Es visible como máximo 120 s. Detectado leyendo el código; no reproducido.
- **Advertencias repetidas al iniciar el flujo.** Un flujo que no puede iniciarse registra una advertencia por consulta.

## Documentos relacionados

- [API.es.md](API.es.md): endpoints de la nube, campos, broker MQTT, sesiones.
- [entity-catalog.md](entity-catalog.es.md): estado y motivo de cada campo del SolarFlow 800 Pro2, y puntos abiertos.
- [FINDINGS.md](FINDINGS.es.md): registro de pruebas y mediciones de los datos.
