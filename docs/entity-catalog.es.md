# Catálogo de entidades: SolarFlow 800 Pro2

> English primary version: [entity-catalog.md](entity-catalog.md) · Deutsche Fassung: [entity-catalog.de.md](entity-catalog.de.md) · Version française: [entity-catalog.fr.md](entity-catalog.fr.md) · Versión en español: this page

Esta página explica qué campos de la cloud de Zendure para el SolarFlow 800 Pro2 se convierten en entidades, y por qué los demás no. La asignación de referencia está en `custom_components/zendure_cloud/client/mapping.py`. Una prueba (`tests/test_mapping.py`, clase `FieldCoverageTest`) falla si aparece un campo nuevo de la cloud que no está asignado ni listado con un motivo. Los valores en vivo del broker MQTT tienen su propia sección más abajo.

## Valores de estado

| Estado | Significado | Activada por defecto |
|---|---|---|
| `verified` (verificado) | Comparado con el valor que muestra la app de Zendure | sí |
| `derived` (derivado) | Se deduce de la estructura de la respuesta o de una medición coherente | sí |
| `hypothesis` (hipótesis) | Plausible según el nombre del campo o la etiqueta, no validado | no |

Los nombres de entidad no llevan un marcador de «no verificado». El estado de evidencia sigue visible en el atributo `evidence_status`; los nombres son solo nombres para mostrar y las claves de entidad y los IDs únicos no cambian.

## Entradas PV

La cloud informa de cuatro entradas PV (`pvNum` = 4) con los campos `pvPower1` a `pvPower4`, y del total `solarInputPower`. Todas son entidades. El 2026-12-11, PV1 (`sf_pv1_power_w`) y PV3 (`sf_pv3_power_w`) coincidieron con la pantalla de la app en una lectura (`verified`). PV2 (`sf_pv2_power_w`) y PV4 (`sf_pv4_power_w`) coincidieron con 0 W en una lectura de la app el 2026-12-11 (hora no anotada); son `derived` (identidad de campo, todavía no comparadas con un valor distinto de cero). La potencia FV total `solarInputPower` (`sf_pv_power_w`) está `verified` mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: app 266 W, entidad directa de Home Assistant 270 W (recorder a las 09:15:10). Está activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. No se usa para el total de energía FV, que integra PV1–PV4. Detalles: [FINDINGS.es.md](FINDINGS.es.md), sección 17.

## Batería

- Estado de carga y límites: `electricLevel`, `minSoc`, `socSet` (`derived` (derivado): coherentes con la tensión de la batería y los límites; aún no comparados con la app).
- Temperatura: `maxTemp` del pack de la batería (`derived` (derivado): la unidad es plausible según la fórmula local con desfase, pero no está confirmada por la app).
- Tensión: `totalVol` del pack en 0,01 V (`derived` (derivado); coherente con las tensiones de celda `maxVol` y `minVol`, que también están en 0,01 V).
- Carga y descarga: el flujo A (`outputPackPower`) es la potencia de carga y el flujo B (`packInputPower`) la potencia de descarga. Otros proyectos externos coinciden en este sentido; la documentación de la cloud nombra los campos sin indicar dirección. La app mostró 11 W durante la carga, lo que coincide con el flujo A. El único evento de descarga medido coincidió con el flujo B (799 W con caída de tensión), pero el estado de carga subió en el mismo minuto y el flujo A marcó 0 W allí. Por tanto, el sentido de descarga está respaldado, pero **todavía no confirmado del todo**.
- `sf_battery_power_w` es el flujo A menos el flujo B: positivo durante la carga, negativo durante la descarga. Es el signo opuesto al valor de batería de la integración de Zendure para Home Assistant.
- Entidades por pack: si `packDataList` contiene un pack, la integración crea `sf_pack1_*`, `sf_pack2_*`, etc. para los packs 1–8. SOC, potencia, corriente, estado y estado de calefacción están disponibles. Los números de serie de los packs nunca se usan como ID o nombre de entidad.
- Medidas por pack: para cada pack informado 1–8, la integración asigna SOC, potencia, corriente, estado y estado de calefacción a `sf_pack<n>_<soc_percent|power_w|current_a|state|heat_state>`. Los números de serie nunca se exponen.
- Firmware: la cadena de versión `version` del pack (`derived` (derivado)).

## Salida, red y límites

`outputHomePower` (`sf_home_power_w`, «salida a la casa») está `verified` (verificado) mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: app 202 W y entidad directa de Home Assistant 203 W. Es la salida a la casa, no el consumo total ni solo la potencia de la batería; esto no confirma el sentido de consumo o inyección de la red. Un evento anterior mostró 799 W, coincidente con la salida MQTT. La toma fuera de red `gridOffPower` (entidad «Off-grid outlet») es `derived` (derivada): el equipo tiene una toma fuera de red y existe una lectura diaria de energía en la app, pero no se ha comparado ninguna potencia. `gridOffPower2` no está presente en este equipo y no se asigna. `gridInputPower` (`sf_grid_input_w`) es `derived` (derivado): una fase natural de carga el 2026-12-11 hacia las 16:38:20 mostró 1000 W frente a unos 999,7 W de un enchufe medidor. Es la entrada CA de SolarFlow, no la inyección a la red ni el consumo total de la vivienda desde la red; el enchufe muestra valores positivos en ambos sentidos. Sin comparación con la app ni validación de otros modos. Activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. Los demás campos de salida (`acOutputPower`, `dcOutputPower`, `invOutputPower`) y las potencias disponibles (`chargeAvailPower`, `dischargeAvailPower`) son `hypothesis` (hipótesis). `outputLimit` e `inverseMaxPower` son `derived` (derivados).

