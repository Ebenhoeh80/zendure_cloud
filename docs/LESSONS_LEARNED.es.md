# Lecciones aprendidas

> Español · English primary: [LESSONS_LEARNED.md](LESSONS_LEARNED.md) · Deutsch: [LESSONS_LEARNED.de.md](LESSONS_LEARNED.de.md) · Français: [LESSONS_LEARNED.fr.md](LESSONS_LEARNED.fr.md)

Estado: 2027-01-01.

## Enseñanzas del proyecto

- No describir un transporte MQTT eliminado como arquitectura actual.
- Separar evidencia live, medida, derivada, hipótesis, verificada y desconocida.
- El descubrimiento con HEMS desactivado necesita recuperación desde el registro de dispositivos HA.
- Aislar errores de detalle por dispositivo y retener valores obsoletos como máximo 120 s.
- Verificar el merge de HACS, el catálogo, la versión instalada y la salud de entidades después de publicar.
- Actualizar README/NEXT_STEPS inmediatamente después de eventos externos.
- No incluir secretos, tokens, identificadores de dispositivo o claves privadas en informes.
- No renombrar claves de entidad: son identificadores únicos.
- Reiniciar totales de energía inválidos con aviso, sin contador falso.

## Resultados verificados

- PR HACS `#16805` fusionado el 2027-01-01.
- `v2.1.0` usa solo polling HTTPS.
- 55/55 entidades estuvieron disponibles más de 14 horas en el readback con HEMS desactivado.
- HEMS: 1200 W, 800 W y 63 A.
- Sin llamada de escritura cloud ni MQTT en el readback con HEMS desactivado.

## Preguntas abiertas

- Comparación independiente de `outputPower`, `chargePower`, PV, batería y red.
- Aceptación de escrituras cloud desconocida; no hay ruta de escritura implementada.
- Paginación de dispositivos compartidos más allá de 50 sistemas no medida.
- Soak HTTPS de 24 horas aún pendiente.
