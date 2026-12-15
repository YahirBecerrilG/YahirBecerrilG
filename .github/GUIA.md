# Perfil de Yahir Becerril

## Instalación

1. Extrae el ZIP y copia su contenido en la raíz de `YahirBecerrilG/YahirBecerrilG`. El archivo `README.md`, los dos SVG y las carpetas `assets` y `.github` deben quedar al mismo nivel. Incluye la carpeta oculta `.github`.
2. Guarda los cambios en la rama principal. Las imágenes incluidas se ven desde el primer commit.
3. En GitHub, abre **Actions → Actualizar perfil → Run workflow** si quieres actualizar los datos en ese momento. La programación diaria está en `.github/workflows/perfil.yml`.

## Actualizaciones

El flujo intenta actualizar las tarjetas a las 07:23 UTC (01:23 en Ciudad de México). Usa el token temporal de GitHub Actions y necesita permiso de escritura en el repositorio para guardar los SVG. Si la rama no admite cambios automáticos, puedes ejecutar `python .github/scripts/perfil.py` desde la raíz con Python 3.11 o posterior y guardar los SVG manualmente.

Si una consulta de métricas falla, se mantienen las últimas tarjetas guardadas. Si falla la cita, solo se conserva la cita anterior. El contador de visitas de [Komarev](https://github.com/antonkomarev/github-profile-views-counter) es la única imagen que el README solicita a un servicio externo al abrirse.

## Cómo se calculan los datos

- La gráfica suma las contribuciones públicas que aparecen en el calendario de GitHub durante los últimos 365 días. Incluye otras actividades además de los commits. Las rachas cuentan días consecutivos con actividad desde que se creó la cuenta. El día actual tiene margen hasta la medianoche de Ciudad de México.
- La búsqueda de GitHub cuenta los commits públicos indexados por autor, las solicitudes de cambios y los issues. Los resultados pueden diferir de los que ofrecen otras tarjetas.
- El recuento de repositorios, estrellas y lenguajes excluye los forks. Los porcentajes representan bytes de código, con un máximo de seis lenguajes visibles.
- Las insignias provienen de [Shields.io](https://shields.io/), los iconos de [Skill Icons](https://skillicons.dev/) y la cita de [Quotes GitHub Readme](https://github.com/PiyushSuthar/github-readme-quotes). Los SVG de portada y cierre conservan el diseño original del perfil.
