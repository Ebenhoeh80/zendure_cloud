# API en la nube de Zendure tal como la usa la integración

> **Evidencia histórica:** Esta página documenta el estado en su fecha original. El feed MQTT en vivo, el sensor binario HEMS y las entidades solo en vivo `sf_output_power_w`/`sf_charge_power_w` se eliminaron el 2026-12-29; la integración usa ahora únicamente consultas HTTPS a la nube.

> English primary version: [API.md](API.md) · Deutsche Fassung: [API.de.md](API.de.md) · Version française: [API.fr.md](API.fr.md) · Versión en español: [API.es.md](API.es.md)

Arquitectura y gestión de fallos: [ENGINEERING.es.md](ENGINEERING.es.md).

Esta página describe la parte de la interfaz de la nube de Zendure que usa la integración. Está escrita para personas que quieren saber qué sale de su instancia de Home Assistant y para colaboradores que trabajan en el cliente. No es una especificación del servicio de Zendure.

## 1. Alcance

- La integración solo se comunica con la nube de Zendure: HTTPS para los datos de cuenta y de dispositivos, y el broker MQTT de la nube para los valores en vivo.
- Zendure **no documenta oficialmente** la interfaz de la nube. Puede cambiar sin previo aviso, y un cambio puede romper la integración.
- El cliente sigue la estructura de las solicitudes de la aplicación Android de Zendure. La integración no usa la aplicación en sí.
- **La integración solo llama a endpoints de lectura.** Otros endpoints, incluidos los que cambian ajustes, no se documentan aquí.
- Este proyecto no comprueba si las condiciones de uso permiten el acceso automatizado.

## 2. Transporte y URL base

- Todas las solicitudes HTTP usan HTTPS y el método POST, con un cuerpo vacío o un cuerpo JSON.
- URL base por defecto: `https://app.zendure.tech/v2/`. A ella se añade la ruta de cada endpoint.
- La respuesta de inicio de sesión puede indicar un servidor regional (`serverNodeUrl`). La integración solo lo usa si empieza por `https://`. En caso contrario, se mantiene la URL base por defecto.
- Tiempo de espera: 30 s por solicitud (`REQUEST_TIMEOUT_S`).
- Las respuestas se leen como UTF-8 y deben ser un objeto JSON.

## 3. Convenciones de las solicitudes

### Encabezados

Aquí solo se indican los nombres de los encabezados. Los valores los define el cliente.

| Encabezado | Función |
|---|---|
| `Accept-Language` | Idioma de los mensajes del servidor. |
| `appVersion` | Versión de la aplicación que declara la solicitud. Forma parte de los datos firmados. |
| `timestamps` | Hora de la solicitud en tiempo Unix, en segundos. Forma parte de los datos firmados. |
| `sign` | Firma de la solicitud. Se deriva de la versión de la aplicación, la ruta y la marca de tiempo. El procedimiento no se documenta aquí. |
| `style` | Valor fijo que se envía con cada solicitud. Función no establecida. |
| `Blade-Auth` | Token de sesión como token bearer. Se envía con cada solicitud excepto el inicio de sesión. |
| `Content-Type` | JSON, solo cuando se envía un cuerpo. |

### Envoltorio de respuesta

Cada respuesta es un objeto JSON con los campos `code`, `msg` y `data`.

| Condición | Comportamiento del cliente |
|---|---|
| HTTP 401, o `code` 401 | Sesión no aceptada. El cliente genera un error de autenticación. |
| Otro estado HTTP 400 o superior | Error con el estado HTTP. |
| `code` 200 | Éxito. Se usa `data`. |
| Cualquier otro `code` | Error con el código. El mensaje del servidor no se registra. |
| No es JSON, o no es un objeto JSON | Error sin código. |
| Tiempo de espera agotado o error de red | Error sin código. |

## 4. Endpoints utilizados

Las rutas son relativas a la URL base. Los campos que se leen se indican en esta sección y en las secciones 5 y 6.

