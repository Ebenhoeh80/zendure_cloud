# Hallazgos: lo que muestran los datos de la cloud de Zendure

> **Evidencia histórica:** Esta página documenta el estado en su fecha original. El feed MQTT en vivo, el sensor binario HEMS y las entidades solo en vivo `sf_output_power_w`/`sf_charge_power_w` se eliminaron el 2026-12-29; la integración usa ahora únicamente consultas HTTPS a la nube. Actualización del 2026-12-31: `sf_output_power_w` y `sf_charge_power_w` se restauran desde los campos de detalle HTTPS (`outputPower`/`chargePower`) como sensores de diagnóstico `hypothesis` desactivados por defecto; los límites HEMS de solo lectura (`chargeLimit`, `dischargeLimit`, `currentLimit`) se exponen en un dispositivo HEMS separado.

> English primary version: [FINDINGS.md](FINDINGS.md) · Deutsche Fassung: [FINDINGS.de.md](FINDINGS.de.md) · Version française: [FINDINGS.fr.md](FINDINGS.fr.md) · Versión en español: this page

Estado: 2026-12-11. Las mediciones son del 2026-12-10, salvo que se indique otra fecha. Proceden de una sola instalación: un SolarFlow 800 Pro2 y un Smart Meter D0. Relacionados: [ENGINEERING.md](ENGINEERING.es.md), [API.md](API.es.md), [entity-catalog.es.md](entity-catalog.es.md), [CHANGELOG.md](../CHANGELOG.es.md).

Esta página recoge lo que muestran los datos de la cloud de Zendure en la integración, cómo lo sabemos y qué sigue abierto. Cada campo lleva el mismo estado que en la integración (`evidence_status`). La sección 3 define los estados.

> **Advertencia.** Nada de esta página está calibrado. No utilice valores `hypothesis` (hipótesis) en automatizaciones.

## 1. Resumen

| Área | Nivel | Base en breve |
|---|---|---|
| Carga de la batería (`outputPackPower`) | Seguro: `verified` (verificado) | Una lectura de la app de 11 W durante la carga. Otros nueve proyectos coinciden en el sentido. |
| Descarga de la batería (`packInputPower`) | Probable: `derived` (derivado) | Otros siete proyectos coinciden en el sentido. Un evento medido de 799 W. Sin comparación con la app. |
| Potencia neta de la batería (suma) | Abierto: `hypothesis` (hipótesis) | Convención de signo no confirmada. |
| Estado de carga, mínimo y objetivo | Probable: `derived` (derivado) | Escala de 0,1 % coherente con los datos. No hay comparación documentada con la app. |
| Tensión de la batería (`totalVol`) | Probable: `derived` (derivado) | Escala de 0,01 V. Coherente con los valores de celda y con la caída de tensión durante el evento de descarga. |
| Salida a la casa (`outputHomePower`) | Seguro: `verified` (verificado) | Una comparación aproximada el 2026-12-11 hacia las 09:15: app 202 W, entidad directa de HA 203 W. No es el consumo total ni solo la potencia de la batería. |
| Integral del contador (smart meter) | Probable: `derived` (derivado) | La integral durante unos 10 minutos está dentro de -5 % del contador de energía. |
| Número de entradas PV (`pvNum`) | Probable: `derived` (derivado) | Constante en 4 en todas las lecturas. Ninguna otra fuente nombra la clave. |
| Potencia PV1 y PV3 | Seguro: `verified` (verificado) | Una comparación con la app el 2026-12-11 a las 09:12 (110 frente a 111 W; 125 frente a 126 W). Sección 17. |
| Potencia PV2 y PV4 | Probable: `derived` (derivado), solo a 0 W | Una lectura de la app el 2026-12-11 (hora no anotada) mostró 0 W, la integración 0 W. Aún no comparado con un valor distinto de cero. Sección 17. |
| Potencia FV total (`solarInputPower`) | Seguro: `verified` (verificado) | Una comparación aproximadamente simultánea: app 266 W, entidad directa de HA 270 W el 2026-12-11 hacia las 09:15; recorder a las 09:15:10. Sección 17. |
| Temperatura del pack (`pack.maxTemp`) | Probable: `derived` (derivado) | Unidad plausible según la fórmula local con desfase. No confirmada por la app. |
| Energía del día (`todayEnergy`) | Abierto: `hypothesis` (hipótesis) | Coincide con un valor de la app. Constante durante una descarga. El balance diario de la app no se reproduce. |
| Tiempo de salida restante (`remainOutTime`) | Abierto: `hypothesis` (hipótesis) | Unidad (minutos) indicada solo por otros proyectos. |
| Entrada CA de SolarFlow (`gridInputPower`) | Probable: `derived` (derivado) | Una fase de carga el 2026-12-11 hacia las 16:38:20: 1000 W frente a unos 999,7 W del enchufe medidor. Sin comparación con la app; otros modos pendientes. |
| Salidas CA/CC | Abierto: `hypothesis` (hipótesis) | Cero en las lecturas anteriores. |
| Toma fuera de red (`gridOffPower`) | Probable: `derived` (derivado) | El equipo tiene una toma fuera de red y un total diario de la app de 179,51 Wh el 2026-12-10. No se ha realizado una comparación de potencia. Véase la sección 7. |
| Límites y tarifa (4 ajustes) | Seguro: `verified` (verificado) | Mismos valores en la app y en la cloud el 2026-12-10. |
| Interruptor de exportación «off» | Probable: `derived` (derivado) | Los valores de la cloud encajan con «off». El interruptor no se probó. |
| Nombre del modelo | Probable: `derived` (derivado) | Tomado del nombre del equipo. La respuesta no tiene campo de modelo. |
| Códigos de estado (`packState`) | Abierto: `hypothesis` (hipótesis) | El código 2 coincide con la descarga en las observaciones. El código 1 aparece también en reposo. El código 0 no se ha observado. Véase la sección 13. |
| Intervalos de consulta 10, 30 y 60 s | Medido | Todas las respuestas HTTP 200. Sin limitación observada. Frescura de los valores no demostrada. Véase la sección 14. |
| Totales de energía de la batería (calculados) | Probable: `derived` (derivado) | Integrados a partir de la potencia de la batería entre consultas. Estimación con error de muestreo. Véase la sección 15. |

