# Hoja de ruta

> English primary version: [roadmap.md](roadmap.md) · Deutsche Fassung: [roadmap.de.md](roadmap.de.md) · Version française: [roadmap.fr.md](roadmap.fr.md) · Versión en español: [roadmap.es.md](roadmap.es.md)

Objetivo: la integración de la nube de Zendure de solo lectura más fiable para Home Assistant. Cada punto indica qué está terminado y cómo se comprobó.

## Terminado en 0.4.0-beta.1

- **Dispositivos propios y compartidos.** Los dispositivos que una cuenta puede ver a través de su instalación (acceso de invitado o familiar) se encuentran y se combinan con los dispositivos propios mediante el ID del dispositivo. Prueba del mantenedor en una instancia en funcionamiento (no reproducible desde el repositorio): la cuenta de invitado y la cuenta principal reciben la misma instalación y los mismos IDs de dispositivo.
- **Protección contra duplicados.** Una segunda entrada para dispositivos ya configurados se rechaza con un mensaje claro. Prueba del mantenedor con la cuenta de invitado en una instancia en funcionamiento.
- **Reparación por un nuevo inicio de sesión.** Si la nube rechaza la contraseña guardada, aparece una reparación en Home Assistant. Con ella se inicia el inicio de sesión. Cubierto por pruebas.
- **Nombre completo de la cuenta.** El título de la entrada muestra el nombre completo de la cuenta, también en entradas creadas antes.
- **Lint y versión.** Las comprobaciones de Ruff y el formateo pasan; el flujo de trabajo de versión construye el ZIP a partir de la sección del changelog.

## Terminado desde 0.4.1 (en 0.5.0)

- **Actualizaciones en vivo mediante MQTT (solo lectura).** El broker MQTT de la nube entrega valores en vivo para el Smart Meter y el SolarFlow entre los sondeos cada 60 segundos. La integración solo se suscribe y nunca publica. Comprobado: cubierto por pruebas unitarias y de integración (`tests/test_mqtt_live.py`, `tests_ha/test_mqtt_integration.py`). Este repositorio no documenta una comparación de los valores en vivo con la aplicación.
- **Flujos de batería nombrados por dirección.** `outputPackPower` es la potencia de carga: confirmada frente a un valor de la aplicación (11 W cargando), y otros proyectos externos coinciden. `packInputPower` es la potencia de descarga: derivada de proyectos externos y de un evento de descarga medido, no comparada con la aplicación. La suma de potencia de la batería (positiva = carga) sigue siendo una hipótesis.
- **Las entidades eliminadas vuelven sin reiniciar.** Una entidad eliminada del registro de entidades se vuelve a crear en la siguiente actualización, siempre que el dispositivo siga entregando su valor. Cubierto por `tests_ha/test_sensor_platform.py`.

## Terminado desde 0.6.0 (en 0.7.0)

- **Intervalo de consulta ajustable.** Ajustes > Dispositivos y servicios > Zendure Cloud (read-only) > Configurar, campo «Intervalo de consulta». Predeterminado: 60 segundos; rango: de 10 a 300 segundos. Medido con 10, 30 y 60 segundos: todas las respuestas fueron correctas. La frescura de los valores no está demostrada (véase [FINDINGS.es.md](FINDINGS.es.md), sección 14). Cubierto por `tests_ha/test_options.py`.
- **Totales de energía de batería calculados.** «Batería cargada total» y «Batería descargada total» para el panel de energía, integrados a partir de la potencia de la batería. Cubierto por `tests/test_energy.py` y `tests_ha/test_energy_sensors.py`. Son estimaciones y aún no se han comparado con la app.
- **Eliminación de dispositivos que la nube ya no proporciona.** Un dispositivo solo puede eliminarse cuando la nube ya no lo entrega. Cubierto por `tests_ha/test_devices.py`.
- **Mensajes de error traducibles.** Los errores usan claves del bloque exceptions. Cubierto por `tests_ha/test_translations.py`, que comprueba que todos los idiomas tienen las mismas claves.
- **Hallazgos documentados.** Los IDs de entidad que no coinciden con su nombre figuran en el [catálogo de entidades](entity-catalog.es.md). Los códigos de estado de la batería y las mediciones de intervalo están en [FINDINGS.es.md](FINDINGS.es.md), secciones 13 y 14.