| Ruta | Función | Solicitud | Campos de respuesta usados | Cuentas de invitado y compartidas |
|---|---|---|---|---|
| `auth/app/token` | Inicio de sesión con cuenta y contraseña. | Cuenta, contraseña, tipo de aplicación `Android`, tipo de concesión `password`, tenant vacío. | `accessToken`, `serverNodeUrl`, `userId`, `iotUrl`, `iotUserName`, `iotPassword`. | Misma solicitud para cualquier tipo de cuenta. Sin ruta de código aparte. |
| `productModule/device/queryDeviceListByConsumerId` | Dispositivos de la cuenta. | Sin cuerpo. | Elementos de la lista: `id`, `productType`, `standard`, `productKey`, `deviceKey` y uno de `name`, `deviceName`, `productName`. | No observado por separado. Los resultados se fusionan con la ruta compartida por ID de dispositivo. |
| `hems/system/list` | Sistemas domésticos, primera página. | `pageNum` 1, `pageSize` 50. | `records` (o la propia lista): `id` de cada sistema. | Encuentra los sistemas compartidos con la cuenta. Prueba del mantenedor en una instancia en producción: la cuenta de invitado y la principal ven el mismo sistema. No reproducible desde el repositorio. |
| `hems/system/detail` | Dispositivos y ajustes de un sistema doméstico. | `id` (ID del sistema). | `id`, `chargeLimit`, `dischargeLimit`, `currentLimit` y `deviceList`: `deviceId`, `productType`, `standard`, `productKey`, `deviceKey` y campos de nombre. | Igual que arriba: mismos ID de dispositivo en la prueba del mantenedor. |
| `device/solarFlow/detail` | Valores de un dispositivo SolarFlow. | `deviceId`. | Campos de la sección 5. | Se solicita con el ID de dispositivo, tanto para dispositivos compartidos como propios. Notificado como funcional para dispositivos compartidos en una prueba del mantenedor. No hay respuesta registrada en el repositorio (no verificado). |
| `device/ct/circuit/detail` | Valores de un smart meter. | `deviceId`. | `totalPower`, `totalActiveEnergy`, `totalReverseEnergy`, `circuits` (sección 5). | Igual que arriba (no verificado). |

La respuesta de inicio de sesión también devuelve `userId`. La integración lo usa como ID único de la entrada de configuración.

La respuesta de inicio de sesión contiene `accessToken` (el token de sesión) e `iotPassword`. La contraseña del broker MQTT se devuelve cifrada. La integración la procesa con la clave RSA pública incluida del protocolo de la app de Android de Zendure. Esta clave es un dato público del protocolo, no una credencial de cuenta; el método no se documenta aquí.

## 5. Referencia de campos

Los valores de estado siguen [entity-catalog.md](entity-catalog.es.md) y `client/mapping.py`. «Bruto» significa el valor tal como lo envía la nube. Las unidades de los valores brutos se deducen del escalado del código, salvo que se indique lo contrario.

### Smart meter (`device/ct/circuit/detail`, y el informe MQTT)

| Campo | Unidad bruta y escalado | Clave de entidad | Estado |
|---|---|---|---|
| `totalPower` | W | `meter_power_w` | derivado |
| `totalActiveEnergy` | Dividido entre 1000, mostrado en kWh | `meter_energy_total_kwh` | derivado |
| `totalReverseEnergy` | Dividido entre 1000, mostrado en kWh | `meter_export_total_kwh` | derivado |
| `circuits[].circuitNo` con `circuits[].gridPower` | W, por circuito de 1 a 3 | `meter_phase1_w` a `meter_phase3_w` | derivado |
| `circuits[].gridEnergy` (suma de todos los circuitos) | Dividido entre 1000, mostrado en kWh | `meter_energy_today_kwh` | derivado. Reinicio observado a medianoche UTC (01:00 CET / 02:00 CEST). |
| `circuits[].reverseEnergy` (suma de todos los circuitos) | Dividido entre 1000, mostrado en kWh | `meter_export_today_kwh` | derivado. Reinicio observado a medianoche UTC (01:00 CET / 02:00 CEST). |

### SolarFlow (`device/solarFlow/detail`)

