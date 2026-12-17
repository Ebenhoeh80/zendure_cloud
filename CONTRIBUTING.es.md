# Contribuir

> English primary version: [CONTRIBUTING.md](CONTRIBUTING.md) · Deutsche Fassung: [CONTRIBUTING.de.md](CONTRIBUTING.de.md) · Version française: [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md) · Versión en español: [CONTRIBUTING.es.md](CONTRIBUTING.es.md)

Gracias por querer mejorar esta integración de Home Assistant. Las contribuciones son bienvenidas.

## Antes de empezar

- Para todo lo que vaya más allá de una pequeña corrección, **abre primero un issue**, para acordar la dirección antes de dedicar tiempo al código.
- Lee el [README](README.es.md) y, si te interesa cómo funcionan las publicaciones, [RELEASING.md](RELEASING.es.md).

## Flujo de trabajo de desarrollo

1. Haz un fork del repositorio y crea una rama a partir de `main`.
2. Haz un cambio centrado (un tema por pull request).
3. Ejecuta las comprobaciones antes de hacer push:

   ```bash
   python -m ruff check custom_components tests tests_ha
   python -m ruff format --check custom_components tests tests_ha
   python -m pytest
   ```

   **Entorno de pruebas en Windows:** ejecuta las pruebas de Home Assistant y pytest en **WSL2** con
   un entorno virtual de Python Linux. Los plugins de pytest/Home Assistant importan `fcntl`, un módulo
   POSIX de la biblioteca estándar que no está disponible en el Python nativo de Windows. De lo
   contrario aparece `ModuleNotFoundError: No module named 'fcntl'`.

   ```bash
   cd /mnt/c/Users/<windows-user>/OneDrive/Coding/zendure_cloud
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-test.txt
   python -m pytest
   ```

   No reutilices un `.venv` creado con Python de Windows. WSL y CI deben usar los mismos supuestos de
   Linux; CI es el entorno de referencia para dependencias POSIX.

4. Añade o actualiza pruebas para el comportamiento que cambies, y añade una entrada en la sección de la versión aún no publicada, tanto en `CHANGELOG.md` como en `CHANGELOG.de.md`.
5. Si añades o cambias texto visible para el usuario, actualiza cada archivo de traducción del repositorio.
6. Abre una pull request y describe **qué** ha cambiado, **por qué** y **cómo lo has probado** (incluida la cuenta, el dispositivo o la configuración que hayas usado, sin datos personales).

## Nivel de calidad exigido

- Sigue la [escala de calidad de las integraciones de Home Assistant](https://developers.home-assistant.io/docs/core/integration-quality-scale/).
- No registres nunca contraseñas ni tokens. La clave pública incluida es un dato público intencional del protocolo; no añadas claves privadas, credenciales de cuenta ni identificadores de dispositivo. La entrada de configuración guarda la contraseña por diseño (véase [SECURITY.es.md](SECURITY.es.md)); no añadas más almacenamiento de contraseñas o tokens.
- No incluyas en `manifest.json` dependencias que Home Assistant ya proporciona.

## Contribuciones asistidas por IA

El uso de asistentes de IA está permitido, con estas reglas:

- **Indícalo** en la pull request o en el issue (por ejemplo, «preparado con un asistente de IA»), para que los revisores sepan que deben mirar con atención.
- **Eres responsable** de tu contribución. Lee, entiende y prueba todo lo que envíes; no envíes resultados de IA sin revisar.
- **Prueba con dispositivos reales o con la nube real** cuando el cambio les afecte. No afirmes una prueba que no hayas ejecutado.
- **Ningún secreto ni dato personal** en prompts, registros o ejemplos (contraseñas, tokens, claves privadas, datos de cuenta, números de serie, identificadores de dispositivo). La clave pública incluida no es un secreto.

El mantenedor también trabaja con herramientas de IA. Cada cambio es revisado y probado por una persona antes de publicarse, y las pull requests e issues creados de esa forma llevan una nota.

## Publicaciones y versiones

Los números de versión siguen [Semantic Versioning](https://semver.org/): un cambio incompatible aumenta la versión mayor, una nueva función la versión menor y una corrección la versión de parche. Las versiones beta llevan un sufijo como `0.3.0b3`. Consulta [RELEASING.md](RELEASING.es.md).

## Código de conducta

Sé amable y respetuoso. Consulta el [código de conducta](CODE_OF_CONDUCT.es.md).
