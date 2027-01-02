# Registro de cambios

> English primary version: [CHANGELOG.md](CHANGELOG.md) · Deutsche Fassung: [CHANGELOG.de.md](CHANGELOG.de.md) · Version française: [CHANGELOG.fr.md](CHANGELOG.fr.md) · Versión en español: [CHANGELOG.es.md](CHANGELOG.es.md)

## [Unreleased]

- Endurecido el descubrimiento de dispositivos compartidos: un 401 sigue siendo un error de autenticación y activa reautenticación; los detalles HEMS/sistemas compartidos individuales fallidos o malformados ya no descartan sistemas correctos.
- Añadida la paginación HEMS/sistemas domésticos compartidos hasta los indicadores de página/siguiente o el final de una página de 50 elementos.
- Limitada la reconfiguración al password para que una cuenta existente no parezca editable cuando no se admite cambiar de cuenta.
- Añadido respaldo seguro a 60 segundos para valores heredados malformados de las opciones.
- Añadidas reglas de cobertura de campos contador/HEMS y corregida la documentación API/ingeniería, HEMS desactivado, HACS y temperatura.
- Archivados los hechos históricos del predecesor `Zendure-HAOS`: ruta de desarrollador/captura MQTT, reconocimiento ADB y migración a la integración HTTPS-only `zendure_cloud`, sin credenciales, números de serie ni capturas sin procesar.
- Corregida la reiniciación diaria de la energía de SolarFlow `sf_today_energy_kwh`: la entidad utiliza ahora `SensorStateClass.TOTAL` con `last_reset` a medianoche UTC, igual que los contadores diarios D0. La verificación live de HAOS del 28 de diciembre de 2026 confirmó el atributo de reinicio y evitó que las caídas se interpretaran como producción negativa de SolarFlow.

## [2.1.0] - 2026-12-31

- Restaurados `sf_output_power_w` y `sf_charge_power_w` desde campos de detalle HTTPS (`outputPower`/`chargePower`) como sensores de diagnóstico `hypothesis` desactivados por defecto, porque las lecturas en vivo mostraban 0 aunque la batería informaba potencia de carga.
- Añadidos sensores de solo lectura de límites del sistema HEMS (`hems_charge_limit_w`, `hems_discharge_limit_w`, `hems_current_limit_a`) desde `hems/system/detail` en un dispositivo HEMS separado; los valores en vivo coincidían con la app (límite de carga 1200 W, límite de descarga 800 W, 63 A). Un fallo de HEMS no bloquea la consulta del medidor o del SolarFlow. El antiguo sensor binario MQTT `sf_hems_active` sigue sin estar disponible sin un equivalente HTTPS confirmado.

## [2.0.0] - 2026-12-30

- Eliminados el feed MQTT en vivo, el sensor binario HEMS y las entidades solo en vivo `sf_output_power_w`/`sf_charge_power_w` tras la revisión del mantenedor, porque el certificado del broker no supera la verificación del nombre de host. La integración usa ahora únicamente consultas HTTPS a la nube (`iot_class: cloud_polling`) y no tiene dependencias de ejecución de terceros. Las entidades eliminadas pueden dejar entradas huérfanas en el registro de entidades; elimínelas manualmente.
- Añadidos wrappers WSL para validación Linux/`fcntl` repetible, con Python 3.14 y el pin compatible de dependencia de pruebas HAOS.
- Añadidos diagnostics de setup retry y regresiones de migración/dispositivos dinámicos/diagnostics.
- Añadidos gates de cobertura del 95 % para toda la integración y una preverificación de release para la coherencia manifest/tag y de registros de cambios localizados.
- Documentado el alcance solo de lectura del D0 y la revisión HEMS-aware del control SolarFlow. El D0 se trata explícitamente como dispositivo de medición sin peticiones de escritura; `socSet`, `minSoc` e `inverseMaxPower` solo se identifican como futuros candidatos de control separados. Sin cambios de ejecución.
- Seguimientos solo de documentación para la versión publicada `1.0.2`: estado actual de release y checklist previa al tag.

## [1.0.3] - 2026-12-22

- Endurecido el ciclo MQTT live con invalidación de generación de feed y expiración de valores live.
- Añadidos diagnostics de setup retry, reañadido dinámico de dispositivos y regresión TLS sin CERT_NONE.
- Añadida consistencia de release, entorno WSL/HAOS y cobertura completa de integración.
- Documentado el alcance D0 solo lectura y los límites de control HEMS/SolarFlow.
- No se añadió ninguna ruta de escritura o control de dispositivo.