## Terminado desde 0.7.0 (en 0.7.1)

- **Verificación de PV1 y PV3 frente a la app.** Una lectura el 2026-12-11 coincidió con la app en cada una (110 frente a 111 W, 125 frente a 126 W). Ambas están activadas por defecto. Cubierto por `tests/test_mapping.py` y `tests_ha/test_integration.py`. Método y límites: [FINDINGS.es.md](FINDINGS.es.md), sección 17.

## Hitos 1.0.1 completados

1. **MQTT TLS y fijación.** La verificación RootCA/hoja/emisor/RSA en vivo en el puerto 8883 está establecida; TCP sin cifrar en 1883 sigue siendo el valor predeterminado compatible.
2. **HEMS y soak en vivo.** El soak HAOS de 12 ciclos con heartbeat/reload se ha superado.
3. **Cobertura de migración y estado obsoleto.** El comportamiento existente de app-key, unique IDs, HEMS, descubrimiento y caídas está cubierto por regresiones.
4. **Gates de CI.** Ruff, tipado estricto, cobertura de cliente de 95 % y HACS/Hassfest en verde.
5. **Preparación de release.** El resultado actual está documentado en la [evaluación de preparación 1.0](1.0_RELEASE_READINESS.md).

## Completado en 1.0.2

1. **Aplicación de TLS verificado en el transporte.** La conexión Paho exige ahora una cadena de certificados del broker firmada por la RootCA EMQ Zendure fijada; la comprobación del nombre de host solo se desactiva tras el preflight separado de host y cadena, y se eliminó el fallback de solo cifrado.
2. **Alineación de documentación y flujo de pruebas.** README, SECURITY, preparación, hoja de ruta, textos de estado y notas de contribución Windows/WSL quedaron sincronizados.

## Próximos pasos

### Prioridad 0 - seguimiento del release

1. Verificar 1.0.2 en una instancia HAOS en vivo (HEMS, reconexión MQTT, TLS verificado, rollback a 1.0.1) y registrar el resultado separado de las pruebas unitarias.
2. Mantener [hacs/default#16528](https://github.com/hacs/default/pull/16528) como única candidatura activa de HACS; la asignación de etiquetas y la revisión del equipo HACS son pasos externos de aprobación.
3. La duplicada [hacs/default#16514](https://github.com/hacs/default/pull/16514) se cerró como sustituida el 2026-12-17; [hacs/default#16528](https://github.com/hacs/default/pull/16528) sigue activa.
4. Verificar que 1.0.2 es visible en HAOS Update/Marketplace tras el merge del catálogo HACS y mantener sincronizado el cuerpo del PR activo.

### Prioridad 1 - cerrar la evidencia 1.0

5. Ejecutar un soak en vivo repetible (reload, caída/reconexión MQTT, 401/reauth, HEMS on/off, valores obsoletos y eliminación/reañadido de dispositivos) con `tools/live_soak.mjs`.
6. Probar migraciones `0.9.x -> 0.10.x -> 0.11.x -> 0.12.x -> 1.0.x`; conservar unique IDs y evitar entidades de pack huérfanas o duplicadas.
7. Completar las comparaciones con la app: dirección de carga/descarga, PV2/PV4 distintos de cero, unidad de temperatura, `todayEnergy`, `outputPower`/`chargePower` en vivo y entrada de red en varios modos.
8. Elevar la cobertura por módulo por encima del 95 % manteniendo paridad WSL/CI.

### Prioridad 2 - Gold/Platinum y madurez del producto

9. Evaluar una implementación MQTT asíncrona como `aiomqtt`; conservar compatibilidad TCP sin cifrar y TLS verificado.
10. Revisar las traducciones alemana, francesa y española con hablantes nativos.
11. Completar la paridad de Authorization-Cloud-Key solo tras verificación en vivo de expiración, revocación, reauth y acceso compartido/invitado.
12. Mantener sincronizados hoja de ruta, preparación, changelogs y README público tras cada release.

## Fuera de alcance

- Escribir en el dispositivo o cambiar ajustes. La integración sigue siendo de solo lectura.
- Control local en la red. Esto pertenece a otro proyecto.
