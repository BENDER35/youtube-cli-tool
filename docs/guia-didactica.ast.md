# Tutorial de configuración de YouTube

*Conecta YouTube Toolkit cola API oficial de YouTube y publica el to primer vídeu*

**YouTube Toolkit v1.0.0** · Asturianu · 2026

> Les imáxenes d'esti tutorial son ilustraciones didáutiques: la interfaz de Google pue cambiar llixeramente col tiempu.

## Conteníu

- 1. Enantes d'empezar
- 2. Crear el proyeutu en Google Cloud
- 3. Habilitar YouTube Data API v3
- 4. Configurar la pantalla de consentimientu OAuth
- 5. Crear les credenciales d'escritoriu
- 6. Autorizar la to cuenta
- 7. Xubir el to primer vídeu
- 8. Descargar y otres funciones
- 9. Si la clave caduca o se revoca
- 10. Llímites, cuota y bones práctiques
- Llista de comprobación final
- Preguntes frecuentes

---

## 1. Enantes d'empezar

Esta guía llévate pasu a pasu dende cero hasta publicar el to primer vídeu en YouTube cola API oficial. Nun necesites saber programar: namás crear un proyeutu en Google Cloud, descargar un ficheru de credenciales y autorizar la to cuenta.

El procesu completu faise una sola vez. Dempués podrás xubir vídeos col menú interactivu o con un solu comandu.

- Una cuenta de Google con un canal de YouTube creáu.
- El navegador cola sesión de Google aniciada (recomiéndase Chrome).
- Un vídeu en MP4, MOV o WebM (máximu 256 GB o 12 hores).
- Conexón a internet y unos 10 minutos de tiempu.

![Fluxu completu: proyeutu, API, credenciales, autorización y xubida.](img/ast/01_flow.png)

*Fluxu completu: proyeutu, API, credenciales, autorización y xubida.*

## 2. Crear el proyeutu en Google Cloud

Google Cloud organiza tolos servicios dientro d'un «proyeutu». La API de YouTube y les tos credenciales van vivir nesi proyeutu.

- Abre https://console.cloud.google.com/ y anicia sesión cola to cuenta.
- Acepta los términos del serviciu si ye la primer vegada.
- Pulsa'l selector de proyeutos de la barra superior y escueye «Proyeutu nuevu».
- Escribe un nome reconocible, por exemplu «youtube-toolkit», y pulsa «Crear».
- Espera unos segundos y comprueba que'l selector superior amuesa el proyeutu nuevu.

![Diálogu «Proyeutu nuevu» en Google Cloud.](img/ast/02_project.png)

*Diálogu «Proyeutu nuevu» en Google Cloud.*

> **Conseyu:** Apunta l'identificador del proyeutu: dacuando Google úsalu en cuenta del nome.

## 3. Habilitar YouTube Data API v3

La API ta desactivada por defeutu. Hai que habilitarla explícitamente nel proyeutu pa que les credenciales puedan usala.

- Nel menú llateral entra en «APIs y servicios» y dempués en «Biblioteca».
- Busca «YouTube Data API v3».
- Abre'l resultáu y pulsa'l botón «Habilitar».
- Espera a que la consola confirme que la API ta activada.

![Ficha de YouTube Data API v3 col botón «Habilitar».](img/ast/03_api.png)

*Ficha de YouTube Data API v3 col botón «Habilitar».*

> **Importante:** Si habilitas la API n'otru proyeutu, les credenciales nun van funcionar. Comprueba siempre'l selector superior.

## 4. Configurar la pantalla de consentimientu OAuth

La pantalla de consentimientu ye lo que verá l'usuariu cuando autorice l'aplicación. Al ser una app personal, basta con dexala en mou «Testing» y amestar la to cuenta como usuariu de prueba.

- Entra en «APIs y servicios» → «Pantalla de consentimientu de OAuth».
- Escueye'l tipu d'usuariu «Externo» y pulsa «Crear».
- Rellena'l nome de l'aplicación, el corréu d'asistencia y el corréu del desendolcador.
- En «Usuarios de prueba» pulsa «Amestar usuarios» y escribe la to propia cuenta de Google.
- Guarda los cambios. Nun ye necesario publicar l'aplicación.

![Pantalla de consentimientu con un usuariu de prueba amestáu.](img/ast/04_consent.png)

*Pantalla de consentimientu con un usuariu de prueba amestáu.*

> **Importante:** En mou Testing el token caduca a los 7 díes. YouTube Toolkit detéctalu, abre'l panel de Google y ufrete anovalu. Pa evitalo, publica l'app (pue requerir verificación).

## 5. Crear les credenciales d'escritoriu

Les credenciales identifiquen a la to aplicación. El tipu correutu pa esti programa ye «Aplicación d'escritoriu», porque abre'l navegador y escucha la respuesta nel to propiu equipu.

- Entra en «APIs y servicios» → «Credenciales».
- Pulsa «Crear credenciales» → «ID de cliente de OAuth».
- Selecciona «Aplicación d'escritoriu» como tipu d'aplicación.
- Pon un nome, por exemplu «YouTube Toolkit», y pulsa «Crear».
- Pulsa «Descargar JSON» na fila de la credencial recién creada.
- Guarda'l ficheru como client_secret.json na carpeta del programa.

