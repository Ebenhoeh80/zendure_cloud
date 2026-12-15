# Publicación de Zendure Cloud (solo lectura)

> English primary version: [RELEASING.md](RELEASING.md) · Deutsche Fassung: [RELEASING.de.md](RELEASING.de.md) · Version française: [RELEASING.fr.md](RELEASING.fr.md) · Versión en español: [RELEASING.es.md](RELEASING.es.md)

Cómo se hace una versión, paso a paso, para que el proceso no dependa de la memoria de nadie. Las versiones siguen [Semantic Versioning](https://semver.org/): un cambio incompatible aumenta la versión mayor, una función nueva aumenta la versión menor y una corrección aumenta la versión de parche. Las versiones beta llevan un sufijo como `0.3.0b3`.

## 1. Preparar

1. Comprueba que todo lo previsto para la versión está fusionado en `main` y que la CI está en verde.
2. En `CHANGELOG.md`, `CHANGELOG.de.md`, `CHANGELOG.fr.md` y `CHANGELOG.es.md`, pon a la sección de la nueva versión el encabezado `## [x.y.z] - YYYY-MM-DD` (los corchetes y la fecha son obligatorios: el workflow de publicación busca exactamente este encabezado) y añade por encima una nueva sección vacía `## [Unreleased]`. Las cuatro secciones lingüísticas se convertirán en las notas de versión multilingües.
3. Indica la nueva versión en `custom_components/zendure_cloud/manifest.json` (`"version"`). La etiqueta (tag) debe coincidir exactamente con este valor.

## 2. Comprobar en local

```bash
python -m ruff check custom_components tests tests_ha
python -m ruff format --check custom_components tests tests_ha
python -m pytest
```

Las pruebas de `tests_ha/` usan el entorno de pruebas de Home Assistant, que necesita Linux (véase el README). La CI las ejecuta en Linux con Python 3.14.

## 3. Pull request

Abre un pull request con el registro de cambios y el cambio de versión, espera a las comprobaciones de la CI (workflow `Tests` con los jobs `lint` y `test`, y la validación de HACS) y fusiónalo en `main`.

## 4. Etiqueta (tag)

Crea la etiqueta en el commit de fusión de `main` y súbela:

```bash
git checkout main && git pull
git tag vX.Y.Z
git push origin vX.Y.Z
```

La etiqueta **debe** ser `v` seguida de la versión de `manifest.json`. Si no coinciden, el workflow de publicación falla y no se publica nada.

## 5. Qué hace el workflow

La etiqueta inicia `.github/workflows/release.yml`, que llama al workflow compartido `release-zip.yml` (versión `v1`) de [`Ebenhoeh80/.github`](https://github.com/Ebenhoeh80/.github). Comprueba que la etiqueta coincide con la versión del manifest, construye `zendure_cloud.zip` (los archivos de la integración están en la raíz del ZIP, como lo espera HACS con `zip_release`) y crea o actualiza la versión de GitHub (release) con la sección correspondiente de `CHANGELOG.md` y el ZIP adjunto. Un segundo job lee las secciones de la misma versión de `CHANGELOG.de.md`, `CHANGELOG.fr.md` y `CHANGELOG.es.md` y las añade en bloques `<details>`, de modo que las notas de versión sean multilingües.

**Preversión:** el workflow compartido solo marca una versión como preversión si la etiqueta contiene un guion (por ejemplo `v0.3.0-rc.1`). Las etiquetas beta como `v0.3.0b3` no contienen ninguno. Por eso, después de cada ejecución, comprueba que la versión esté marcada como preversión. Si no lo está, márcala con `gh release edit vX.Y.Z --prerelease`.

## 6. Comprobar la versión

- La página de la versión muestra el texto inglés del registro de cambios, las secciones alemana, francesa y española en bloques `<details>` y el archivo adjunto `zendure_cloud.zip`.
- HACS ofrece la nueva versión. Si tarda, usa *Update information* en el repositorio dentro de HACS.

## 7. Actualizar y comprobar un sistema en funcionamiento

Haz primero una copia de seguridad de Home Assistant. Después, actualiza a través de HACS y reinicia Home Assistant. Comprueba que las entidades están disponibles y que la descarga de diagnósticos muestra la nueva versión. En nuestras pruebas, el inicio de sesión cerró la sesión de la aplicación Zendure; vuelve a iniciar sesión en ella después (véase el README).

## 8. Después de la publicación

- **Revisa el README en cada versión** (`README.md`, `README.de.md`, `README.fr.md` y `README.es.md`) y adáptalo si hace falta:
  - Describe la versión: funciones, límites, dispositivos compatibles, indicaciones de versión y pasos de configuración.
  - El inglés es el texto principal. El alemán, el francés y el español están completos y son equivalentes: mismas secciones, misma numeración de los encabezados `##`, mismas advertencias.
  - Sin identificadores internos, rutas personales, nombres de cuenta ni secretos. Los valores no confirmados se marcan como no verificados.
  - Cada enlace funciona. Cada afirmación sobre tiempos o límites se puede rastrear hasta el código o una prueba.
- Después, revisa `info.md`, las traducciones y `docs/` frente a la versión.
