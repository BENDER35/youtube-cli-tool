# Documentación · Documentation · Documentación

**Español**

| Documento | Enlace |
|---|---|
| Tutorial de configuración con imágenes (DOCX) | [tutorial-configuracion-youtube.es.docx](tutorial-configuracion-youtube.es.docx) |
| Guía didáctica (Markdown) | [guia-didactica.es.md](guia-didactica.es.md) |
| README del proyecto | [../README.md](../README.md) |

**English**

| Document | Link |
|---|---|
| Illustrated setup tutorial (DOCX) | [tutorial-configuracion-youtube.en.docx](tutorial-configuracion-youtube.en.docx) |
| Didactic guide (Markdown) | [guia-didactica.en.md](guia-didactica.en.md) |
| Project README | [../README.en.md](../README.en.md) |

**Asturianu**

| Documentu | Enllaz |
|---|---|
| Tutorial de configuración con imáxenes (DOCX) | [tutorial-configuracion-youtube.ast.docx](tutorial-configuracion-youtube.ast.docx) |
| Guía didáutica (Markdown) | [guia-didactica.ast.md](guia-didactica.ast.md) |
| README del proyeutu | [../README.ast.md](../README.ast.md) |

## Contenido de los tutoriales

1. Antes de empezar.
2. Crear el proyecto en Google Cloud.
3. Habilitar YouTube Data API v3.
4. Configurar la pantalla de consentimiento OAuth.
5. Crear credenciales de escritorio y descargar `client_secret.json`.
6. Autorizar la cuenta.
7. Subir el primer vídeo.
8. Descargar y otras funciones.
9. Qué hacer si la clave caduca o se revoca.
10. Límites, cuota y buenas prácticas.

> Las imágenes son ilustraciones didácticas; la interfaz de Google puede cambiar con el tiempo.

## Otros documentos

- [Notas de la versión v1.0.0](release-v1.0.0.md)
- [Historial de cambios](../CHANGELOG.md)
- [Espejo GitHub ↔ GitLab](../MIRROR.md)

## Regenerar la documentación

```bash
.venv/bin/pip install python-docx pillow
.venv/bin/python docs/generate_images.py
.venv/bin/python docs/build_docs.py
```

Salida:

- `docs/img/{es,en,ast}/*.png` — 24 ilustraciones.
- `docs/guia-didactica.{es,en,ast}.md` — guías didácticas.
- `docs/tutorial-configuracion-youtube.{es,en,ast}.docx` — tutoriales con imágenes.