## Energía y tiempo

- `todayEnergy`: energía del día en Wh; `hypothesis` (hipótesis), no verificado. El valor se mantuvo en 0,57 Wh durante una descarga de 10 minutos y no coincide con el balance diario de la app (239 Wh de entrada, 77 Wh de salida). La entidad está desactivada por defecto. Las versiones anteriores de esta página lo listaban como `verified` (verificado); eso era un error.
- `remainOutTime`: tiempo de salida restante, unidad minutos supuesta; `hypothesis` (hipótesis). El valor 59940 (999 horas) es un valor de sustitución para «sin estimación» y se muestra como no disponible.
- `remainInputTime`: tiempo de entrada/carga restante, unidad minutos supuesta; `hypothesis` (hipótesis). El valor 59940 (999 horas) significa «sin estimación» y se muestra como no disponible.
- `packNum`: número de packs de batería informado por la cloud (`derived`, derivado; no se exponen números de serie de pack como entidades).

- `sf_pack_charge_total_kwh` («Batería cargada total (calculada)») y `sf_pack_discharge_total_kwh` («Batería descargada total (calculada)»): energía integrada a partir de la potencia de la batería entre dos consultas (regla del trapecio). Los huecos de más de 180 segundos no se integran. `derived` (derivado); activadas por defecto. La cloud no proporciona un contador de energía para la batería, así que son estimaciones.
- `sf_pv_total_kwh` («Energía FV total (calculada)»): suma de los cuatro canales FV (`sf_pv1_power_w` a `sf_pv4_power_w`), integrada en el intervalo de consulta. `derived` (derivada); activada por defecto; no es una entidad de diagnóstico. Abierto: comparación con los totales diarios de la app.

## Estados y fallos

`packState`, `gridState`, `faultLevel`: códigos de estado, significado no establecido (`hypothesis` (hipótesis), categoría de diagnóstico). Observaciones y valoraciones: [FINDINGS.es.md](FINDINGS.es.md), sección 13.

## Valores en vivo por MQTT

El broker MQTT de la cloud envía mensajes en vivo para el smart meter y para el SolarFlow. La integración solo se suscribe a ellos y nunca publica nada. La asignación está en `map_mqtt_report` y `map_mqtt_energy` en `mapping.py`.

| Mensaje | Entidad | Estado | Activada por defecto |
|---|---|---|---|
| Informe del smart meter | `meter_power_w`, `meter_energy_total_kwh`, `meter_phase1_w` a `meter_phase3_w` | como los valores consultados: `derived` (derivado) | sí. Sin entidades nuevas. |
| Propiedades/energía SolarFlow | SOC, límites SOC, PV, carga/descarga, entrada AC/red, salida a casa/off-grid, límite de salida y tiempos restantes | derivado o hipótesis según el campo | solo entidades existentes |
| Datos de pack SolarFlow | temperatura, tensión total, tensiones min/max de celdas y firmware | derivado | solo entidades existentes si el payload contiene un pack |
| Energía del SolarFlow | `sf_output_power_w` (campo MQTT `outputPower`) | `hypothesis` (hipótesis) | no |
| Energía del SolarFlow | `sf_charge_power_w` (campo MQTT `chargePower`) | `hypothesis` (hipótesis) | no |

- Las entidades del smart meter son las mismas entidades que las consultadas. Un valor en vivo reemplaza al valor consultado mientras tenga como máximo 120 segundos.
- Las dos entidades SolarFlow se crean cuando llega el primer mensaje en vivo, no durante la configuración. No tienen valor consultado. Tras 120 segundos sin mensaje en vivo, muestran «unavailable».
- El sentido de ambos valores **todavía no está validado**.
- La consulta HTTP de detalle no asigna `outputPower` ni `chargePower`. Solo aparecen aquí, a partir del mensaje de energía MQTT.

## No asignados, con motivo

