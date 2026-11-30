# Tutorial de configuración de YouTube

*Conecta YouTube Toolkit con la API oficial de YouTube y publica tu primer vídeo*

**YouTube Toolkit v1.0.0** · Español · 2026

> Las imágenes de este tutorial son ilustraciones didácticas: la interfaz de Google puede cambiar ligeramente con el tiempo.

## Contenido

- 1. Antes de empezar
- 2. Crear el proyecto en Google Cloud
- 3. Habilitar YouTube Data API v3
- 4. Configurar la pantalla de consentimiento OAuth
- 5. Crear las credenciales de escritorio
- 6. Autorizar tu cuenta
- 7. Subir tu primer vídeo
- 8. Descargar y otras funciones
- 9. Si la clave caduca o se revoca
- 10. Límites, cuota y buenas prácticas
- Lista de comprobación final
- Preguntas frecuentes

---

## 1. Antes de empezar

Esta guía te lleva paso a paso desde cero hasta publicar tu primer vídeo en YouTube usando la API oficial. No necesitas saber programar: solo crear un proyecto en Google Cloud, descargar un archivo de credenciales y autorizar tu cuenta.

El proceso completo se hace una sola vez. Después podrás subir vídeos con el menú interactivo o con un solo comando.

- Una cuenta de Google con un canal de YouTube creado.
- El navegador con la sesión de Google iniciada (se recomienda Chrome).
- Un vídeo en MP4, MOV o WebM (máximo 256 GB o 12 horas).
- Conexión a internet y unos 10 minutos de tiempo.

![Flujo completo: proyecto, API, credenciales, autorización y subida.](img/es/01_flow.png)

*Flujo completo: proyecto, API, credenciales, autorización y subida.*

## 2. Crear el proyecto en Google Cloud

Google Cloud organiza todos los servicios dentro de un «proyecto». La API de YouTube y tus credenciales vivirán en ese proyecto.

- Abre https://console.cloud.google.com/ e inicia sesión con tu cuenta.
- Acepta los términos de servicio si es la primera vez.
- Pulsa el selector de proyectos de la barra superior y elige «Proyecto nuevo».
- Escribe un nombre reconocible, por ejemplo «youtube-toolkit», y pulsa «Crear».
- Espera unos segundos y comprueba que el selector superior muestra el proyecto nuevo.

![Diálogo «Nuevo proyecto» en Google Cloud.](img/es/02_project.png)

*Diálogo «Nuevo proyecto» en Google Cloud.*

> **Consejo:** Anota el identificador del proyecto: a veces Google lo usa en lugar del nombre.

## 3. Habilitar YouTube Data API v3

La API está desactivada por defecto. Hay que habilitarla explícitamente en el proyecto para que las credenciales puedan usarla.

- En el menú lateral entra en «APIs y servicios» y después en «Biblioteca».
- Busca «YouTube Data API v3».
- Abre el resultado y pulsa el botón «Habilitar».
- Espera a que la consola confirme que la API está activada.

![Ficha de YouTube Data API v3 con el botón «Habilitar».](img/es/03_api.png)

*Ficha de YouTube Data API v3 con el botón «Habilitar».*

> **Importante:** Si habilitas la API en otro proyecto, las credenciales no funcionarán. Comprueba siempre el selector superior.

## 4. Configurar la pantalla de consentimiento OAuth

La pantalla de consentimiento es lo que verá el usuario cuando autorice la aplicación. Al ser una app personal, basta con dejarla en modo «Testing» y añadir tu cuenta como usuario de prueba.

- Entra en «APIs y servicios» → «Pantalla de consentimiento de OAuth».
- Elige el tipo de usuario «Externo» y pulsa «Crear».
- Rellena el nombre de la aplicación, el correo de asistencia y el correo del desarrollador.
- En «Usuarios de prueba» pulsa «Añadir usuarios» y escribe tu propia cuenta de Google.
- Guarda los cambios. No es necesario publicar la aplicación.

![Pantalla de consentimiento con un usuario de prueba añadido.](img/es/04_consent.png)

*Pantalla de consentimiento con un usuario de prueba añadido.*

> **Importante:** En modo Testing el token caduca a los 7 días. YouTube Toolkit lo detecta, abre el panel de Google y te ofrece renovarlo. Para evitarlo, publica la app (puede requerir verificación).

## 5. Crear las credenciales de escritorio

Las credenciales identifican a tu aplicación. El tipo correcto para este programa es «Aplicación de escritorio», porque abre el navegador y escucha la respuesta en tu propio equipo.

- Entra en «APIs y servicios» → «Credenciales».
- Pulsa «Crear credenciales» → «ID de cliente de OAuth».
- Selecciona «Aplicación de escritorio» como tipo de aplicación.
- Pon un nombre, por ejemplo «YouTube Toolkit», y pulsa «Crear».
- Pulsa «Descargar JSON» en la fila de la credencial recién creada.
- Guarda el archivo como client_secret.json en la carpeta del programa.

![Creación del ID de cliente OAuth de tipo «Aplicación de escritorio».](img/es/05_credentials.png)

*Creación del ID de cliente OAuth de tipo «Aplicación de escritorio».*

> **Consejo:** En Windows también puedes guardarlo en %APPDATA%\YtTool\client_secret.json.