| Campo | Unidad bruta y escalado | Clave de entidad | Estado |
|---|---|---|---|
| `electricLevel` | % | `sf_soc_percent` | derivado |
| `minSoc` | Dividido entre 10, mostrado en % | `sf_soc_min_percent` | derivado |
| `socSet` | Dividido entre 10, mostrado en % | `sf_soc_set_percent` | derivado |
| `packDataList[].maxTemp` | Dividido entre 10, mostrado en °C. Valor más alto de todos los packs. | `sf_pack_temperature_c` | derivado (unidad plausible según la fórmula local con desfase, no confirmada por la app) |
| `outputLimit` | W | `sf_output_limit_w` | derivado |
| `inverseMaxPower` | W | `sf_inverse_max_power_w` | derivado |
| `outputPower` | W | `sf_output_power_w` | hypothesis (restaurado desde HTTPS el 2026-12-31; valor en vivo 0 mientras carga; diagnóstico y desactivado por defecto) |
| `chargePower` | W | `sf_charge_power_w` | hypothesis (restaurado desde HTTPS el 2026-12-31; valor en vivo 0 mientras carga; diagnóstico y desactivado por defecto) |
| `pvNum` | Número | `sf_pv_num` | derivado |
| `solarInputPower` | W | `sf_pv_power_w` | verificado (una comparación aproximadamente simultánea con la app el 2026-12-11 hacia las 09:15: 266 W frente a 270 W de la entidad directa; recorder a las 09:15:10) |
| `pvPower1`, `pvPower3` | W | `sf_pv1_power_w`, `sf_pv3_power_w` | verificado (una lectura de la app, 2026-12-11) |
| `pvPower2`, `pvPower4` | W | `sf_pv2_power_w`, `sf_pv4_power_w` | derivado (0 W coincidió, valores distintos de cero aún no comparados, 2026-12-11) |
| `outputPackPower` (flujo A) | W. Potencia de carga. | `sf_pack_output_power_w` | verificado (una comparación con la aplicación) |
| `packInputPower` (flujo B) | W. Potencia de descarga. | `sf_pack_input_power_w` | derivado |
| Flujo A menos flujo B | W. Positiva durante la carga. | `sf_battery_power_w` | hipótesis |
| `gridInputPower` | W. Entrada CA de SolarFlow, no inyección a la red ni consumo total de la vivienda desde la red. | `sf_grid_input_w` | derivado (una observación de carga el 2026-12-11 hacia las 16:38:20: 1000 W frente a unos 999,7 W del enchufe medidor; sin comparación con la app) |
| `outputHomePower` | W. Salida a la casa, no consumo total ni solo potencia de la batería. | `sf_home_power_w` | verificado (una comparación aproximadamente simultánea con la app el 2026-12-11 hacia las 09:15: 202 W frente a 203 W de la entidad directa de HA; no comprueba el sentido de red) |
| `gridOffPower` | W | `sf_off_grid_w` | derivado (prueba del dispositivo y energía diaria; sin comparación de potencia) |
| `gridOffPower2` | W | no asignado | ausente en este dispositivo |
| `acOutputPower` | W | `sf_ac_output_power_w` | hipótesis |
| `dcOutputPower` | W | `sf_dc_output_power_w` | hipótesis |
| `invOutputPower` | W | `sf_inverter_output_power_w` | hipótesis |
| `chargeAvailPower` | W | `sf_charge_available_w` | hipótesis |
| `dischargeAvailPower` | W | `sf_discharge_available_w` | hipótesis |
| `todayEnergy` | Wh | `sf_today_energy_kwh` | hipótesis |
| `remainOutTime` | Minutos supuestos. 59940 significa sin estimación. | `sf_remaining_output_min` | hipótesis |
| `remainInputTime` | Minutos supuestos. 59940 significa sin estimación. | `sf_remaining_input_min` | hipótesis |
| `packNum` | Número de packs de batería informado por la cloud. | `sf_pack_num` | derivado |
| `packState` | Código, significado no establecido | `sf_pack_state` | hipótesis |
| `gridState` | Código, significado no establecido | `sf_grid_state` | hipótesis |
| `faultLevel` | Código, significado no establecido | `sf_fault_level` | hipótesis |
| `packDataList[0].totalVol` | Dividido entre 100, mostrado en V | `sf_pack_voltage_v` | derivado |
| `packDataList[0].maxVol` | Dividido entre 100, mostrado en V por celda | `sf_cell_max_voltage_v` | derivado |
| `packDataList[0].minVol` | Dividido entre 100, mostrado en V por celda | `sf_cell_min_voltage_v` | derivado |
| `packDataList[n].socLevel` | Porcentaje | `sf_pack<n>_soc_percent` | derivado |
| `packDataList[n].power` o `batcur × totalVol / 100` | W | `sf_pack<n>_power_w` | derivado |
| `packDataList[n].batcur` | Valor bruto signed 16-bit dividido entre 10, en A | `sf_pack<n>_current_a` | derivado |
| `packDataList[n].state` | 0 reposo, 1 carga, 2 descarga | `sf_pack<n>_state` | derivado |
| `packDataList[n].heatState` | 0 apagado, 1 encendido | `sf_pack<n>_heat_state` | derivado |

### Sistema HEMS (`hems/system/detail`)