## [1.0.2] - 2026-12-17

- Verificación Paho de la cadena TLS MQTT contra la RootCA privada EMQ de Zendure; eliminado el fallback de cifrado sin verificación.
- README, seguridad, notas API/engineering, estado de preparación y traducciones alineados con el comportamiento TLS verificado.
- Preparados el índice público de próximos pasos, el procedimiento Windows/WSL y la limpieza documental.

## [1.0.1] - 2026-12-16

- Corrección del manifiesto Hassfest: eliminado cryptography como requisito de integración, ya incluido por Home Assistant; conservados metadatos Gold y orden del manifiesto.

## [1.0.0] - 2026-12-16

- Primera versión estable de solo lectura: fijación TLS MQTT verificada en vivo para la RootCA privada EMQ de Zendure, soak HAOS de 12 ciclos y metadatos de calidad Gold.
- El estado HEMS se deriva solo de latidos MQTT `properties/energy` recientes y expira tras 60 segundos.
- El descubrimiento con HEMS desactivado sigue estable mediante endpoints de detalle de solo lectura.

## [0.13.1] - 2026-12-16

- Corregidas las pruebas de regresión del timeout HEMS y del registro del sensor binario. No cambia el comportamiento en ejecución respecto a 0.13.0.

## [0.13.0] - 2026-12-16

- Añadido un sensor binario `sf_hems_active` por cada SolarFlow. El estado se calcula únicamente a partir de los latidos MQTT `properties/energy` recientes y pasa a off después de 60 segundos sin mensaje.
- Corrección: los dispositivos conocidos siguen consultándose directamente en modo solo lectura cuando el descubrimiento de cuenta o HEMS omite SolarFlow tras desactivar «Añadir a HEMS».
- Mejora rápida de seguridad/calidad: eliminados los identificadores temporales de los diagnósticos, validación mypy estricta y umbral de cobertura cliente del 95 %.

## [0.12.0] - 2026-12-15

- Añadido modo MQTT TLS opcional en el puerto 8883. TCP sin cifrar en el puerto 1883 sigue siendo el modo predeterminado y compatible.
- La prueba live estableció transporte cifrado en 8883, pero no pudo probarse la verificación del certificado. 0.12.0 usa TLS sin verificación de certificado; se documenta como riesgo de seguridad.
- Las credenciales MQTT y la superposición live de 120 segundos permanecen iguales. No se añade login App-Token, escritura ni control.


## [0.11.0] - 2026-12-15

- Entidades de solo lectura por pack para SOC, potencia, corriente, estado y calefacción (packs 1–8). Se usa el campo directo `power`; si no existe, la potencia se deriva de `batcur` con signo × `totalVol / 100`. No se exponen números de serie de packs.
- Añadido mapping HTTP/MQTT para `packData`, conversión de corriente signed 16-bit a amperios y estado de evidencia.
- El inicio de sesión con contraseña sigue siendo la sesión HTTP completa; App-Token sigue limitado a descubrimiento/MQTT.

## [0.10.0] - 2026-12-15

- Añadidas superposiciones MQTT para SOC, límites SOC, PV, carga/descarga, entrada AC/red, salida a casa/off-grid, tensiones de packs/celdas y tiempos restantes cuando existen los campos. El detalle HTTP sigue siendo la fuente completa; los valores live se superponen durante 120 segundos como máximo.
- Añadidas entidades de solo lectura para el número de packs (`sf_pack_num`) y el tiempo de entrada restante (`sf_remaining_input_min`), sin escritura.
- Calidad: cobertura sintética de campos y pruebas HTTP/MQTT live con contraseña verdes; no se añadió login App-Token, comando de escritura ni función de control.

## [0.9.2] - 2026-12-15

- Corrección: los dos totales diarios del Smart Meter D0 usan ahora `SensorStateClass.TOTAL` con `last_reset` a medianoche UTC (01:00 CET / 02:00 CEST). Las caídas observadas alrededor de la 1 h se reconocen como reinicio diario y no como incremento negativo. El reinicio se verificó en vivo los días 13 y 14 de diciembre de 2026 para consumo y exportación; las estadísticas negativas antiguas no se reescriben retroactivamente. Los README y documentos Engineering distinguen ahora los valores diarios de los contadores acumulados, para que un valor como `19859 kWh` no se confunda con consumo diario o anual.
- Corrección: las mediciones de la nube aceptan ahora cadenas numéricas finitas y rechazan valores booleanos, vacíos, `NaN`, infinitos positivos o infinitos negativos. Las claves de entidad y los identificadores únicos existentes permanecen sin cambios.

