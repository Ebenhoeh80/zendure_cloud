[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

# Zendure Cloud (solo lectura) — Home Assistant

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/default)
[![GitHub Release](https://img.shields.io/github/v/release/Ebenhoeh80/zendure_cloud?style=for-the-badge&color=blue)](https://github.com/Ebenhoeh80/zendure_cloud/releases)
[![Tests](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml/badge.svg)](https://github.com/Ebenhoeh80/zendure_cloud/actions/workflows/tests.yml)
[![Licencia: Apache-2.0](https://img.shields.io/badge/Licencia-Apache%202.0-green.svg?style=for-the-badge)](LICENSE)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.10+-41BDF5.svg?logo=home-assistant&logoColor=white)](https://www.home-assistant.io)

Una integración de Home Assistant solo de lectura que lleva las **mediciones de la nube de Zendure** a paneles, historial y automatizaciones.
Usa consultas a la nube y valores MQTT en vivo — ningún protocolo local ni control de dispositivos.

**Estado de release:** `1.0.3` es el candidato estable publicado de solo lectura. El estado actual está documentado en [el estado de release 1.0.2](docs/RELEASE_STATUS_1_0_2.md); la evidencia datada de 1.0.1 permanece en [la evaluación de preparación 1.0](docs/1.0_RELEASE_READINESS.md).

**Estable de solo lectura.** La interfaz de la nube no está documentada oficialmente. La versión 1.0.2 está declarada en [`manifest.json`](custom_components/zendure_cloud/manifest.json); el dominio es `zendure_cloud`. Licencia: Apache License 2.0. No está afiliada a Zendure.

---

## Inicio rápido

1. Abre Zendure Cloud desde el [enlace directo de HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration) o busca **Zendure Cloud (read-only)** en el Marketplace de HACS. Hasta que termine la revisión del catálogo predeterminado, añade `Ebenhoeh80/zendure_cloud` como repositorio personalizado de la categoría **Integración**.
2. Instala **Zendure Cloud (solo lectura)** y reinicia Home Assistant.
3. Abre **Ajustes > Dispositivos y servicios**, selecciona **Añadir integración** y busca `Zendure Cloud (read-only)`.
4. Introduce la cuenta y la contraseña de Zendure. La integración es solo de lectura: no envía comandos ni publica mensajes MQTT.

> **Antes de configurar:** la contraseña de la cuenta se almacena localmente en la entrada de configuración de Home Assistant. La integración consulta la nube y además usa una conexión MQTT para valores en vivo. Ningún valor sirve para facturación o decisiones sobre el equipo sin calibración y comprobación independiente.

## Funciones

- **Nube solo de lectura** — sin cambios de ajustes ni comandos a dispositivos.
- **Consulta de la nube más valores MQTT en vivo** — cada 60 segundos por defecto, con actualizaciones MQTT entre consultas si el broker está disponible.
- **Lecturas por pack de batería** — SOC, potencia, corriente, estado y estado de calefacción para cada pack informado (packs 1–8); no se muestran números de serie.
- **Estado HEMS** — un sensor binario por SolarFlow indica un latido MQTT `properties/energy` recibido durante los últimos 60 segundos.
- **Dispositivos propios y compartidos** — cuenta principal y acceso de invitado o familiar.
- **Estado de evidencia** — cada sensor expone `evidence_status`: `verified`, `derived` o `hypothesis`.
- **Hipótesis desactivadas por defecto** — los campos no confirmados se crean, pero quedan desactivados.
- **Diagnósticos y reconfiguración** — reparación de acceso, intervalo de consulta, cuenta y diagnósticos ocultando datos sensibles.

## Dispositivos compatibles

| Dispositivo | Tipo de producto | Estado |
|---|---:|---|
| Smart Meter D0 | 25 | Compatible |
| SolarFlow 800 Pro2 | 22 | Compatible |
| Otros dispositivos Zendure | — | No compatible |

Véase [docs/entity-catalog.es.md](docs/entity-catalog.es.md) para las correspondencias campo-entidad y el estado de evidencia.

## Funciones compatibles

- Leer entidades de potencia, energía, batería y FV.
- Seguir los valores en vivo del Smart Meter y los valores MQTT del SolarFlow.
- Usar entidades en paneles, historial, panel de energía y automatizaciones solo de lectura.
- Configurar el intervalo de consulta y reconfigurar las credenciales de la cuenta.

No se admite protocolo local, escritura en la nube, publicación MQTT ni control de dispositivos.

## Actualización de datos / consulta

- **Consulta:** cada 60 segundos por defecto; ajustable de 10 a 300 segundos.
- **MQTT:** los valores en vivo se usan durante 120 segundos después de llegar; después vuelve el valor consultado o el estado no disponible, según la entidad.
- Un intervalo más corto aumenta la carga de solicitudes a la nube.

## Casos de uso

- Supervisar el estado de carga y las potencias de batería/FV del SolarFlow.
- Seguir la potencia y la energía del Smart Meter a lo largo del tiempo.
- Avisar ante batería baja o cambios inusuales.
- Usar mediciones compatibles y solo de lectura en paneles y el panel de energía.

## Notas conocidas y límites

- Las interfaces de Zendure no están documentadas y pueden cambiar.
- Los valores no están calibrados y no deben usarse para facturación.
- No se usa acceso local a los dispositivos.
- Las sesiones de la app y el uso compartido pueden afectar al inicio de sesión; véase **Cuentas y app de Zendure**.
- Cuando **Añadir a HEMS** está desactivado en la app de Zendure, las listas de cuenta o de sistema pueden omitir temporalmente el SolarFlow. Las entradas existentes del registro de Home Assistant se conservan y el endpoint de detalle solo de lectura se consulta directamente.
- El comportamiento MQTT se describe en **Seguridad y privacidad**.

---

## Requisitos

- Una cuenta de Zendure: la cuenta principal que es propietaria del sistema, o una cuenta de invitado con la que se comparte el sistema.
- La clave RSA pública del protocolo de la app de Android de Zendure está integrada y es visible en el código fuente y el ZIP publicado. No es una credencial de cuenta. Procede del protocolo de la app versión 7.2.0; las variantes de otras plataformas o regiones no se han verificado por separado. Una rotación o cambio del protocolo del servidor requiere actualizar la integración.
- Home Assistant 2026.10.0 o posterior, tal como se declara en [`hacs.json`](hacs.json).

## Instalación

### HACS (Marketplace)

[Abre Zendure Cloud en HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=Ebenhoeh80&repository=zendure_cloud&category=integration), instala **Zendure Cloud (read-only)** y reinicia Home Assistant.

Hasta que el repositorio figure en el catálogo predeterminado de HACS/Marketplace:

1. En HACS, abre el menú, elige **Repositorios personalizados** y añade `Ebenhoeh80/zendure_cloud` con la categoría **Integración**.
2. Instala **Zendure Cloud (read-only)** y reinicia Home Assistant.

### Manual

1. Copia `custom_components/zendure_cloud/` en la carpeta `custom_components` de tu configuración de Home Assistant.
2. Reinicia Home Assistant.

## Configuración

1. Ve a **Ajustes, Dispositivos y servicios**, selecciona **Añadir integración** y busca "Zendure Cloud (read-only)".
2. Introduce la cuenta y la contraseña; no se muestra ningún campo de clave de la app.
3. Antes de guardar, la integración comprueba el inicio de sesión con la clave incluida y la lista de dispositivos.

**Cuenta de invitado.** El sistema debe estar compartido con la cuenta de invitado. La cuenta de invitado ve entonces los mismos dispositivos que la cuenta principal.

**Una entrada por conjunto de dispositivos.** Una segunda entrada para los mismos dispositivos se rechaza con un mensaje. Usa la entrada existente o elimínala primero.

**Cambiar las credenciales de inicio de sesión.** Ajustes, Dispositivos y servicios, Zendure Cloud, los tres puntos, **Reconfigurar**. Se usa la misma clave pública incluida; solo se pueden cambiar la cuenta y la contraseña.

**Volver a iniciar sesión.** Si la nube rechaza la contraseña guardada, Home Assistant crea la reparación "Zendure sign-in required" y vuelve a pedir la contraseña. Abre la reparación e inicia sesión de nuevo. La reparación desaparece tras un inicio de sesión correcto.

## Intervalo de consulta

La integración consulta la nube de Zendure con un intervalo fijo. Para cambiarlo, abre **Ajustes > Dispositivos y servicios > Zendure Cloud (read-only) > Configurar** y ajusta el campo **Intervalo de consulta**.

- **Predeterminado:** 60 segundos. **Rango:** de 10 a 300 segundos.
- **Carga para la nube.** Un intervalo más corto envía más solicitudes a la nube de Zendure. Usa el valor predeterminado, salvo que necesites actualizaciones más rápidas.

## Cuentas y la app de Zendure

Lee esto antes de configurar la integración. Explica qué ocurre con la app de Zendure en tu teléfono.

### Lo que observamos

- **Un inicio de sesión a la vez.** En nuestras pruebas, iniciar sesión en una cuenta de Zendure con la integración **cerró la sesión de la app de Zendure** en el teléfono que usaba la misma cuenta. Después tienes que volver a iniciar sesión en la app.
- **Por qué importa.** La integración inicia sesión una vez al arrancar y vuelve a hacerlo solo cuando la nube deja de aceptar la sesión, por ejemplo tras un cambio de contraseña. Todas las demás actualizaciones usan la misma sesión. Por eso el cierre de sesión de la app ocurre al configurar y en cada nuevo inicio de sesión, no cada minuto.
- **No comprobado por este proyecto:** si Zendure permite una sola sesión por cuenta en todos los casos. Solo informamos de lo que observamos.

### Opción 1: usar tu cuenta principal

Es la configuración más sencilla. Introduce la cuenta principal en la integración.

- La integración ve tu sistema y todos sus dispositivos.
- Cada vez que la integración inicia sesión, la app de Zendure de tu teléfono se cierra. Después, vuelve a iniciar sesión en la app.

Usa esta opción si no te importa volver a iniciar sesión en la app de vez en cuando.

### Opción 2: una segunda cuenta con acceso compartido (idea recomendada)

La idea: la integración usa una **segunda cuenta de Zendure**, y tu cuenta principal comparte el sistema con ella. Sigues usando la app con tu cuenta principal, y la integración usa la segunda cuenta.

Pasos (los nombres exactos de los menús dependen de la versión de la app, así que busca "share" o "family" en la app):

1. **Crea una segunda cuenta.** Usa una segunda dirección de correo electrónico. Un alias de tu propia dirección (por ejemplo `you+zendure@example.com`) suele funcionar, si tu proveedor de correo lo admite.
2. **Comparte el sistema.** En la app de Zendure, con la sesión iniciada con tu cuenta **principal**, abre el sistema y compártelo con la segunda cuenta. La app puede llamarlo acceso familiar o acceso de invitado.
3. **Comprueba el uso compartido.** Inicia sesión una vez en la app de Zendure con la segunda cuenta y comprueba que muestra los mismos dispositivos. Después puedes cerrar la sesión de la app con la segunda cuenta.
4. **Añade la integración con la segunda cuenta.** Introduce solo la segunda cuenta y su contraseña; la clave pública incluida se usa automáticamente.

Lo que esto te aporta:

- Tu cuenta principal sigue con la sesión iniciada en tu teléfono. La integración no inicia sesión en la cuenta principal.
- La segunda cuenta solo la usa Home Assistant. Si la integración inicia sesión en ella, solo se ve afectada la sesión de app de la segunda cuenta.
- La integración solo lee datos. Nunca cambia tu sistema.

Cosas que debes saber antes de confiar en esto:

- **Aún no verificado en un teléfono:** si tu app principal sigue con la sesión iniciada mientras la integración usa la segunda cuenta. Pruébalo una vez tras la configuración e infórmanos del resultado en un issue si es diferente.
- **El acceso se concede a la segunda cuenta.** Cualquiera que tenga la contraseña de la segunda cuenta puede ver el sistema compartido. Usa una contraseña fuerte y única para ella.
- **Puedes revocar el uso compartido en cualquier momento** en la app de Zendure. La integración entonces pierde el acceso a los dispositivos.
- **El uso compartido lo configura el propietario.** La segunda cuenta no puede compartir el sistema consigo misma.

Si compartir no es posible para tu sistema o tu versión de la app, usa la opción 1.

### Resumen

| Configuración | App en el teléfono | Qué haces |
| :--- | :--- | :--- |
| Cuenta principal | Sesión cerrada cuando la integración inicia sesión | Vuelve a iniciar sesión en la app tras la configuración y tras cada nuevo inicio de sesión |
| Segunda cuenta con acceso compartido | La cuenta principal sigue con la sesión iniciada (por comprobar) | Configura el uso compartido una vez y luego usa la integración con la segunda cuenta |

## Entidades

Los nombres de las entidades provienen de las traducciones de la integración. La lista completa está en [docs/entity-catalog.md](docs/entity-catalog.es.md).

| Grupo | Ejemplos | Estado | Activada por defecto |
|---|---|---|---|
| Smart Meter D0 | Potencia total, potencia por fase (1 a 3), energía total, exportación total, energía hoy, exportación hoy | `derived` | sí |
| Batería SolarFlow | Estado de carga, estado de carga mínimo y objetivo, tensión de la batería, tensiones de celda, potencia de carga y descarga, totales de energía de carga y descarga (calculados), firmware | `verified`, `derived` | sí |
| Salida y límites de SolarFlow | Potencia de entrada CA, límite de salida, potencia máxima del inversor, número de entradas PV | `derived` | sí |
| SolarFlow, verificado o derivado | Salida a la casa (`verified`), toma fuera de red (`derived`, comparación de potencia pendiente), potencia FV total, entradas PV 1 y 3 (`verified`), entradas PV 2 y 4 (`derived`, solo 0 W) | `verified`, `derived` | sí |
| SolarFlow, total de energía FV | Total de energía FV (calculado): suma de las cuatro entradas FV | `derived` | sí |
| SolarFlow, no verificado | Potencia de la batería (suma), salida AC y DC, tiempo de salida restante, energía del día (Wh), códigos de estado | `hypothesis` | no |
| Estado HEMS de SolarFlow | Sensor binario `sf_hems_active` por SolarFlow; on significa que llegó un latido MQTT `properties/energy` reciente en los últimos 60 segundos | `derived` | sí |
| Valores en vivo por MQTT | Los valores del Smart Meter actualizan las entidades existentes. La potencia de salida y la potencia de carga del SolarFlow son dos entidades nuevas. | `derived` (Smart Meter); `hypothesis` (SolarFlow) | sí (Smart Meter); no (SolarFlow) |

La potencia FV total (`solarInputPower`, `sf_pv_power_w`) está verificada mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: la app mostró 266 W y la entidad directa de Home Assistant 270 W (recorder a las 09:15:10). Está activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste. Esto no verifica la energía FV calculada ni resuelve la anterior discrepancia de 11 W con los canales.

La salida a la casa (`outputHomePower`, `sf_home_power_w`) está verificada mediante una comparación aproximadamente simultánea el 2026-12-11 hacia las 09:15: app 202 W, entidad directa de Home Assistant 203 W. No es el consumo total ni solo la potencia de la batería y no confirma el sentido de consumo o inyección de la red.

La entrada CA de SolarFlow (`gridInputPower`, `sf_grid_input_w`) es `derived` (derivada) de una fase natural de carga el 2026-12-11 hacia las 16:38:20: 1000 W frente a unos 999,7 W de un enchufe medidor. Sin comparación con la app ni validación de otros modos; el enchufe muestra valores positivos en ambos sentidos. No es la inyección a la red ni el consumo total de la vivienda desde la red. Activada por defecto en instalaciones nuevas; las entradas existentes del registro conservan su ajuste.

Las dos entidades MQTT del SolarFlow aparecen tras el primer mensaje en vivo. Véase [Fuentes de datos y actualidad](#fuentes-de-datos-y-actualidad).

## Panel de energía

La integración proporciona dos totales de batería calculados para el panel de energía de Home Assistant:

- **Batería cargada total (calculada):** energía que entró en la batería.
- **Batería descargada total (calculada):** energía que salió de la batería.

Añádelos en la sección de batería del panel de energía: el total cargado como energía que entra en la batería, el total descargado como energía que sale de ella.

- Los valores están **calculados** a partir de la potencia de la batería. Son estimaciones, no lecturas de contador. Compáralos con la app de Zendure antes de confiar en ellos.
- El total de energía FV (calculado) es la suma de las cuatro entradas FV y se integra de la misma forma. Es `derived` y viene activado por defecto en las instalaciones nuevas. En el panel de energía puede usarse como fuente solar; selecciónalo por su nombre visible, no por su ID de entidad. En las instalaciones existentes, la entidad conserva su estado de activación actual. El valor es una estimación; todavía no se compara con los totales diarios de la app.
- **Instalaciones existentes:** los sensores auxiliares que hayas creado para los totales de la batería ya no hacen falta. Comprueba primero los sensores nuevos frente a la app y luego elimina los auxiliares si ya no los usas.
- **Fuentes de red del Smart Meter D0:** usa `meter_energy_today_kwh` para el consumo de red y `meter_export_today_kwh` para la exportación en vistas periódicas del panel de energía. Selecciónalas por su nombre traducido; una instalación existente puede usar otro namespace de entidad.

| Entidad | Significado | Uso en el panel de energía |
|---|---|---|
| `meter_energy_today_kwh` | Energía tomada de la red hoy | Vista del consumo diario de red |
| `meter_export_today_kwh` | Energía exportada a la red hoy | Vista de la exportación diaria |
| `meter_energy_total_kwh` | Contador acumulado de consumo desde la red | Diagnóstico e historial; no es un valor de periodo |
| `meter_export_total_kwh` | Contador acumulado de exportación | Diagnóstico e historial; no es un valor de periodo |

Un valor como `19859 kWh` es un contador acumulado, equivalente a `19,859 MWh` desde la base del contador. No es consumo diario ni anual. No uses los contadores acumulados como fuente periódica. Los dos valores diarios usan `TOTAL` con un `last_reset` a medianoche UTC (01:00 CET / 02:00 CEST), para que el reinicio de la 1 h se trate como reset y no como energía negativa. La exportación de hoy todavía debe confirmarse con la app de Zendure; las estadísticas negativas antiguas no se reescriben retroactivamente.

## Estado de la evidencia

Las afirmaciones públicas usan esta nomenclatura:

- **verified** — comportamiento comprobado varias veces o de forma independiente;
- **measured** — medición en directo con fecha, fuente o entorno de prueba;
- **derived** — calculado o inferido a partir de valores observados;
- **hypothesis** — plausible, pero no confirmado;
- **unknown** — sin evidencia; no supone garantía de implementación ni de soporte.

La evidencia en directo, unitaria, simulada y de hardware se mantiene separada. Los ejemplos y comparaciones abiertas se conservan en el [catálogo de entidades](docs/entity-catalog.es.md) y en los [hallazgos](docs/FINDINGS.es.md). Una comparación con la aplicación no convierte automáticamente en resultados verificados toda una gama de productos ni todos los modos de funcionamiento.

## Fuentes de datos y actualidad

- **Consulta de la nube.** Con el intervalo de consulta (60 segundos por defecto, véase la sección Intervalo de consulta), con una sesión por cuenta. Un nuevo inicio de sesión solo ocurre cuando la nube rechaza la sesión.
- **Valores en vivo por MQTT.** Tras el inicio de sesión, la integración se conecta al broker MQTT de la nube, si la respuesta de inicio de sesión contiene los datos del broker. Se suscribe a los mensajes del Smart Meter y del SolarFlow. Solo se suscribe y nunca publica.
- Los valores en vivo actualizan las entidades entre dos consultas. Un valor en vivo de más de 120 segundos ya no se usa. Las entidades que también provienen de la consulta muestran entonces de nuevo el valor consultado. Las dos entidades MQTT del SolarFlow no tienen valor consultado y muestran "unavailable" en su lugar. Si la solicitud de detalle de la nube de un dispositivo falla, sus últimos valores se mantienen como máximo 120 segundos y luego sus entidades muestran "unavailable".

- Sin datos del broker en la respuesta de inicio de sesión, o si el broker rechaza la conexión, solo funciona la consulta. La conexión MQTT se restablece automáticamente, con esperas de hasta 5 minutos.
- La configuración está limitada a 65 segundos en total. Cada solicitud a la nube está limitada a 30 segundos.

## Seguridad y privacidad

- **Almacenada en texto plano.** La contraseña de la cuenta se guarda en texto plano en la entrada de configuración de Home Assistant. El almacenamiento es local, pero no está cifrado. Cualquiera con acceso a tu configuración de Home Assistant o a una copia de seguridad puede leerla. La clave pública de la app está en el código fuente y no es una credencial de cuenta; la migración de entradas de versión 1 elimina la copia si coincide con la clave incluida. Las claves antiguas personalizadas que sean distintas se conservan por compatibilidad.
- **MQTT configurable.** TCP sin cifrar en el puerto 1883 sigue siendo el modo de compatibilidad. El TLS del puerto 8883 es opcional y valida la lista autorizada de hosts MQTT de Zendure, la RootCA EMQ fijada, la validez hoja/emisor y las firmas RSA. El broker en vivo usa una RootCA privada sin SAN DNS público; por eso la comprobación pública del nombre de host se desactiva después del preflight separado de host y cadena. La conexión Paho sigue exigiendo una cadena de certificado firmada por la RootCA fijada. Las credenciales del broker y el token de sesión no se escriben en los registros ni se exportan en los diagnósticos.
- **Registros.** La integración no escribe la contraseña ni los tokens en el registro de Home Assistant.
- **Diagnósticos.** La descarga de diagnósticos oculta la cuenta, la contraseña, la clave de la app, y el identificador y el título de la entrada. Los dispositivos aparecen solo como `device_1`, `device_2` y así sucesivamente, sin ID ni nombres de dispositivo.
- **Sin comandos, nada publicado.** La integración solo envía solicitudes de lectura a la nube. No publica nada en el broker MQTT.

## Limitaciones y riesgos

- **Interfaces no documentadas.** Zendure no documenta las interfaces de la nube. Pueden cambiar sin previo aviso. Entonces la integración deja de funcionar.
- **Firma de solicitudes de la app.** La firma de las solicitudes proviene de la app de Zendure. Un cambio en el lado del servidor rompe la integración.
- **Una sesión por cuenta.** En nuestras pruebas, iniciar sesión aquí cerró la sesión de la app de Zendure en tu smartphone. Vuelve a iniciar sesión allí después.
- **Condiciones de uso.** El proyecto no comprueba si las condiciones de uso de Zendure permiten el acceso automatizado. Tú decides si usar la integración.
- **Sin acceso local.** La integración solo se comunica con la nube de Zendure. No llega a los dispositivos de tu red.
- **No calibrados.** Los valores no están calibrados. No los uses para facturación.
- **Sin confirmar:**
  - la dirección de los flujos de la batería. El flujo de carga coincidió una vez con la app (11 W durante la carga). No se ha comprobado la carga desde el excedente FV; se observó una fase natural de carga CA sin comparación con la app. El flujo de descarga se deriva de fuentes externas y de un evento medido, y no se ha comparado con la app,
  - la potencia de la batería (suma, positiva = carga) y los valores en vivo de salida y carga, que siguen siendo hipótesis,
  - la energía del día en Wh: el balance diario de la app no se pudo reproducir,
  - la asignación de los canales FV,
  - el reinicio diario de los contadores diarios del Smart Meter,
  - las unidades de campos individuales,
  - el significado de los códigos de estado (`packState`, `gridState`, `faultLevel`).

## Ejemplos

Una notificación cuando la batería se mantiene por debajo del 20 % durante cinco minutos. La automatización solo envía un mensaje. No actúa sobre ningún dispositivo.

```yaml
alias: Batería SolarFlow baja
description: Notificación cuando el estado de carga de la batería se mantiene por debajo del 20 % durante más de cinco minutos. La automatización solo envía un mensaje.
triggers:
  - trigger: numeric_state
    entity_id: sensor.solarflow_800_pro2_akku_ladestand
    below: 20
    for: "00:05:00"
actions:
  - action: notify.mobile_app_tu_movil  # sustituir por tu servicio de notificación
    data:
      message: "La batería del SolarFlow está por debajo del 20 %."
```

El ID de la entidad depende del nombre de tu dispositivo y del idioma de Home Assistant. Compruébalo en Ajustes > Dispositivos y servicios > Entidades antes de usar este ejemplo.

## Desinstalación

1. Ve a **Ajustes > Dispositivos y servicios**, abre **Zendure Cloud (read-only)**, abre el menú de tres puntos y elige **Eliminar**.
2. Opcional: en HACS, abre la integración, usa el menú de tres puntos y elimínala. Si la instalaste manualmente, borra la carpeta `custom_components/zendure_cloud/` de tu configuración de Home Assistant.
3. Reinicia Home Assistant.

- Eliminar la entrada retira el acceso de la integración a la nube de Zendure. La app de Zendure y tu sistema no cambian, porque la integración solo lee datos.
- Tras eliminarla, las entidades de esta integración ya no aparecen en el registro de entidades.

## Solución de problemas

| Lo que ves | Qué hacer |
|---|---|
| "These devices are already set up through another entry." | Usa esa entrada, o elimínala primero. |
| Reparación "Zendure sign-in required" | Abre la reparación e inicia sesión de nuevo. La reparación desaparece tras un inicio de sesión correcto. |
| "The Zendure cloud did not answer in time." | Comprueba que tu host de Home Assistant tiene acceso a Internet y puede resolver `app.zendure.tech`. Luego inténtalo de nuevo. |
| "Sign-in was rejected. Check the account and the password." | Usa la misma cuenta y contraseña que en la app de Zendure. |
| «La clave pública de Zendure incluida no es válida.» | Actualiza la integración. Si el error persiste, informa del problema con diagnósticos redactados. |
| "No devices were found for this account." | Comprueba que los dispositivos están asignados a la cuenta en la app de Zendure. Una cuenta de invitado necesita que el sistema se comparta con ella. |
| "This login belongs to a different Zendure account than the one set up." | Usa la cuenta original, o elimina esta entrada y configura la otra cuenta. |
| Las entidades muestran "unavailable" | Descarga los diagnósticos (menú de la entrada, Descargar diagnósticos). Muestran los últimos valores y el estado de cada uno, sin credenciales. |

## Documentación

Empieza por el [índice de documentación](docs/README.md) y continúa con:

- [Notas de ingeniería](docs/ENGINEERING.es.md): arquitectura, modos de fallo y comprobaciones de calidad.
- [Notas de la API](docs/API.es.md): las interfaces de la nube que lee la integración, solo lectura.
- [Hallazgos](docs/FINDINGS.es.md): qué campos de la nube están verificados, derivados o abiertos, con la evidencia de cada uno.
- [Catálogo de entidades](docs/entity-catalog.es.md): qué campo de la nube se convierte en qué entidad, y por qué otros no.
- [Publicar una versión](RELEASING.es.md): pasos para publicar una versión.
- [Próximos pasos](docs/NEXT_STEPS.md): trabajo priorizado y aprobaciones de escritura pública.
- [Próximos pasos](docs/NEXT_STEPS.md): trabajo priorizado y aprobaciones de escritura pública.
- [Hoja de ruta](docs/roadmap.es.md): trabajo previsto.

## Desarrollo

```
pip install -r requirements-test.txt
python -m pytest
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
```

- Las pruebas en `tests/` se ejecutan sin Home Assistant.
- Las pruebas en `tests_ha/` usan el arnés de pruebas de Home Assistant, que requiere Linux (usa `fcntl`).
- Los cambios se listan en [CHANGELOG.md](CHANGELOG.es.md). Los pasos de publicación están en [RELEASING.md](RELEASING.es.md). El trabajo previsto está en [docs/roadmap.md](docs/roadmap.es.md).

## Contribuciones, seguridad y soporte

- Contribuciones: [CONTRIBUTING.md](CONTRIBUTING.es.md)
- Problemas de seguridad: repórtalos de forma confidencial, véase [SECURITY.md](SECURITY.es.md)
- Soporte: [SUPPORT.md](SUPPORT.es.md)
- Código de conducta: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.es.md)

## Licencia

Apache License 2.0. Véase [LICENSE](LICENSE).

## Aviso legal y marcas

- Este proyecto es una integración independiente y no oficial. No está afiliado a Zendure, ni respaldado ni apoyado por Zendure.
- "Zendure" y los nombres de productos son marcas de sus titulares. Se usan solo para describir la compatibilidad.
- El software se proporciona "tal cual", sin garantía. Úsalo bajo tu propia responsabilidad. La Apache License 2.0 excluye la garantía y la responsabilidad en la medida que permita la ley. La responsabilidad por dolo, negligencia grave y lesiones personales no puede excluirse en todas las jurisdicciones.