| Campo | Unidad bruta y escalado | Clave de entidad | Estado |
|---|---|---|---|
| `id` | ID del sistema para asociar el dispositivo HEMS | ninguna (solo identificador de dispositivo; no es una entidad) | verificado en la respuesta de detalle en vivo |
| `chargeLimit` | W | `hems_charge_limit_w` | verificado (1200 W en vivo; coincide con la lectura de la app del 2026-12-10) |
| `dischargeLimit` | W | `hems_discharge_limit_w` | verificado (800 W en vivo; coincide con la lectura de la app del 2026-12-10) |
| `currentLimit` | A | `hems_current_limit_a` | verificado (63 A en vivo; coincide con la lectura de la app del 2026-12-10) |

El resumen de la lista HEMS contiene valores cero; la integración lee estos campos de `hems/system/detail`. Solo estos tres ajustes se exponen como sensores de diagnóstico de solo lectura en un dispositivo HEMS separado; no se exponen identificadores, tarifas, ubicación ni rutas de escritura.

La entrada CA de SolarFlow está activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. El enchufe medidor muestra valores positivos en ambos sentidos; esta única observación de carga no valida otros modos.

La potencia FV total está activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. La energía FV calculada por separado integra PV1–PV4, no `solarInputPower`; siguen pendientes la comparación diaria y las comparaciones de PV2 y PV4 a valores distintos de cero. La instantánea anterior de 11 W con PV1–PV4 a 0 W sigue sin resolver.

Las tensiones se leen solo del primer pack. Cada otro campo numérico o booleano de la respuesta de SolarFlow figura en esta tabla o aparece con su motivo en [entity-catalog.md](entity-catalog.es.md). Una prueba lo exige para cada campo nuevo.

Los números de serie, las claves de dispositivo y las direcciones de red nunca se guardan como entidades.

## 6. Broker MQTT

- **Conexión.** Host de `iotUrl`, puerto 1883 por defecto para TCP sin cifrar. El puerto 8883 es opcional. Cuando se activa, el cliente ejecuta un preflight de la lista de hosts, la RootCA privada, leaf/emisor y firmas, y exige una cadena firmada por la RootCA Zendure fijada. Como el certificado live no tiene SAN DNS público, la comprobación pública del nombre de host se desactiva después del preflight separado.
- **Credenciales.** Nombre de usuario de `iotUserName`. Contraseña de `iotPassword`, descifrada como se describe en la sección 4. El ID de cliente es el token de sesión. Por tanto, el token se envía en texto plano con la conexión. Si el broker lo registra no está verificado.
- **Keepalive y reconexión.** Keepalive de 30 s. Tras una conexión perdida, paho espera entre 1 s y 300 s antes de volver a intentarlo.
- **Sentido.** La integración solo se suscribe. Nunca publica.
- **Temas.** Se construyen a partir de la clave de producto y la clave de dispositivo de cada dispositivo compatible de la lista de dispositivos:
  - Smart meter: `/<productKey>/<deviceKey>/properties/report`
  - SolarFlow: `/<productKey>/<deviceKey>/properties/energy`
- **Carga útil.** Un objeto JSON. La integración lee dos claves:
  - `properties`: un objeto con los valores. Smart meter: `totalPower`, `totalActiveEnergy`. Tema de energía de SolarFlow: `outputPower`, `chargePower`.
  - `circuits`: una lista de objetos con `phase` y `p` (solo informe del smart meter). Las demás entradas se ignoran.
  - Las demás claves de un mensaje se ignoran.
- **Fallo.** Se ignora un mensaje que no es JSON ni un objeto JSON.

## 7. Sesiones

- El cliente inicia sesión una vez por sesión y reutiliza el token de sesión para todas las solicitudes.
- Se vuelve a iniciar sesión solo cuando se rechaza la sesión (HTTP o código 401). El coordinador reintenta la consulta una vez tras un nuevo inicio de sesión. Si también se rechaza, la contraseña guardada se considera no válida y se inicia el flujo de reautenticación.
- **Observado:** en las pruebas, iniciar sesión con la integración cerró la sesión de la aplicación Zendure en el teléfono. Esto sugiere una sola sesión activa por cuenta. No verificado de forma independiente. La nube no lo documenta.
- El token de sesión se mantiene en memoria. La contraseña de la cuenta se guarda en la entrada de configuración; la clave pública de la app está incluida en el código. En las entradas de versión 1 se elimina la copia de la clave si coincide con la integrada; las claves antiguas personalizadas y distintas se conservan por compatibilidad. [SECURITY.es.md](../SECURITY.es.md) describe el modelo de seguridad.

## 8. Acceso compartido

