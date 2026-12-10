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

## Siguiente

1. **Verificación del sentido de la batería.** El flujo de carga coincidió una vez con la aplicación (11 W cargando). La carga desde excedente FV o desde la red no se ha comprobado. Una descarga con una carga conocida no se ha comparado con la aplicación. Ambas cosas están pendientes.
2. **Verificación de los canales PV.** En los datos obtenidos, PV1 a PV4 eran 0 (sin sol, diciembre). La asignación de canales no se ha comprobado. Una medición con luz de día frente a la aplicación decidirá si los valores de los canales son reales.
3. **Configuración solo con invitado.** La cuenta de invitado funciona, pero se rechaza una segunda entrada para los mismos dispositivos. Eliminar primero la entrada de la cuenta principal permitiría una configuración solo con invitado. Esto necesita una decisión del propietario de la instalación.

## Fuera de alcance

- Escribir en el dispositivo o cambiar ajustes. La integración sigue siendo de solo lectura.
- Control local en la red. Esto pertenece a otro proyecto.