## [0.9.1] - 2026-12-14

- Quick wins: estados de evidencia de FV2/FV4, toma fuera de red y temperatura del pack corregidos a `derived`, marcadores «no verificado» retirados de los nombres limpios de entidades y prueba de dispositivos dinámicos documentada en metadatos de calidad.

## [0.9.0] - 2026-12-12

- La clave RSA pública del protocolo de la app de Android de Zendure se integra en la integración; la configuración y la reconfiguración ya no la solicitan. En las entradas de versión 1 se elimina la copia de la clave si coincide con la integrada; las claves antiguas personalizadas y distintas se conservan por compatibilidad. La clave pública forma parte del código público de la integración; las credenciales de la cuenta siguen siendo locales. La clave procede del protocolo de la app versión 7.2.0; las variantes de otras plataformas o regiones no se han verificado por separado y una rotación del servidor puede requerir una actualización.
- La potencia de entrada CA de SolarFlow (`gridInputPower`, `sf_grid_input_w`) es `derived` (derivada), no verificada con la app: durante una fase natural de carga el 2026-12-11 hacia las 16:38:20 mostró 1000 W frente a unos 999,7 W del enchufe medidor. Activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. No es la inyección a la red ni el consumo total de la vivienda desde la red; el enchufe muestra valores positivos en ambos sentidos y otros modos siguen sin comprobarse.

- La salida a la casa (`outputHomePower`, `sf_home_power_w`) está verificada mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: app 202 W, entidad directa de Home Assistant 203 W. Es la salida a la casa, no el consumo total ni solo la potencia de la batería; esto no confirma el sentido de consumo o inyección de la red.

- La potencia FV total (`solarInputPower`, `sf_pv_power_w`) está verificada mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: app 266 W, entidad directa de Home Assistant 270 W (recorder a las 09:15:10). Activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. La energía FV sigue integrándose a partir de PV1–PV4 y aún no se ha comparado con los totales diarios de la app.

## [0.8.0] - 2026-12-11

- Nuevo: el total de energía FV se calcula a partir de las cuatro entradas FV y viene activado por defecto en las instalaciones nuevas. Puede usarse como fuente solar en el panel de energía. El valor es una estimación; todavía no se compara con los totales diarios de la app.
- Cambiado: el total de energía FV ya no usa `solarInputPower`, cuyo significado no está confirmado. Suma FV1 a FV4; un canal que falta cuenta como 0 W. Se quita la marca «(no verificado)» del nombre. Las claves de entidad y los IDs únicos no cambian.
- Corrección: los totales de energía se guardan al menos cada 60 segundos con cualquier intervalo de consulta; antes, los intervalos cortos podían aplazar el guardado hasta el apagado.

## [0.7.3] - 2026-12-11

- Corrección: un mensaje en vivo mal formado ya no detiene la escucha MQTT; los datos de clave mal formados generan un error claro.
- Pruebas: quedan cubiertas las rutas de error del flujo MQTT, el análisis de claves y las caídas de la nube.
- Calidad: un dispositivo que aparece después de la configuración se añade sin recargar (probado).

## [0.7.2] - 2026-12-11

- La potencia PV2 y PV4 está verificada frente a la app. La base es una lectura de la app el 2026-12-11 (hora no anotada), que mostró 0 W para ambos canales; la integración también mostró 0 W. Ambas entidades están activadas por defecto en las instalaciones nuevas; las entidades existentes mantienen su ajuste. Queda pendiente una comparación con un valor distinto de cero. La suma PV sigue siendo una hipótesis.
- Se quita la marca «(no verificado)» de los nombres «Potencia FV2» y «Potencia FV4». Las claves de entidad y los ID únicos no cambian.
- Documentación: el registro de verificación ([FINDINGS.es.md](docs/FINDINGS.es.md), sección 17) y el [catálogo de entidades](docs/entity-catalog.es.md) recogen PV2 y PV4 a 0 W. El README las lista como entradas PV verificadas, con la nota «0 W en el momento de la lectura».
- Corrección: un error de lectura temporal ya no pone a cero los totales de energía; los totales se guardan con un breve retraso y al apagar.

## [0.7.1] - 2026-12-11