> **Importante:** Nunca compartas client_secret.json ni lo subas a un repositorio. Contiene la clave de tu aplicación.

## 6. Autorizar tu cuenta

Al autorizar, el programa abre el navegador, te pide permiso para subir vídeos y guarda un token local. Ese token evita tener que iniciar sesión cada vez.

En Linux y macOS ejecuta ./yt auth. En Windows abre yt-tool.exe y elige la opción 4 del menú.

- Elige la cuenta que tenga el canal de YouTube.
- Acepta los permisos de subida y lectura.
- Al terminar verás el nombre del canal y el token guardado en token.json.

```bash
./yt auth
# o, en Windows:
yt-tool.exe   -> opción 4
```

![Autorización en el navegador y confirmación en la terminal.](img/es/06_auth.png)

*Autorización en el navegador y confirmación en la terminal.*

> **Importante:** Si aparece «Acceso bloqueado», vuelve a la pantalla de consentimiento y añade tu cuenta como usuario de prueba.

## 7. Subir tu primer vídeo

Ya está todo configurado. La forma más sencilla es usar el menú interactivo: opción 1, arrastrar el vídeo, escribir el título y elegir la privacidad.

También puedes usar la línea de comandos, útil para automatizar varias subidas.

- Privado: solo lo ves tú. Es la opción más segura para probar.
- No listado: cualquiera con el enlace puede verlo.
- Público: aparece en tu canal y en las búsquedas.
- Puedes añadir miniatura, etiquetas, categoría, playlist y programar la publicación.

```bash
./yt upload mi_video.mp4 --title "Mi primer vídeo" --privacy unlisted
```

> **Consejo:** Cada subida consume unas 1600 unidades de cuota. Con la cuota gratuita caben unas 6 subidas al día.

## 8. Descargar y otras funciones

El menú incluye descarga de vídeo, audio y subtítulos mediante yt-dlp. La primera vez comprueba si falta FFmpeg y lo instala automáticamente.

- Opción 2: descargar vídeo en MP4, solo audio en MP3 o vídeo con subtítulos.
- Opción 3: listar los vídeos de tu canal.
- Opción 5: comprobar e instalar dependencias.
- Opción 6: abrir el panel de administración de Google.

```bash
./yt download "https://youtu.be/ID" -q 1080 --subs -o descargas
```

## 9. Si la clave caduca o se revoca

Cuando el token deja de ser válido, Google devuelve el error invalid_grant. YouTube Toolkit lo detecta automáticamente: abre el panel de Google Cloud en tu navegador, borra el token antiguo y te pregunta si quieres volver a autorizar.

No hace falta crear credenciales nuevas. Normalmente basta con repetir la autorización con el mismo client_secret.json.

- Acepta la reautorización cuando el programa la ofrezca.
- Si el navegador no se abre, entra manualmente en https://console.cloud.google.com/apis/credentials.
- Comprueba que sigues siendo usuario de prueba de la pantalla de consentimiento.
- Si has publicado la app, el token ya no caduca cada 7 días.

![Panel de credenciales de Google Cloud.](img/es/05_credentials.png)

*Panel de credenciales de Google Cloud.*

> **Importante:** Si borras el proyecto o el ID de cliente, tendrás que descargar un client_secret.json nuevo y volver a autorizar.

## 10. Límites, cuota y buenas prácticas

La API gratuita tiene un límite diario de 10 000 unidades. Una subida cuesta unas 1600, así que el límite práctico es de unas 6 subidas al día. La cuota se reinicia a medianoche hora del Pacífico.

- Sube solo contenido propio o con derechos de uso.
- Los vídeos de más de 15 minutos requieren una cuenta verificada.
- Tamaño máximo por vídeo: 256 GB o 12 horas.
- No automatices el inicio de sesión con usuario y contraseña: usa siempre OAuth.
- Mantén yt-dlp actualizado para que las descargas sigan funcionando.

> **Consejo:** Puedes solicitar más cuota en Google Cloud, pero requiere explicar el uso y puede tardar días.

## Lista de comprobación final

- [ ] Proyecto creado en Google Cloud.
- [ ] YouTube Data API v3 habilitada en ese proyecto.
- [ ] Pantalla de consentimiento configurada y cuenta añadida como usuario de prueba.
- [ ] Credencial OAuth de tipo «Aplicación de escritorio» creada.
- [ ] client_secret.json guardado junto al programa.
- [ ] ./yt auth completado y canal mostrado correctamente.
- [ ] Vídeo de prueba subido como privado o no listado.
- [ ] Token y client_secret.json fuera de cualquier repositorio público.

## Preguntas frecuentes

**¿Puedo usar mi cuenta personal?**

Sí. Solo necesita tener un canal de YouTube. Si no lo tiene, YouTube te pedirá crearlo la primera vez.

**¿Caduca el acceso cada semana?**

En modo Testing sí. Publica la app o repite la autorización cuando la herramienta lo solicite.

**¿Funciona sin conexión?**

No. Tanto la subida como la descarga necesitan internet.

**¿Se pueden subir varios vídeos a la vez?**

Sí, con la línea de comandos o un bucle en el script. Respeta la cuota diaria.

**¿Dónde se guarda el token?**

En token.json junto al programa, o en %APPDATA%\YtTool en la versión .NET.