![Creación del ID de cliente OAuth de tipu «Aplicación d'escritoriu».](img/ast/05_credentials.png)

*Creación del ID de cliente OAuth de tipu «Aplicación d'escritoriu».*

> **Conseyu:** En Windows tamién pues guardalu en %APPDATA%\YtTool\client_secret.json.

> **Importante:** Enxamás compartas client_secret.json nin lo xubas a un repositoriu. Contién la clave de la to aplicación.

## 6. Autorizar la to cuenta

Al autorizar, el programa abre'l navegador, pídete permisu pa xubir vídeos y guarda un token llocal. Esi token evita tener que aniciar sesión cada vez.

En Linux y macOS executa ./yt auth. En Windows abre yt-tool.exe y escueye la opción 4 del menú.

- Escueye la cuenta que tenga'l canal de YouTube.
- Acepta los permisos de xubida y llectura.
- Al terminar verás el nome del canal y el token guardáu en token.json.

```bash
./yt auth
# o, en Windows:
yt-tool.exe   -> opción 4
```

![Autorización nel navegador y confirmación na terminal.](img/ast/06_auth.png)

*Autorización nel navegador y confirmación na terminal.*

> **Importante:** Si apaez «Accesu bloquiáu», vuelve a la pantalla de consentimientu y amiesta la to cuenta como usuariu de prueba.

## 7. Xubir el to primer vídeu

Yá ta too configurado. La forma más cenciella ye usar el menú interactivu: opción 1, arrastrar el vídeu, escribir el títulu y escoyer la privacidá.

Tamién pues usar la llinia de comandos, útil pa automatizar delles xubíes.

- Priváu: namás lo ves tu. Ye la opción más segura pa probar.
- Non llistáu: cualesquier col enllaz pue velu.
- Públicu: apaez nel to canal y nes busques.
- Pues amestar miniatura, etiquetes, categoría, playlist y programar la publicación.

```bash
./yt upload mi_video.mp4 --title "El mio primer vídeu" --privacy unlisted
```

> **Conseyu:** Cada xubida consume unes 1600 unidaes de cuota. Cola cuota gratuita caben unes 6 xubíes al día.

## 8. Descargar y otres funciones

El menú inclúi descarga de vídeu, audiu y subtítulos per aciu de yt-dlp. La primer vegada comprueba si falta FFmpeg ya instálalu automáticamente.

- Opción 2: descargar vídeu en MP4, namás audiu en MP3 o vídeu con subtítulos.
- Opción 3: llistar los vídeos del to canal.
- Opción 5: comprobar ya instalar dependencies.
- Opción 6: abrir el panel d'alministración de Google.

```bash
./yt download "https://youtu.be/ID" -q 1080 --subs -o descargas
```

## 9. Si la clave caduca o se revoca

Cuando'l token dexa de ser válidu, Google devuelve l'error invalid_grant. YouTube Toolkit detéctalu automáticamente: abre'l panel de Google Cloud nel to navegador, borra'l token antiguu y pregúntate si quies volver autorizar.

Nun fai falta crear credenciales nueves. Normalmente basta con repetir l'autorización col mesmu client_secret.json.

- Acepta la reautorización cuando'l programa la ufierte.
- Si'l navegador nun s'abre, entra a mano en https://console.cloud.google.com/apis/credentials.
- Comprueba que sigues siendo usuariu de prueba de la pantalla de consentimientu.
- Si publicasti l'app, el token yá nun caduca cada 7 díes.

![Panel de credenciales de Google Cloud.](img/ast/05_credentials.png)

*Panel de credenciales de Google Cloud.*

> **Importante:** Si borres el proyeutu o'l ID de cliente, tendrás que descargar un client_secret.json nuevu y volver autorizar.

## 10. Llímites, cuota y bones práctiques

La API gratuita tien un llímite diariu de 10 000 unidaes. Una xubida cuesta unes 1600, asina que'l llímite práuticu ye d'unes 6 xubíes al día. La cuota reiníciase a medianueche hora del Pacíficu.

- Xubi namás conteníu propio o con derechos d'usu.
- Los vídeos de más de 15 minutos requieren una cuenta verificada.
- Tamañu máximu por vídeu: 256 GB o 12 hores.
- Nun automatices l'aniciu de sesión con usuariu y contraseña: usa siempre OAuth.
- Mantén yt-dlp anováu pa que les descargues sigan funcionando.

> **Conseyu:** Pues solicitar más cuota en Google Cloud, pero requiere esplicar l'usu y pue tardar díes.

## Llista de comprobación final

- [ ] Proyeutu creáu en Google Cloud.
- [ ] YouTube Data API v3 habilitada nesi proyeutu.
- [ ] Pantalla de consentimientu configurada y cuenta amestada como usuariu de prueba.
- [ ] Credencial OAuth de tipu «Aplicación d'escritoriu» creada.
- [ ] client_secret.json guardáu xunto al programa.
- [ ] ./yt auth completáu y canal amosáu correutamente.
- [ ] Vídeu de prueba xubíu como priváu o non llistáu.
- [ ] Token y client_secret.json fuera de cualquier repositoriu públicu.

## Preguntes frecuentes

**¿Puedo usar la mio cuenta personal?**

Sí. Namás necesita tener un canal de YouTube. Si nun lu tien, YouTube va pidite crealu la primer vegada.

**¿Caduca l'accesu cada selmana?**

En mou Testing sí. Publica l'app o repite l'autorización cuando la ferramienta lo solicite.

**¿Funciona ensin conexón?**

Non. Tanto la xubida como la descarga necesiten internet.

**¿Pueden xubise dellos vídeos al empar?**

Sí, cola llinia de comandos o un boletu nel script. Respeta la cuota diaria.

**¿Ónde se guarda'l token?**

En token.json xunto al programa, o en %APPDATA%\YtTool na versión .NET.
