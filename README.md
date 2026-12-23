# dashcore-maps

Datos de mapas que descarga DashCore: aquí no hay código de la app.

| Archivo | Contenido |
| --- | --- |
| `countries2.json` | Países disponibles y la suma SHA-256 de cada catálogo |
| `countries2/<país>.json` | Regiones, tamaños y sumas SHA-256 de cada paquete |
| Releases | `.pmtiles` (mapa), `.ldm` (rutas) y `.srch` (búsqueda) por región |
| `mirrored.json` | Países que ya se sirven desde los Releases de este repositorio |

La app lee `countries2.json` desde la rama `main`, así que el repositorio tiene que ser público.

## Copiar los paquetes a este repositorio

1. Abre **Actions → Copiar mapas → Run workflow**.
2. Deja `LATAM` (unos 2,6 GB) o escribe códigos, por ejemplo `DO MX`. `ALL` copia los 83 países (unos 20 GB).
3. Cada archivo se verifica antes de subirlo. Al completarse un país, el catálogo pasa a apuntar a este repositorio.

Mientras un país no esté copiado, su catálogo apunta al origen y se puede descargar igual.
Para traer mapas más nuevos, marca **Buscar mapas nuevos**.

## Origen y licencia

- Paquetes obtenidos de [litedash-maps](https://github.com/IrvingGuerra/litedash-maps) sin modificar.
- Datos del mapa © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
- Esquema de teselas © [OpenMapTiles](https://openmaptiles.org/), CC-BY 4.0.

Estas atribuciones las exige la licencia de los datos. Ver [LICENSE.md](LICENSE.md).