- Los dispositivos propios proceden de la lista de dispositivos del consumidor.
- Los dispositivos compartidos proceden de los sistemas domésticos: la lista de sistemas (primera página) y, para cada sistema, la lista de dispositivos de su detalle. Los dispositivos compartidos se fusionan con los propios por ID de dispositivo. Gana la primera aparición, y los dispositivos propios van primero.
- **Prueba del mantenedor (no reproducible desde el repositorio):** la cuenta de invitado y la cuenta principal ven el mismo sistema doméstico y los mismos ID de dispositivo.
- **Fallo de la ruta compartida:** un error de autenticación en la ruta compartida se trata como un fallo de esa ruta. No activa un inicio de sesión. Detalles en [ENGINEERING.es.md](ENGINEERING.es.md), sección 4.
- **Protección contra duplicados:** el flujo de configuración rechaza una segunda entrada para dispositivos que ya usa otra entrada. La comprobación solo se ejecuta en el paso de usuario.
- **Respaldo de descubrimiento con HEMS desactivado (reverificado en vivo el 2027-01-01 en v2.1.0):** cuando **Añadir a HEMS** está desactivado en la aplicación Zendure, el descubrimiento de Zendure puede omitir un SolarFlow conocido previamente de las listas de cuenta o sistemas domésticos. El coordinador combina la lista en vivo con dispositivos compatibles recuperados del registro de dispositivos de Home Assistant y consulta `device/solarFlow/detail` directamente por ID de dispositivo. Es solo lectura, no usa protocolo local ni punto de conexión de escritura y conserva las entidades existentes solo mientras el acceso directo al detalle funciona (límite general de retención: 120 s). En la lectura del 2027-01-01, las 55 entidades siguieron disponibles durante más de 14 horas; los valores de SolarFlow y del medidor se actualizaron y `hems/system/detail` siguió suministrando los tres valores límite de HEMS. El estado del interruptor HEMS por dispositivo es un dato indicado por el usuario en la aplicación; la lectura observa el resultado en Home Assistant. Véase [HEMS_OFF_LIVE_VERIFICATION.md](HEMS_OFF_LIVE_VERIFICATION.md).

## 9. Límites y comportamiento

| Elemento | Valor |
|---|---|
| Intervalo de la consulta a la nube | 60 s por defecto, ajustable de 10 s a 300 s (`DEFAULT_POLL_INTERVAL_S`, `MIN_POLL_INTERVAL_S`, `MAX_POLL_INTERVAL_S`) |
| Solicitudes por consulta | Normalmente 2 + S + D. S es el número de sistemas domésticos de la primera página, D el número de dispositivos compatibles. Durante la pausa de la ruta compartida: 1 + D. |
| Tiempo de espera por solicitud | 30 s |
| Tiempo total de validación de la configuración | 65 s |
| Pausa de la ruta compartida tras un fallo | 600 s |
| Caché de dispositivos compartidos tras un fallo | Como máximo 3600 s |
| Conservación de los valores de un dispositivo fallido | Como máximo 120 s |
| Límite de antigüedad de los valores MQTT en vivo | 120 s |
| Retraso de reconexión MQTT | Entre 1 s y 300 s |

La consulta no tiene un backoff propio. Tras una consulta fallida, la siguiente sigue el intervalo habitual. Los números de solicitudes se deducen del código y no se han medido.

## 10. No documentado a propósito

- **Otros endpoints.** La integración solo llama a endpoints de lectura. Los endpoints para cambiar ajustes de dispositivos o para otras acciones no se documentan.
- **Firma y gestión de claves.** No se documentan el procedimiento de firma, el descifrado de la contraseña del broker ni la gestión de la clave de la aplicación.
- **Control de dispositivos.** El control de dispositivos no forma parte de esta integración y no se describe.
- **Comprobación de rutas de escritura (estática, 2027-01-01, v2.1.0).** `client/api.py` define seis constantes de punto de conexión: el inicio de sesión y cinco puntos de conexión de lectura. El método HTTP `POST` es el transporte de las solicitudes firmadas, no una operación de escritura. La integración no registra servicios, solo expone entidades de sensor y no tiene comando de dispositivo, publicación MQTT ni método de escritura. Los posibles candidatos futuros de escritura se revisan en [CONTROL_SCOPE.md](CONTROL_SCOPE.md).

## Documentos relacionados

- [ENGINEERING.es.md](ENGINEERING.es.md): arquitectura, tiempos, modos de fallo, controles de calidad.
- [entity-catalog.md](entity-catalog.es.md): estado y motivo de cada campo, y puntos abiertos.
- [FINDINGS.md](FINDINGS.es.md): registro de pruebas y mediciones de los datos.