- La potencia PV1 y PV3 está verificada frente a la app: la app muestra 110 W para PV1 y 125 W para PV3, la integración 111 W y 126 W (2026-12-11, 09:12). Ambas entidades están activadas por defecto. PV2 y PV4 siguen siendo hipótesis, al igual que la suma PV.
- Hallazgo: la comparación con la app está documentada: para cada campo, la hora de la lectura, el valor de la app, el valor de la integración y la desviación. Véase [FINDINGS.es.md](docs/FINDINGS.es.md), sección 17, y el [catálogo de entidades](docs/entity-catalog.es.md). Los totales diarios todavía no se han comparado.
- Corrección: la inyección a la red de la app (2,8 kWh) no coincide con el contador de inyección (0 kWh); sigue abierto. La suma de la energía tomada de la red coincide con la app (29,03 kWh).

## [0.7.0] - 2026-12-11

- El intervalo de consulta de la nube es ajustable: Ajustes > Dispositivos y servicios > Zendure Cloud (read-only) > Configurar, campo «Intervalo de consulta». Predeterminado: 60 segundos; rango: de 10 a 300 segundos. Los intervalos más cortos envían más solicitudes a la nube de Zendure.
- Totales de energía calculados de la batería para el panel de energía: «Batería cargada total (calculada)» y «Batería descargada total (calculada)». Se integran a partir de la potencia de la batería entre dos consultas (regla del trapecio). Un hueco de más de 180 segundos no se integra, porque la potencia en ese intervalo es desconocida. El total de energía FV (calculado, no verificado) es una hipótesis y está desactivado de forma predeterminada.
- Un dispositivo solo puede eliminarse si la nube ya no lo proporciona.
- Los mensajes de error usan claves de traducción en el bloque exceptions, por lo que se pueden traducir.
- Hallazgo: algunos ID de entidades existentes no coinciden con su nombre. La causa es una denominación temprana. La asignación de valores se hace por el ID único, no por el ID de entidad. Los ID se mantienen sin cambios para que las automatizaciones no se rompan: `akku_ladeleistung` es la potencia de descarga de la batería, `akku_entladeleistung` es la potencia de carga de la batería, `netzeinspeisung` es la potencia de entrada CA total.
- Hallazgo: el código de estado de la batería 2 coincide de forma fiable con la descarga; 1 aparece tanto durante la carga como en reposo; 0 no se ha observado. El valor se muestra sin cambios como número; no hay traducción a texto.
- Medición: los intervalos de consulta de 10, 30 y 60 segundos se probaron durante 5 minutos cada uno. Todas las respuestas fueron correctas. La frescura de los valores no queda demostrada con esta prueba.

## [0.6.0] - 2026-12-10

- Francés y español para la interfaz de la integración (configuración, entidades, reparaciones, mensajes de error) y para todos los documentos públicos. El inglés sigue siendo la versión principal; el alemán, el francés y el español tienen contenido equivalente. Las traducciones son automáticas y aún no han sido revisadas por hablantes nativos.
- Una prueba de traducciones comprueba que cada idioma tiene las mismas claves que el inglés.

## [0.5.1] - 2026-12-10

- Corrección: la entidad de una segunda toma fuera de red (`sf_off_grid_2_w`), añadida en 0.3.0b1, era incorrecta. El dispositivo tiene una sola toma fuera de red. La entidad se elimina; la prueba de configuración crea ahora 40 entidades en lugar de 41. Una entidad que ya se había creado permanece en el registro de entidades como no disponible y se puede eliminar allí.
- La toma fuera de red (`sf_off_grid_w`, «Off-grid outlet») está verificada: el mantenedor confirmó que el dispositivo tiene una sola toma fuera de red, y se registró el total diario de energía de 179,51 Wh de la aplicación del 2026-12-10. Un total diario de energía no es una comparación de valores de potencia; esa comparación sigue abierta. En instalaciones nuevas la entidad viene activada de forma predeterminada; las entradas existentes del registro conservan su configuración.

## [0.5.0] - 2026-12-10

