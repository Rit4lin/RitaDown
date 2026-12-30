# Changelog

Todos los cambios relevantes de RitaDown se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el proyecto usa [versionado semántico](https://semver.org/lang/es/).

## [1.4.2] - 2026-12-30

### Corregido

- El análisis acepta respuestas de metadatos de gran tamaño, como las que devuelve YouTube, sin bloquearse por el límite de longitud de línea.
- Evitado un error interno si un proceso termina mientras se cancela tras agotar el tiempo de espera.

## [1.4.0] - 2026-11-29

### Añadido

- Recorte opcional por tiempo de inicio y final para vídeo y audio.

### Corregido

- La caducidad de un trabajo comienza al terminar, y la limpieza no elimina archivos de trabajos activos o disponibles.
- La salida de audio original extrae solo el audio también cuando la plataforma entrega una pista combinada de vídeo y audio.
- El monitor distingue posibles bloqueos, restricciones y enlaces inaccesibles; utiliza una nueva referencia para YouTube.

### Cambiado

- Actualizado `yt-dlp` a 2026.11.23. La CI exige incrementar `VERSION` cuando cambian dependencias de producción para que se publique una imagen nueva.
- Añadidas pruebas del ciclo de vida de trabajos, la API, el monitor y la versión de publicación.

## [1.2.1] - 2026-09-09

### Corregido

- Las publicaciones de X/Twitter con un único vídeo ya no se clasifican erróneamente como listas, carruseles o publicaciones multivídeo (`RDL-2102`) cuando `yt-dlp` devuelve metadatos con estructura `playlist`/`entries`.
- Se conservan metadatos útiles del contenedor al desenvolver una única entrada multimedia y se mantiene el rechazo de publicaciones con dos o más entradas reales.
- Añadida cobertura de regresión para vídeos directos, contenedores de una sola entrada, múltiples entradas y metadatos inválidos.

## [1.2.0] - 2026-09-03

### Añadido

- Compatibilidad explícita con Reddit, Vimeo, Dailymotion, Pinterest, Bluesky y Twitch.
- Nuevas salidas de audio M4A, Opus y audio original sin recodificación.
- Descarga de subtítulos SRT y posibilidad de incrustar subtítulos en MP4 en español, idioma original o automáticos.
- Cola interna de descargas para varios usuarios, con posición de espera y hasta 8 trabajos pendientes por defecto.
- Progreso en tiempo real con porcentaje de `yt-dlp`, velocidad, ETA y progreso de FFmpeg cuando se conoce la duración.
- Monitor diario de plataformas mediante GitHub Actions, con incidencia automática cuando falla alguna plataforma.

### Cambiado

- La API de descarga de la interfaz usa trabajos asíncronos (`/api/jobs`) y entrega el archivo cuando el procesamiento termina.
- Las consultas de estado de trabajos no consumen el límite de peticiones destinado a operaciones POST.
- La documentación refleja los formatos, plataformas y ajustes nuevos.

## [1.1.2] - 2026-09-03

### Corregido

- Fijado `curl-cffi` en `0.16.0` como solución temporal al bloqueo actual de TikTok provocado por objetivos de impersonación más recientes.
- Los errores de la API muestran códigos públicos estables (`RDL-xxxx`) sin exponer `stderr`, rutas internas ni detalles sensibles.
- Los fallos internos incluyen una referencia corta que también queda registrada en los logs del contenedor.

### Cambiado

- Simplificada la interfaz eliminando avisos, notas y textos redundantes.
- Reducidos los mensajes de estado a indicaciones breves durante análisis, conversión y descarga.

## [1.1.1] - 2026-09-03

### Corregido

- Añadido soporte de impersonación de navegador de `yt-dlp` mediante `curl_cffi` para mejorar la compatibilidad con plataformas que aplican fingerprinting TLS y medidas anti-bot.
- Los errores técnicos de `yt-dlp` y FFmpeg quedan registrados en los logs del contenedor sin exponerlos en la interfaz web.

### Mantenimiento

- `yt-dlp` queda fijado a una versión concreta para que las actualizaciones sean reproducibles y puedan gestionarse mediante Dependabot.
- Añadido Dependabot para comprobar diariamente nuevas versiones de `yt-dlp`.
- CI valida también que la imagen Docker se pueda construir correctamente.

## [1.1.0] - 2026-08-29

### Añadido

- Compatibilidad con enlaces públicos de TikTok, incluidos `vm.tiktok.com` y `vt.tiktok.com`.

## [1.0.0] - 2026-08-29

### Añadido

- Descarga de publicaciones públicas de Instagram, YouTube, Facebook y X/Twitter.
- Salida en MP4 o MP3, con selección de calidad y códec H.264/H.265.
- Conversión opcional acelerada por NVIDIA NVENC con respaldo automático por CPU.
- Contenedor Docker sin usuario root y con límites de recursos.
- Compose de despliegue genérico y anulación opcional para GPU NVIDIA.