| Grupo | Campos (ejemplos) | Motivo |
|---|---|---|
| Promedios de ciclo | `solarInputPowerCycle`, `packInputPowerCycle`, `gridInputPowerCycle` | Promedios; se usan los valores instantáneos |
| Configuración | `smartMode`, `acMode`, `socLimit`, `panelNums`, `acCoupling` | Ajustes, no mediciones |
| Identificadores y metadatos | `productType`, `bindId`, `clusterId`, `version`, `isDeleted` | Identificadores o contadores |
| Marcas de tiempo | `createTime`, `updateTime` | Todavía no se usan |
| Duplicados | pack `socLevel` (igual que `electricLevel`), pack `softVersion` (firmware como número, igual que la cadena `version`) | Misma información |
| Inciertos | `solarPower1`, `solarPower2`, `energyPower`, `outputInversePower`, `hyperTmp` | Significado no establecido; cero o sin información en las pruebas |
| No presente en este equipo | `gridOffPower2` | El equipo solo tiene una toma fuera de red; el campo siempre es 0 |
| Campos de texto | nombres, números de serie, datos de red | No son mediciones; nunca se guardan como entidades |

`outputPower` y `chargePower` no se asignan desde el detalle HTTP. El mensaje de energía MQTT con los mismos nombres de campo alimenta las dos entidades en vivo de arriba.

Los números de serie, las claves del equipo y las direcciones de red nunca se muestran como entidades.

## IDs de entidades que no coinciden con el nombre

Algunos IDs de entidades se crearon con un nombre anterior y no se cambiaron al corregir los nombres. La integración asigna los valores por el ID único (clave del equipo y del campo), no por el ID de entidad. Los IDs de entidad se mantienen sin cambios para que las automatizaciones y los paneles no se rompan.

| El ID de entidad termina en | Nombre actual | Clave | Nota |
|---|---|---|---|
| `akku_ladeleistung` | Potencia de descarga de la batería | `sf_pack_input_power_w` | El ID dice carga; el campo mide la descarga. |
| `akku_entladeleistung` | Potencia de carga de la batería | `sf_pack_output_power_w` | El ID dice descarga; el campo mide la carga. |
| `netzeinspeisung` | Potencia total de entrada CA | `sf_grid_input_w` | El ID sugiere inyección a la red; el campo observado es la entrada CA de SolarFlow, no inyección ni consumo total de la vivienda desde la red. |

La causa es la denominación temprana. Los cambios de nombre solo modificaron los nombres mostrados (véase [CHANGELOG.es.md](../CHANGELOG.es.md), 0.3.0b2 y 0.3.0b3).

## Verificación frente a la app

El 2026-12-11 se compararon con la app los valores de las entidades siguientes (entrada PC el 2026-12-10). El método, las notas y los puntos abiertos están en [FINDINGS.es.md](FINDINGS.es.md), sección 17.

| Entidad (clave) | Hora de la lectura | App | Integración | Desviación | Estado |
|---|---|---|---|---|---|
| Potencia PV1 (`sf_pv1_power_w`) | 09:12 | 110 W | 111 W | +1 W | `verified` (verificado) |
| Potencia PV3 (`sf_pv3_power_w`) | 09:12 | 125 W | 126 W | +1 W | `verified` (verificado) |
| Potencia PV2 (`sf_pv2_power_w`) | 2026-12-11, hora no anotada | 0 W | 0 W | 0 W | `derived` (derivado) |
| Potencia PV4 (`sf_pv4_power_w`) | 2026-12-11, hora no anotada | 0 W | 0 W | 0 W | `derived` (derivado) |
| Potencia FV total (`sf_pv_power_w`) | hacia las 09:15 | 266 W | 270 W (entidad directa; recorder a las 09:15:10) | +4 W | `verified` (verificado) |
| Potencia de carga de la batería (`sf_pack_output_power_w`) | 09:15 | 64 W | 67 W | +3 W | `verified` (verificado) |
| Salida a la casa (`sf_home_power_w`) | hacia las 09:15 | 202 W | 203 W (entidad directa de HA) | +1 W | `verified` (verificado) |
| Energía tomada de la red hoy (`meter_energy_today_kwh`) | 09:21 | 29,03 kWh | 29,03 kWh | 0 kWh | `derived` (derivado) |
| Entrada PC, energía del día (`sf_today_energy_kwh`) | 2026-12-10, 16:30 | 0,57 Wh | 0,57 Wh | 0 Wh | `hypothesis` (hipótesis) |

## Puntos abiertos

- PV2 y PV4 a valores distintos de cero: aún no comparados. Se necesitan más comparaciones de la potencia FV total, la batería y los campos de salida. La instantánea anterior de 11 W en `solarInputPower` con PV1–PV4 a 0 W sigue sin resolver; la coincidencia a las 09:15 no demuestra igualdad con los canales. Los totales diarios todavía no se han comparado (véase [FINDINGS.es.md](FINDINGS.es.md), sección 17).
- El sentido de los valores en vivo `sf_output_power_w` y `sf_charge_power_w` debe compararse con la app.
- `sf_output_power_w`: un evento medido (800 W) apunta a salida hacia la casa. El estado sigue siendo `hypothesis` (hipótesis) por ahora, porque cambiarlo a `derived` (derivado) activaría también la entidad por defecto. Es una decisión aparte.
- Sentido de la descarga: confírmelo con una descarga con carga conocida mientras se registra el estado de carga.
- `todayEnergy`: reproduzca el balance diario de la app en Wh.
- Los mensajes MQTT pueden incluir campos que todavía no se usan. Solo se usan los campos listados arriba.