- Valores en directo a través del bróker MQTT de la nube de Zendure para el Smart Meter y el SolarFlow, entre las consultas cada 60 segundos. Solo lectura: la integración solo se suscribe y nunca publica nada.
- Acceso compartido (invitado o familiar) a través del sistema doméstico: la parte compartida es opcional. Si falla, los dispositivos propios siguen funcionando y se registra un mensaje informativo sin valores ni identificadores. La configuración con una cuenta de invitado la verificó el mantenedor en una instancia de Home Assistant en funcionamiento; esto no se puede reproducir desde el repositorio.
- Corrección: el mensaje de configuración «no se han encontrado dispositivos» ya no indica que el acceso de invitado no esté admitido. Pide comprobar el acceso al sistema.
- Corrección: el aviso de reparación para un nuevo inicio de sesión se elimina cuando se elimina su entrada de configuración.
- Robustez: las respuestas inesperadas de la nube (por ejemplo, una lista o un número donde se espera un objeto) se registran como errores de API en lugar de detener la actualización.
- Acceso compartido: un fallo se registra una sola vez como información, no en cada consulta, y la parte compartida se vuelve a intentar después de 10 minutos. Los dispositivos propios siguen actualizándose cada 60 segundos.
- Un dispositivo cuya solicitud de detalle a la nube falla conserva sus últimos valores durante 120 segundos como máximo. Después, sus entidades muestran «no disponible» en lugar de valores antiguos.
- Los flujos de la batería se nombran según su dirección y están justificados. La potencia de carga (`outputPackPower`) está verificada frente a un valor de la aplicación (11 W al cargar) y coincide con proyectos externos. La potencia de descarga (`packInputPower`) se deriva de proyectos externos y de un evento de descarga medido, no se ha comparado con la aplicación. La suma de potencia de la batería (positiva = carga) sigue siendo una hipótesis. Esto corrige las afirmaciones anteriores sobre la dirección de la batería en 0.3.0b2 y 0.3.0b3. La carga desde el excedente fotovoltaico o desde la red aún no se ha comprobado.
- Los nombres de entidad «Battery charge power», «Battery discharge power» y «Output to home» no llevan la marca «(no verificado)», porque su estado es verificado o derivado.
- Estado alineado con las pruebas: los valores del contador y los valores de estado de carga son `derived`, porque no hay ninguna comparación documentada con la aplicación para ellos. La temperatura de la batería es `hypothesis` (unidad sin resolver) y está desactivada de forma predeterminada en instalaciones nuevas. La potencia de carga sigue siendo `verified` (una comparación con la aplicación).
- Corrección: la energía del día (`todayEnergy`, Wh) no está verificada (hipótesis) y está desactivada de forma predeterminada. El estado «verificado» de 0.3.0b3 era incorrecto: el balance diario de la aplicación no se reprodujo.
- Modelo: «SolarFlow 800 Pro2», igual que el nombre del dispositivo en Home Assistant (antes «SolarFlow 800 Pro»).
- Las entidades eliminadas del registro de entidades se vuelven a crear en la siguiente actualización, siempre que el dispositivo siga entregando su valor. Antes solo volvían tras un reinicio.
- La plataforma de sensores establece `PARALLEL_UPDATES = 0`.
- Acceso compartido: la última lista correcta de dispositivos compartidos se conserva durante 3600 segundos como máximo (`SHARED_CACHE_MAX_S`). Durante la espera de 10 minutos, la parte compartida no se solicita.
- Los errores se aíslan por dispositivo: un error de API o datos inesperados de un dispositivo no impide que los demás dispositivos se actualicen.
- Un inicio de sesión rechazado detiene el flujo MQTT en directo.
- Dependencia y conexión: nueva dependencia `paho-mqtt` 2.1.0. La integración abre una conexión TCP saliente al bróker MQTT de la nube en el puerto 1883, sin TLS. La clase IoT pasa a ser `cloud_push` (antes `cloud_polling`).
- Documentación: las afirmaciones sobre la sesión de la aplicación y las condiciones de uso se marcan como observaciones o como no comprobadas. `info.md` contiene notas de seguridad. La regla de contraseñas en `CONTRIBUTING.md` coincide con el código.

## [0.4.1] - 2026-12-10

Instalable mediante HACS sin activar las versiones beta. Mismas funciones que 0.4.0-beta.1.

- La versión se publica como versión normal, por lo que HACS la ofrece de forma predeterminada.
- Configuración con acceso compartido (invitado) verificada en directo con la cuenta de invitado; la entrada de la cuenta principal se sustituyó.

## [0.4.0-beta.1] - unreleased

Acceso de invitado y acceso familiar, protección contra dispositivos duplicados, un aviso de reparación para un nuevo inicio de sesión, el nombre completo de la cuenta en el título y herramientas de calidad del proyecto.

- Los dispositivos compartidos con una cuenta se encuentran a través del sistema doméstico (acceso de invitado y acceso familiar). Los dispositivos propios y compartidos se fusionan por ID de dispositivo.
- Aparece un aviso de reparación cuando se necesita un nuevo inicio de sesión. Al resolverlo se abre el inicio de sesión.
- Se rechaza con un mensaje claro añadir una cuenta cuyos dispositivos ya están configurados mediante otra entrada.
- El título de la entrada muestra el nombre completo de la cuenta. Las entradas existentes se actualizan en el próximo inicio.
- Calidad del proyecto: comprobaciones de lint y formato, flujo de trabajo de publicación de versiones, documentos de la comunidad, plantillas de incidencias.

