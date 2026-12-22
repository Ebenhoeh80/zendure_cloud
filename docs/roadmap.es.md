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

## Próximas prioridades

1. Finalizar `v1.0.2` en la rama TLS/documentación verificada y ejecutar todas las validaciones.
2. Gestionar el PR HACS #16528 y eliminar o documentar el PR duplicado #16514.
3. Añadir pruebas de migración, soak live, HACS/HAOS y mediciones aún no verificadas.
4. Evaluar una implementación MQTT asíncrona para las reglas Platinum.

## Próximas prioridades

1. Finalizar la rama TLS/documentación verificada como `v1.0.2` y ejecutar todas las validaciones.
2. Gestionar el PR HACS #16528 y eliminar o documentar el PR duplicado #16514.
3. Añadir pruebas de migración, soak live, HACS/HAOS y evidencia de mediciones.
4. Evaluar una implementación MQTT asíncrona para las reglas Platinum.

## Siguiente

1. **Verificación del sentido de la batería.** El flujo de carga coincidió una vez con la aplicación (11 W cargando). Se observó una fase natural de carga CA con un enchufe medidor, sin comparación con la app; la carga desde excedente FV sigue sin comprobarse. Una descarga con una carga conocida no se ha comparado con la aplicación. Siguen pendientes más comparaciones.
2. **Verificación de los canales PV.** PV1 y PV3 coincidieron con la app solo en una lectura. PV2 y PV4 coincidieron solo a 0 W (una lectura). Siguen haciendo falta mediciones con luz de día, a valores distintos de cero y frente a la app, para todos los canales; decidirán si los valores son reales.
3. **Configuración solo con invitado.** La cuenta de invitado funciona, pero se rechaza una segunda entrada para los mismos dispositivos. Eliminar primero la entrada de la cuenta principal permitiría una configuración solo con invitado. Esto necesita una decisión del propietario de la instalación.
4. **Unidad de la temperatura de la batería.** Hay tres lecturas (kelvin, fórmula con desfase, división simple entre 10). Una comparación con la app a una temperatura conocida lo decidirá.
5. **Cobertura de pruebas por encima del 95 %.** Varios módulos están por debajo del 95 % (coordinador, criptografía, feed MQTT).
6. **Reglas Platinum.** La dependencia asíncrona (paho-mqtt se ejecuta en su propio hilo) y el tipado estricto aún no están cumplidos.
7. **Revisión de las traducciones por hablantes nativos.** Las traducciones son automáticas y aún no han sido revisadas por hablantes nativos.
8. **Paridad de sustitución mediante Authorization Cloud Key.** El descubrimiento y MQTT están verificados en vivo, pero la paridad HTTP Bearer/detalle se rechaza empíricamente (`code=401`). La paridad compartida/invitado y las reglas de expiración/revocación siguen abiertas. Comparación detallada: [LOGIN_METHOD_COMPARISON.md](LOGIN_METHOD_COMPARISON.md) · comparación entidad por entidad: [ENTITY_LOGIN_COMPARISON.md](ENTITY_LOGIN_COMPARISON.md).

## Fuera de alcance

- Escribir en el dispositivo o cambiar ajustes. La integración sigue siendo de solo lectura.
- Control local en la red. Esto pertenece a otro proyecto.