## 2. Método

### Fuentes

| Fuente | Utilizada para |
|---|---|
| Cloud HTTP, solo lectura | Detalles del equipo, una petición por minuto (el mismo intervalo que la integración) |
| Cloud MQTT, solo lectura | Mensajes de energía en vivo del SolarFlow e informes en vivo del contador. La integración solo se suscribe. |
| Proyectos y documentos públicos | Nombres de campos, unidades, escalado y convenciones de signo (lista abajo) |
| Lecturas de la app por el titular de la cuenta | Balance diario y ajustes, anotados a mano con fecha y hora aproximada |
| Análisis estático de la app de Zendure | No utilizado como prueba en este documento |

Proyectos y documentos públicos:

| Proyecto | Utilizado para |
|---|---|
| [Zendure/developer-device-data-report](https://github.com/Zendure/developer-device-data-report) | Documentación oficial del MQTT de la cloud: nombres de campos y unidades |
| [Zendure/Zendure-HA](https://github.com/Zendure/Zendure-HA) | Integración oficial de Home Assistant: asignación de campos y signo del valor neto |
| [PHPGangsta/zendure-exporter](https://github.com/PHPGangsta/zendure-exporter) | Lista de propiedades (copia de un documento del fabricante de fecha 2026-01-04) y especificación de métricas |
| [epicRE/zendure_ble](https://github.com/epicRE/zendure_ble) | Documentación del protocolo: significado y escalado de los campos |
| [Gielz1986/Zendure-HA-zenSDK](https://github.com/Gielz1986/Zendure-HA-zenSDK) | Paquete de Home Assistant: escalado de campos |
| [nograx/ioBroker.zendure-solarflow](https://github.com/nograx/ioBroker.zendure-solarflow) | Adaptador de ioBroker: nombres de campos, escalado y valores de control |
| [arselzer/solarflow-homeassistant](https://github.com/arselzer/solarflow-homeassistant) | Configuración de Home Assistant para el 800 Pro: significado de los campos. Una afirmación se trata en la sección 11. |
| [JVmaisGpeur/ha-zendure-solarflow-local](https://github.com/JVmaisGpeur/ha-zendure-solarflow-local) | Sensores de Home Assistant: significado y escalado de los campos |
| [Schwippser/Solarflow-mqtt-HA](https://github.com/Schwippser/Solarflow-mqtt-HA) | Configuración MQTT: nombres de campos y escalado |
| [windsurf/hassio-zendure-restapi](https://github.com/windsurf/hassio-zendure-restapi) | Integración REST: nombres de campos |
| [Utini2000/Zendure-Solarflow-Local-HomeAssistant](https://github.com/Utini2000/Zendure-Solarflow-Local-HomeAssistant) | Changelog y configuración para el 800 Pro |
| [reinhard-brandstaedter/solarflow](https://github.com/reinhard-brandstaedter/solarflow) | Script de control: significado de los campos de la batería |
| [frankherchet/zendure-mqtt-hacs-integration](https://github.com/frankherchet/zendure-mqtt-hacs-integration) | Integración MQTT: nombres de campos |
| [jknofe/zendure-mqtt-viewer](https://github.com/jknofe/zendure-mqtt-viewer) | Visor MQTT: significado de los campos |

Varias de estas fuentes describen los mismos nombres de campos para otros productos o versiones de firmware. Su significado se traslada al nombre de campo de la cloud. Este traslado es un riesgo. La sección 11 indica dónde entra en conflicto.

### Límites

- Las mediciones proceden de una sola instalación y sobre todo de un día de diciembre.
- Todas las mediciones son de solo lectura. No se escribió ni se controló nada.
- En las ventanas de medición anteriores no se observó carga, ni con excedente FV ni desde la red. Una fase natural de carga posterior respalda la interpretación de la entrada CA (sección 7); el sentido de carga también se basa en un valor de la app.
- No hubo sol en las ventanas, por lo que todos los valores PV fueron cero.
- Hubo un evento de descarga: unos 27 segundos de salida a 800 W.
- Las lecturas de la app se tomaron a mano. Sus horas son aproximadas.

## 3. Leyenda de estados

| Estado | Significado | Activada por defecto |
|---|---|---|
| `verified` (verificado) | Comparado con el valor que muestra la app, o varias mediciones independientes coinciden. | sí |
| `derived` (derivado) | Se deduce de la estructura de los datos o de un cálculo coherente. Sin comparación directa con la app. | sí |
| `hypothesis` (hipótesis) | No comprobada, o la evidencia la contradice. | no |

Una afirmación sin fuente en este documento se marca como **unverified** (no verificado).

## 4. Flujos de la batería

Dos campos de la cloud describen el flujo de potencia entre el equipo y la batería. Aquí los llamamos flujo A (`outputPackPower`) y flujo B (`packInputPower`). La documentación oficial de la cloud los denomina «output to pack power» y «pack input power». Leído literalmente, el flujo A es la potencia que entra en el pack (carga) y el flujo B la que sale del pack (descarga). La documentación no indica explícitamente el sentido.

| Magnitud | Campo | Estado | Base |
|---|---|---|---|
| Potencia de carga | `outputPackPower` (flujo A) | `verified` (verificado) | Una lectura de la app de 11 W durante la carga (hora no registrada). Una instantánea del 2026-12-10 hacia las 12:07 también marcó 11 W en este campo. Otros nueve proyectos coinciden en el sentido. |
| Potencia de descarga | `packInputPower` (flujo B) | `derived` (derivado) | Otros siete proyectos coinciden en el sentido. El 2026-12-10 hacia las 15:23 una muestra marcó 799 W en este campo. A la vez, la tensión de la batería bajó de 47,7 V a 46,0 V y la potencia tomada de la red por el contador bajó unos 1,4 kW. Sin comparación con la app. |
| Potencia neta de la batería | `outputPackPower` menos `packInputPower` | `hypothesis` (hipótesis) | Positiva durante la carga. El signo no está confirmado. Otra integración usa el signo opuesto (sección 11). |

> **Advertencia.** El sentido de descarga no está confirmado con la app. En el mismo minuto, el estado de carga subió del 10 % al 11 %. La descarga movió solo unos 5,7 Wh, muy poco para verse en pasos de 1 %. Los datos no confirman ni refutan el sentido en este punto. El flujo A marcó 0 W durante la descarga, que es lo que predice la lectura de carga.

### Afirmaciones anteriores

Versiones anteriores de la integración indicaron el sentido de la batería más de una vez. Los cambios figuran en [CHANGELOG.md](../CHANGELOG.es.md).

| Versión | Afirmación | Resultado |
|---|---|---|
| 0.3.0b2 | Flujos intercambiados: `outputPackPower` carga, `packInputPower` descarga | Afirmado sin comparación con la app. |
| 0.3.0b3 | Intercambio retirado. Sentido «no validado». Ambos flujos nombrados de forma neutral (flujo A, flujo B). | La afirmación anterior fue retirada. |
| 0.5.0 | `outputPackPower` carga: `verified` (verificado); `packInputPower` descarga: `derived` (derivado) | Estado actual, como en la tabla anterior. |

El changelog de 0.3.0b2 indicaba «flujo A = carga» sin comparación con la app. La versión 0.3.0b3 retiró esa afirmación. La versión 0.5.0 restableció el sentido de carga sobre la base de un valor de la app y de fuentes externas. El sentido de descarga sigue con menos respaldo. Las entradas antiguas del changelog no se reescriben.

## 5. Totales diarios y comparación con la app

La app muestra totales diarios de entrada y salida de la batería, de entrada y salida de la casa y otros valores. La cloud tiene `todayEnergy` (en Wh) y un conjunto de campos `...Cycle`.

**Lecturas de la app (anotadas a mano, no exportadas):**

| Lectura | Fecha y hora | Entrada batería (Wh) | Salida batería (Wh) | Input PC, etiqueta de la app (Wh) | Salida a la casa (Wh) | Toma fuera de red (Wh) | Entrada de red y PV de tejado (Wh) |
|---|---|---|---|---|---|---|---|
| A | antes, preliminar; hora no registrada | 239 | 77 | - | - | - | - |
| B | 2026-12-10, hacia las 16:30 | 249,09 | 144,35 | 0,57 | 140,35 | 179,51 | 413,96 |

**Valores de la cloud en el momento de la lectura B** (una instantánea a las 16:29:42): `todayEnergy` 0,57 Wh, todos los campos `...Cycle` a 0, flujos de batería a 0 W.

- `todayEnergy` coincide con el valor «Input PC» de la app en la lectura B (0,57 Wh). Es un único valor coincidente. Durante la ventana de medición de 10 minutos, que incluía la descarga de unos 5,7 Wh, `todayEnergy` se mantuvo en 0,57 Wh. Por tanto, no sigue el flujo de la batería. Quizá siga solo una entrada. Estado: `hypothesis` (hipótesis).
- Los campos `...Cycle` estaban a 0 mientras la app mostraba totales diarios positivos. Eso va en contra de que sean los totales diarios. Es una sola instantánea, así que no es concluyente. Estado: `hypothesis` (hipótesis).
- Hasta ahora ningún campo de la cloud reproduce los totales diarios de la app. Por eso la integración no usa los campos de ciclo como totales.

**Grabación continua:** el 2026-12-10 a las 16:30 se inició una grabación de los campos de la cloud a intervalos de un minuto. Cuando se escribió esta página, no llevaba 60 minutos en marcha, así que todavía no se ha evaluado.

## 6. Entradas PV

Según el usuario, un enchufe inteligente con medición está conectado al conector Schuko del SolarFlow. No están establecidos el sentido de la conexión física ni un posible funcionamiento fuera de red.

| Campo | Nombrado en la documentación de la cloud | Integración | Estado | Base |
|---|---|---|---|---|
| `pvNum` | no | número de entradas PV | `derived` (derivado) | 4 en cada lectura. Ninguna otra fuente nombra la clave. |
| `solarInputPower` | sí, «solar input power» (total) | potencia FV total | `verified` (verificado) | Una comparación aproximada: app 266 W, entidad directa de HA 270 W el 2026-12-11 hacia las 09:15; recorder a las 09:15:10. Sección 17. |
| `solarPower1`, `solarPower2` | sí, «Solar1 / Solar2 input power» | no asignados, listados como inciertos | `hypothesis` (hipótesis) | Nombrados en la documentación de la cloud. Cero en todas las lecturas. |
| `pvPower1`, `pvPower3` | no | una entidad por entrada | `verified` (verificado) | Una comparación con la app el 2026-12-11 a las 09:12 (sección 17). |
| `pvPower2`, `pvPower4` | no | una entidad por entrada | `verified` (verificado) a 0 W | Nombrados solo por otro proyecto. Ninguna fuente los vincula con `solarPower1` a `solarPower4`. Comparados con la app solo a 0 W, una lectura el 2026-12-11 (sección 17). Aún no comparados con un valor distinto de cero. |
| `solarPower3`, `solarPower4` | no | no asignados | `hypothesis` (hipótesis) | Nombrados en listas de propiedades de otros proyectos. |

> **Advertencia.** La integración asigna `pvPower1` a `pvPower4`, cuyos nombres proceden de un único otro proyecto. La documentación de la nube nombra en cambio `solarPower1` y `solarPower2`, que no se asignan. La comparación con la app confirmó `pvPower1` y `pvPower3` en una lectura, y `pvPower2` y `pvPower4` solo a 0 W. Se necesitan más comparaciones con valores distintos de cero, en especial para PV2 y PV4. La comparación de la potencia total no demuestra igualdad con los canales.

En una instantánea anterior, `solarInputPower` marcó 11 W mientras los cuatro campos `pvPower` marcaron 0; sigue sin resolverse (sección 11). El 2026-12-11 se comparó la potencia total por separado y directamente con la app, y PV1 y PV3 con luz de día. PV2 y PV4 solo coincidieron a 0 W (sección 17).

## 7. Red, fuera de red y salida a la casa

| Campo | Significado | Estado | Base |
|---|---|---|---|
| `outputHomePower` | salida a la casa, no consumo total ni solo potencia de la batería | `verified` (verificado) | Una comparación aproximada el 2026-12-11 hacia las 09:15: app 202 W y entidad directa de HA 203 W. Esto no confirma el sentido de consumo o inyección de la red. Una muestra anterior de 799 W a las 15:23:39 siguió por 25 s a una salida en vivo de 800 W. |
| `outputLimit`, `inverseMaxPower` | límite de salida y potencia máxima del inversor | `derived` (derivado) | Mismo significado en la documentación de la cloud y en otros proyectos. Ambos a 800 W, coincidiendo con el límite de descarga (sección 9). |
| `gridInputPower` (`sf_grid_input_w`) | entrada CA de SolarFlow, no inyección a la red ni consumo total de la vivienda desde la red | `derived` (derivado) | Una fase natural de carga el 2026-12-11 hacia las 16:38:20: 1000 W; enchufe medidor unos 999,7 W, carga de batería 1000 W, salida a la casa y fuera de red 0 W cada una, potencia D0 de unos 158 a 1179 W. El usuario confirmó que el enchufe mide la conexión Schuko de SolarFlow. Muestra potencia positiva en ambos sentidos. Sin comparación con la app ni validación de otros modos. Activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. |
| `gridOffPower` | salida en la toma fuera de red | `derived` (derivado) | Confirmación del usuario: el equipo tiene una toma fuera de red. Total diario de la app: 179,51 Wh el 2026-12-10. La entidad muestra potencia; el valor de la app es un total de energía diaria, así que una comparación de potencia sigue abierta. |
| `gridOffPower2` | segunda salida fuera de red | no presente en este equipo | El equipo solo tiene una toma fuera de red (confirmación del usuario). El campo siempre es 0. No asignado. |
| `acOutputPower`, `dcOutputPower` | salida AC y DC | `hypothesis` (hipótesis) | La documentación de la cloud los lista para otros modelos. Cero en todas las lecturas. |
| `invOutputPower` | salida del inversor | `hypothesis` (hipótesis) | Solo otro proyecto. Asignación incierta. |
| `chargeAvailPower`, `dischargeAvailPower` | potencia de carga y descarga disponible | `hypothesis` (hipótesis) | Aparece solo en datos de prueba de otro proyecto. No comparado. |

**Integral del contador (smart meter) (2026-12-10, 15:14 a 15:25).** Once muestras de la potencia total del contador, tomadas con un minuto de diferencia e integradas con la regla del trapecio, dan 2255 Wh. El contador de energía del smart meter subió 2141 Wh en los mismos 603 segundos. La diferencia es de -5 %. El muestreo de un minuto es grueso para el cambio de 1,4 kW durante la descarga, lo que puede explicar parte de la diferencia. Estado: `derived` (derivado).

## 8. Otros campos

| Campo | Significado | Estado | Base y notas |
|---|---|---|---|
| `electricLevel` | estado de carga | `derived` (derivado) | Estado de carga de la batería en porcentaje. La documentación de la cloud y otros proyectos coinciden en el significado. Coherente con la tensión de las mediciones. No hay comparación documentada con la app (sección 11). |
| `socSet` | estado de carga objetivo | `derived` (derivado) | Valor bruto en pasos de 0,1 % (1000 = 100 %), constante en todas las lecturas. Otros cuatro proyectos usan la misma escala. |
| `minSoc` | estado de carga mínimo | `derived` (derivado) | Valor bruto en pasos de 0,1 % (100 = 10 %), constante. El evento de descarga transcurrió entre 10 % y 11 %, así que el valor no lo detuvo. No se ha probado si es un límite duro. |
| `totalVol` | tensión de la batería | `derived` (derivado) | Pasos de 0,01 V (documentación de la cloud y tres otros proyectos). 47,70 V en la instantánea, 46,0 V en el punto más bajo del evento de descarga, 47,5 V tras la recuperación. |
| `pack.maxTemp` | temperatura de la batería | `derived` (derivado) | Unidad plausible según la fórmula local con desfase. No confirmada por la app (véase abajo). |
| `remainOutTime` | tiempo de salida restante | `hypothesis` (hipótesis) | Otros proyectos dan minutos. No comprobado frente a la cloud ni a la app. 59940 es un valor de sustitución para «sin estimación». Valores vistos en la ventana: 16, 35, 645, 1290 y 59940, que cambian sin motivo visible. |
| `todayEnergy` | energía del día (Wh) | `hypothesis` (hipótesis) | Véase la sección 5. |
| `chargePower` (en vivo) | potencia de carga en vivo | `hypothesis` (hipótesis) | Un pico de 1084 W durante 3 s sin cambios en los campos de la batería. Integral de 0,90 Wh en 10 minutos. No identificado. |
| `outputPower` (en vivo) | potencia de salida en vivo | `hypothesis` (hipótesis) | Un evento de 800 W durante unos 27 s, coincidente con la salida a la casa. Integral de 5,66 Wh. Se mantiene como hipótesis (sección 12). |
| `packState` | código de estado de la batería | `hypothesis` (hipótesis) | Documentación de la cloud: 0 reposo, 1 entrada, 2 salida. Las observaciones no respaldan 1 como significado único (1 aparece también en reposo), véase la sección 13. Para 2, coherente con la sección 4. No comparado con la app. |
| `gridState` | estado de la conexión a la red | `hypothesis` (hipótesis) | Nombrado como estado de conexión. La correspondencia de 1 con «conectado» es solo indirecta. |
| `faultLevel` | gravedad del fallo | `hypothesis` (hipótesis) | Una fuente lo nombra. Niveles desconocidos. Cero en todas las lecturas. |
| `mode`, `chargeMode`, `LCNState` | no asignados | `hypothesis` (hipótesis) | Vistos en los mensajes MQTT, no en el fixture de prueba. Constantes en la ventana (0, 0, 1). Significado desconocido. |
| `acMode` | no asignado (configuración) | `hypothesis` (hipótesis) | Constante en 2 en la ventana. Significado desconocido. |
| `hyperTmp` | no asignado | `hypothesis` (hipótesis) | Otros proyectos leen una temperatura en pasos de 0,1 K. La documentación de la cloud no lista el campo. |
| `batcur` | no asignado | `hypothesis` (hipótesis) | Ninguna fuente define el signo. Una vez conocido, podría servir de comprobación independiente del sentido de los flujos. |

### Temperatura del pack

Circulan tres lecturas del mismo valor bruto:

| Fuente | Fórmula | El valor bruto 284,1 resulta en |
|---|---|---|
| Documentación oficial de la cloud | valor en kelvin | 10,95 °C |
| Otros proyectos (ocho referencias) | (valor - 2731) / 10 °C, unidad bruta 0,1 K | -244,7 °C |
| La integración | valor / 10 °C, sin desfase | 28,41 °C |

La prueba de la integración usa 284,1 y espera 28,41 °C. Las fuentes no deciden cuál lectura es la correcta. La cloud envía decimales (284,1), mientras que los otros proyectos usan enteros, lo que hace dudoso el traslado.

> **Advertencia.** No lea la temperatura del pack como °C hasta que se haya comparado con la app a una temperatura conocida. La integración la marca como `hypothesis` (hipótesis) desde la 0.5.0. Esta página no respalda ese estado para la unidad (sección 11).

## 9. Ajustes: app y cloud

El 2026-12-10 hacia las 16:31, los ajustes mostrados en la app se compararon a mano con los valores de la cloud. Los ajustes solo se leyeron, no se cambiaron.

| Ajuste en la app | Campo de la cloud | Valor en la cloud | Resultado |
|---|---|---|---|
| Límite máximo de descarga, 800 W | `dischargeLimit` | 800 | coincide: `verified` (verificado) |
| Límite máximo de carga, 1200 W | `chargeLimit` | 1200 | coincide: `verified` (verificado) |
| Corriente máxima, 63 A | `currentLimit` | 63 | coincide: `verified` (verificado) |
| Tarifa fija, 0,30 € por kWh | `fixPrice` | 0,3 | coincide: `verified` (verificado) |
| Exportar energía sobrante: desactivado | `energyExport`, `exportLimit` | 2 y 0 | probablemente desactivado: `derived` (derivado). No se cambió. |

- Desde el 2026-12-31, la integración de solo lectura expone `chargeLimit`, `dischargeLimit` y `currentLimit` como sensores en un dispositivo HEMS separado; sigue sin escribir estos ajustes.
- En el equipo, `outputLimit` e `inverseMaxPower` son ambos 800 W, coincidiendo con el límite de descarga.
- **Advertencia:** el `inputLimit` del equipo es 0. No es el límite de carga. El límite de carga es `chargeLimit`.

## 10. Nombre del modelo

La integración denomina el equipo **SolarFlow 800 Pro2**. El nombre es una constante fija. El nombre del equipo que se muestra en Home Assistant procede de la cloud. La carga de prueba no tiene campo de modelo, así que el modelo no está confirmado por ningún campo. Otro proyecto llama a su equipo «SolarFlow 800 Pro» (sin el 2) y afirma que solo probó ese modelo. Estado: `derived` (derivado) a partir del nombre del equipo.

## 11. Contradicciones y cómo se tratan

| N.º | Tema | Qué dicen las fuentes | Tratamiento |
|---|---|---|---|
| 1 | Historial del sentido de la batería | 0.3.0b2 intercambió los flujos. 0.3.0b3 lo retiró. 0.5.0 restableció el sentido de carga. | Resuelto como en la sección 4. El sentido de descarga sigue como `derived` (derivado). |
| 2 | Intercambio «verificado» afirmado | Otro proyecto afirma que los dos campos de la batería están intercambiados en este modelo y que lo verificó. Sus propios comentarios de configuración usan los nombres oficiales. | No aceptado como prueba. Si el intercambio fuera real, el sentido de la sección 4 sería incorrecto. Lo decide una comparación con la app. |
| 3 | Signo del valor neto | Otra integración usa positivo para descarga. Esta integración usa positivo para carga. | Esta página usa el signo de la integración. Compruebe el signo antes de comparar valores. |
| 4 | Unidad de la temperatura del pack | Tres lecturas (sección 8). | Abierto. Hace falta una comparación con la app. |
| 5 | Estado de los campos de estado de carga | La integración y el catálogo de entidades califican `electricLevel`, `minSoc` y `socSet` de `verified` (verificado) frente a la app. No hay comparación documentada de estos campos con la app. | Resuelto en 0.5.0: la integración ahora los clasifica como `derived` (derivado), como esta página. |
| 6 | Nombres de los campos PV | La documentación de la cloud nombra `solarPower1` y `solarPower2`. La integración asigna `pvPower1` a `pvPower4` (otro proyecto) y lista `solarPower1` y `solarPower2` como inciertos. | Parcialmente resuelto para `pvPower1` y `pvPower3` mediante la comparación del 2026-12-11 (sección 17, una lectura cada uno). `pvPower2` y `pvPower4` solo a 0 W. Abierto: valores distintos de cero para las cuatro entradas, y la asignación de `solarPower1` y `solarPower2`. |
| 7 | Estado de los valores del contador | La integración clasifica los valores del contador como `verified` (verificado). Esta página tiene una comprobación por integral (-5 %), pero no hay comparación documentada de los valores del contador con la app. | Resuelto en 0.5.0: la integración ahora clasifica los valores del contador como `derived` (derivado), como sugiere la comprobación por integral. |
| 8 | Energía del día | Versiones anteriores la clasificaron como `verified` (verificado). Corregido en 0.5.0. La clave de la entidad contiene «kWh», pero la unidad es Wh. | `hypothesis` (hipótesis). Las claves no se renombran, porque eso cambiaría los IDs de las entidades. |
| 9 | Flujo A durante la descarga | El flujo A marcó 0 W durante el evento de descarga. | No es una contradicción. La lectura de carga predice 0 W durante una descarga. |
| 10 | Valor de carga único | La lectura de 11 W llegó con una caída de tensión de 0,10 V en la misma instantánea. La hora de la lectura de la app no está registrada. | Se mantiene `verified` (verificado) según la regla (una comparación con la app). Débil hasta que haya más datos de carga. |
| 11 | PV en una instantánea | `solarInputPower` marcó 11 W mientras todos los campos `pvPower` marcaron 0. | No resuelto. |
| 12 | Estado de carga durante la descarga | El estado de carga subió un paso en el minuto del evento. | Abierto. Un paso es más grueso que la energía del evento (sección 4). |

## 12. Puntos abiertos

Las pruebas que cambian el funcionamiento del equipo las realiza el propietario de la instalación y necesitan su aprobación explícita. Todo lo demás es de solo lectura.

| Punto | Condición para la prueba | Estado |
|---|---|---|
| Sentido y valor de carga | Cargar desde excedente FV o desde la red. Leer el valor de carga de la app al inicio y al final. Registrar `outputPackPower`, `electricLevel` y `todayEnergy`. | Se observó una fase natural de carga CA (sección 7); siguen pendientes la comparación prevista con la app y la carga desde excedente FV. |
| Descarga con carga conocida | Encender un consumidor conocido de potencia conocida mientras la batería lo alimenta. Leer la app y la cloud a la vez. | Solo un evento. |
| Signo del valor neto de la batería | Se deduce de las dos pruebas anteriores. | Abierto. |
| Entradas PV | Luz de día. Leer `solarInputPower`, `pvPower1` a `pvPower4`, `solarPower1` y `solarPower2`, y el valor de la app de cada entrada al mismo tiempo. | `pvPower1` y `pvPower3` comparados una vez el 2026-12-11 (sección 17). `pvPower2` y `pvPower4` comparados solo a 0 W. Abierto. |
| PV2 y PV4 a valores distintos de cero | Luz de día. Leer el valor de la app y el de la integración para `pvPower2` y `pvPower4` al mismo tiempo, con un valor superior a 0 W. | Aún no comparado. |
| Unidad de la temperatura del pack | Dos lecturas a temperaturas conocidas, comparadas con la app. | Abierto. |
| Energía del día | Reproducir el balance diario de la app en Wh durante una ventana definida. Comprobar si `todayEnergy` sigue alguna entrada. | No reproducido. |
| Tiempo de salida restante | Comparar con la pantalla de la app durante una descarga. Confirmar la unidad. | Abierto. |
| Toma fuera de red | Carga fuera de red de potencia conocida. | Confirmado por el usuario; el equipo tiene una toma. |
| Valores en vivo `outputPower` y `chargePower` | Comparar con la app durante eventos de carga y descarga. | `hypothesis` (hipótesis). |
| Interruptor de exportación | No forma parte de estas pruebas. Solo con la aprobación explícita del propietario. | No conmutado. |
| Grabación continua | Evaluar tras al menos 60 minutos: cambios por campo y sus horas, solo de forma agregada. | En curso. Aún no evaluado. |

## 13. Códigos de estado

`packState` (batería), `gridState` (conexión a la red) y `faultLevel` (gravedad del fallo) son hipótesis. Se crean desactivados, en la categoría de diagnóstico.

| Campo y código | Observación | Valoración |
|---|---|---|
| `packState` 0 | No observado. | Abierto. Significado no establecido. La documentación de la cloud lo nombra «reposo». |
| `packState` 1 | Visto durante la carga y en reposo. | La documentación lo nombra «entrada». Un único significado no encaja con ambos casos, así que 1 no se lee como «carga». |
| `packState` 2 | Coincide de forma fiable con la descarga en las observaciones. | Coherente con el sentido de descarga de la sección 4. No comparado con la app; el estado sigue siendo `hypothesis` (hipótesis). |
| `gridState`, `faultLevel` | Ninguna observación nueva en esta versión. | Sin cambios, véase la sección 8. |

El valor se muestra sin cambios como número. Una etiqueta de texto sería una interpretación que los datos aún no respaldan.

## 14. Intervalos de consulta

El intervalo de consulta de la nube se fijó en 10, 30 y 60 segundos. Cada ajuste duró 5 minutos y todas las respuestas fueron correctas.

| Intervalo | Solicitudes en 5 minutos | Estado HTTP | Tiempo de respuesta mediano |
|---|---|---|---|
| 10 s | 30 | 200 en todos los casos | 203 ms |
| 30 s | 10 | 200 en todos los casos | 140 ms |
| 60 s | 5 | 200 en todos los casos | 145 ms |

- No se observó limitación de peticiones.
- La prueba muestra que la nube responde en los tres intervalos. No muestra que los valores sean más frescos con intervalos más cortos. **La frescura no está demostrada.** Con esta prueba no se conoce la frecuencia de actualización de la nube.
- Fuente: notas de prueba del mantenedor. Los datos brutos no están en el repositorio y la fecha de la prueba no está registrada. Considérense preliminares las cifras hasta que se publiquen los datos agregados.

## 15. Totales de energía

- `sf_pack_charge_total_kwh` y `sf_pack_discharge_total_kwh` se integran a partir de la potencia de la batería: carga desde el flujo A (`outputPackPower`), descarga desde el flujo B (`packInputPower`). La integración usa la regla del trapecio entre dos consultas consecutivas. Un hueco de más de 180 segundos no se integra, porque la potencia en ese intervalo es desconocida.
- `sf_pv_total_kwh` es la suma de los cuatro canales FV (campos `pvPower1` a `pvPower4`, expuestos como `sf_pv1_power_w` a `sf_pv4_power_w`), integrada en el intervalo de consulta. No usa `solarInputPower`. Estado `derived`; activado por defecto. Los canales 2 y 4 todavía no se han comparado con un valor distinto de cero.
- La cloud no proporciona un contador de energía para la batería ni para la FV. Los totales son, por tanto, estimaciones, y el error de muestreo del intervalo de consulta sigue presente.
- La comprobación del contador (sección 7) da -5 % para una integración del mismo tipo durante 603 segundos con muestras de un minuto. Los totales de batería no tienen comparación con la app ni con un contador, así que su error no está medido.
- Estado: totales de energía calculados de la batería y energía FV total `derived` (derivados). Para la energía FV siguen pendientes la comparación con los totales diarios de la app y los valores distintos de cero de los canales 2 y 4.

## 16. Reproducibilidad

**En el repositorio.** `custom_components/zendure_cloud/client/mapping.py` contiene la asignación y el estado de cada campo. `tests/test_mapping.py` falla cuando un campo de la cloud no está asignado ni listado con un motivo. `tests/fixtures/snapshot.json` es una carga de prueba. [entity-catalog.es.md](entity-catalog.es.md) indica qué campo se convierte en qué entidad, y por qué los demás no.

**Fuera del repositorio.** Los scripts de grabación y evaluación no se publican, porque necesitan la cuenta. Hacen tres cosas: muestrear el detalle de la cloud una vez por minuto y guardar la hora y los valores, grabar los mensajes de energía MQTT con sus marcas de tiempo, y calcular los cambios por campo y las integrales. Los pasos siguientes describen el método para que pueda repetirse.

**Pasos.**

1. Solo lectura. Sin peticiones de escritura. Utilice solo la petición de detalle y la suscripción pasiva a MQTT.
2. Muestree el detalle del equipo una vez por minuto, con el mismo intervalo que la integración. Guarde la marca de tiempo y los campos de las secciones 4, 6, 7 y 8.
3. Registre los mensajes de energía MQTT con sus marcas de tiempo. En la ventana del 2026-12-10 hubo unos siete por minuto.
4. Anote los valores de la app al inicio y al final de una ventana, con fecha, hora y las etiquetas de la app. No registre nombres de cuenta.
5. Evalúe: cambios por campo y sus horas. Integrales de potencia (regla del trapecio para las muestras, mantener el último valor para los mensajes MQTT). Compare los totales de energía con el contador de energía del smart meter.
6. Publique solo resultados agregados. Sin volcados en bruto con identificadores.

**Límites.** Una muestra de un minuto no puede fechar eventos más cortos que un minuto. La hora de los eventos cortos solo procede de los mensajes MQTT.

## 17. Verificación frente a la app

El 2026-12-11 los valores mostrados en la app se anotaron a mano y se compararon con los de la integración. Cada fila indica la hora de la lectura de la app, el valor de la app, el valor de la integración y la desviación (integración menos app). El estado es el que la integración asigna al campo.

| Campo | Hora de la lectura | App | Integración | Desviación | Estado |
|---|---|---|---|---|---|
| Potencia PV1 (`pvPower1`) | 2026-12-11, 09:12 | 110 W | 111 W | +1 W | `verified` (verificado) |
| Potencia PV3 (`pvPower3`) | 2026-12-11, 09:12 | 125 W | 126 W | +1 W | `verified` (verificado) |
| Potencia PV2 (`pvPower2`) | 2026-12-11, hora no anotada | 0 W | 0 W | 0 W | `derived` (derivado) |
| Potencia PV4 (`pvPower4`) | 2026-12-11, hora no anotada | 0 W | 0 W | 0 W | `derived` (derivado) |
| Potencia PV1 (`pvPower1`) | 2026-12-11, 09:15 | no leída | 136 W | no comparada | ver 09:12 |
| Potencia PV3 (`pvPower3`) | 2026-12-11, 09:15 | no leída | 134 W | no comparada | ver 09:12 |
| Potencia FV total (`solarInputPower`, `sf_pv_power_w`) | 2026-12-11, hacia las 09:15 | 266 W | 270 W (entidad directa de HA; recorder a las 09:15:10) | +4 W | `verified` (verificado) |
| Potencia de carga de la batería (`outputPackPower`) | 2026-12-11, 09:15 | 64 W | 67 W | +3 W | `verified` (verificado) |
| Salida a la casa (`outputHomePower`, `sf_home_power_w`) | 2026-12-11, hacia las 09:15 | 202 W | 203 W (entidad directa de HA) | +1 W | `verified` (verificado) |
| Energía tomada de la red hoy, suma de los circuitos del contador (`meter_energy_today_kwh`) | 2026-12-11, 09:21 | 29,03 kWh | 29,03 kWh | 0 kWh | `derived` (derivado) |
| Entrada PC, energía del día (`todayEnergy`) | 2026-12-10, 16:30 | 0,57 Wh | 0,57 Wh | 0 Wh | `hypothesis` (hipótesis) |

**Notas sobre la tabla.**

- Los valores de la app se leyeron a mano en momentos ligeramente distintos. Las horas son aproximadas.
- PV2 y PV4: la app y la integración mostraron cada una 0 W (lectura del 2026-12-11, hora no anotada). La comparación cubre solo 0 W. Una comparación con un valor distinto de cero sigue pendiente.
- Hacia las 09:15 la entidad directa de HA de potencia total procedente de `solarInputPower` mostró por separado 270 W, registrado a las 09:15:10, frente a los 266 W de la app en un momento aproximadamente simultáneo. PV1 y PV3 también mostraron 136 W y 134 W, sumando 270 W; esa suma no es la base de la comparación del campo directo ni demuestra igualdad con los canales. No se leyeron sus valores en la app a las 09:15, por lo que la comparación por canal se basa en la lectura de las 09:12.
- La app muestra una inyección a la red de 2,8 kWh. El contador de inyección del contador (`meter_export_today_kwh`) marca 0 kWh. No coinciden. Abierto.
- La app muestra además un total del día de 29,18 kWh de consumo de red; no se comparó directamente.

**Método.** Un valor instantáneo se compara con el valor de la app leído en un momento aproximadamente simultáneo. Los totales diarios se integran a partir de las estadísticas (medias horarias) desde las 0:00, una vez cerradas las horas. La comparación de los totales diarios sigue pendiente.

**Explícitamente abiertos.** PV2 y PV4 a valores distintos de cero: aún no comparados. Energía solar diaria, energía cargada y descargada de la batería, salida a la casa y toma fuera de red. Los valores de la app para la toma fuera de red son 60,05 Wh, 29,93 Wh, 16,5 Wh, 32,89 Wh y 115,17 Wh. Ninguno se ha comparado con la integración.

**Límites.** Una lectura por campo no es una prueba de estabilidad. La verificación PV se apoya en una lectura por campo. PV2 y PV4 se compararon solo a 0 W.