## [0.3.0b3] - unreleased

- Corrección: el sentido de los flujos de la batería no está validado. Se revirtió el intercambio de la v0.3.0b2; ambos flujos de la batería tienen nombres neutros (flujo A, flujo B). Los ID de entidad no cambian.
- Corrección: la entidad de entrada de red se llama «AC total input power», como en la aplicación.
- Corrección: la energía del día está en Wh (verificada con la aplicación).
- El título de la entrada muestra el nombre completo de la cuenta.

## [0.3.0b2] - unreleased

- Corrección: la carga y la descarga de la batería estaban intercambiadas. `outputPackPower` es la carga, `packInputPower` la descarga. La potencia de la batería es positiva durante la carga. Los ID de entidad no cambian; los nombres se han actualizado.

## [0.3.0b1] - 2026-12-10

Uso completo de los datos de la nube del SolarFlow. Todas las entidades que existían antes conservan sus ID.

- Nuevas entidades: potencia PV3 y PV4 (la nube informa de cuatro entradas PV, `pvNum` = 4), número de entradas PV, potencia de carga y descarga de la batería, salida de CA, CC y del inversor, segunda toma fuera de red, potencia máxima de carga y descarga, energía del día, tiempo de salida restante, tensión de la batería, tensión de celda más alta y más baja, firmware de la batería, y códigos de estado y de error.
- Cada campo de la respuesta del SolarFlow está asignado o aparece listado con un motivo en `mapping.py`. Una prueba lo exige, así que los nuevos campos de la nube se detectan.
- Documentado en `docs/entity-catalog.md`.

## [0.2.0b1] - 2026-12-10

Reescritura según las prácticas actuales de Home Assistant.

- El cliente usa la sesión aiohttp compartida de Home Assistant con un tiempo de espera por solicitud. Esto corrige el bloqueo de la configuración cuando se atasca la resolución de nombres o la red.
- Configuración, nuevo inicio de sesión y reconfiguración (Settings, Devices and services, Zendure Cloud, Reconfigure) con mensajes de error claros.
- Los dispositivos aparecen en el registro de dispositivos con su modelo. Las entidades usan claves de traducción y categorías de entidad. Se añaden nuevos dispositivos mientras Home Assistant está en funcionamiento.
- Descarga de diagnósticos con las credenciales y los identificadores de dispositivo ocultos.
- Los ID únicos ahora se basan en el dispositivo. Las entidades de las versiones preliminares anteriores no se migran; vuelve a configurar la integración si probaste la 0.1.0b1.

- Licencia: Apache License 2.0 (`LICENSE`), con un aviso de exención de responsabilidad y una nota sobre marcas en el README.
- Icono de marca: símbolo de rayo neutro propio en `custom_components/zendure_cloud/brand/` (sin logotipo del fabricante).
- El inicio de sesión durante la configuración y las consultas se interrumpe ahora tras un límite de tiempo (65 s la configuración, 30 s por solicitud), en lugar de esperar indefinidamente. La configuración muestra «no se pudo acceder a la nube de Zendure» y el registro indica la fase que se bloqueó.

## [0.1.0b1] - 2026-12-10

Primera beta.

- Flujo de configuración: cuenta, contraseña y clave pública de la aplicación. Comprueba la clave, el inicio de sesión y la lista de dispositivos antes de guardar.
- Nuevo inicio de sesión cuando cambia la contraseña.
- Detección de dispositivos Smart Meter D0 y SolarFlow 800 Pro.
- 21 sensores con un atributo `evidence_status` (`verified`, `derived`, `hypothesis`). Los flujos de potencia no verificados están desactivados de forma predeterminada.
- Consulta cada 60 segundos con una sesión por cuenta.
- Solo lectura: ninguna solicitud de escritura o control.
- Pruebas: biblioteca cliente (criptografía, mapeo, rutas de error de la API, analizador MQTT) y pruebas de integración de Home Assistant (flujo de configuración, configuración, hipótesis desactivadas, nuevo inicio de sesión).
- Límites conocidos: el reinicio diario de los contadores diarios del medidor aún no se ha observado. Los valores de FV, batería, red y hogar no están validados.
</content>
