# Espejo bidireccional GitHub ↔ GitLab

El proyecto se publica en dos sitios y ambos se mantienen sincronizados
automáticamente:

| Repositorio | URL |
|---|---|
| GitHub (principal) | <https://github.com/BENDER35/youtube-cli-tool> |
| GitLab (espejo) | <https://gitlab.com/BENDER_5000/youtube-cli-tool> |

## Dirección GitHub → GitLab

La hace el workflow [`.github/workflows/mirror-to-gitlab.yml`](workflows/mirror-to-gitlab.yml):

- Se ejecuta en cada `push` de cualquier rama o etiqueta y también a mano
  (`workflow_dispatch`).
- Empuja todas las ramas y etiquetas a GitLab con el secreto `GITLAB_TOKEN`
  (token de GitLab con permiso `write_repository`).

Para recrearlo en una copia del proyecto:

```bash
glab auth login                       # o crea un token con write_repository
printf '%s' "$GITLAB_TOKEN" | gh secret set GITLAB_TOKEN --repo USUARIO/repo
```

## Dirección GitLab → GitHub

La hace el *push mirror* nativo de GitLab
(**Settings → Repository → Mirroring repositories**):

- URL: `https://x-access-token:<GITHUB_TOKEN>@github.com/BENDER35/youtube-cli-tool.git`
- Dirección: **Push**
- Solo ramas protegidas: **desactivado** (así se sincronizan todas)

Se puede crear por API:

```bash
gh auth token   # token de GitHub con permiso contents:write

glab api --method POST "projects/BENDER_5000%2Fyoutube-cli-tool/remote_mirrors" \
  -f "url=https://x-access-token:${GITHUB_TOKEN}@github.com/BENDER35/youtube-cli-tool.git" \
  -f "enabled=true" \
  -f "only_protected_branches=false"
```

Puedes forzar una sincronización manual:

```bash
glab api --method POST "projects/BENDER_5000%2Fyoutube-cli-tool/remote_mirrors/1/sync"
glab api "projects/BENDER_5000%2Fyoutube-cli-tool/remote_mirrors/1"
```

## ¿Y no se genera un bucle infinito?

No. Los dos lados empujan los mismos *commits* (mismo SHA). Cuando el destino ya
tiene ese commit, `git push` no cambia nada y no se dispara ningún evento nuevo,
así que la sincronización se detiene sola.

## Comprobar que funciona

```bash
# Misma cabeza en ambos lados
git ls-remote origin refs/heads/main
git ls-remote gitlab refs/heads/main

# Ver el último estado del workflow
gh run list --workflow mirror-to-gitlab.yml --limit 3
gh run view --log --workflow mirror-to-gitlab.yml

# Ver el estado del mirror de GitLab
glab api "projects/BENDER_5000%2Fyoutube-cli-tool/remote_mirrors"
```

## Clonar desde cualquiera de los dos

```bash
git clone https://github.com/BENDER35/youtube-cli-tool.git
git clone https://gitlab.com/BENDER_5000/youtube-cli-tool.git
```

## Latencia de la sincronización

Los *push mirrors* de GitLab no son instantáneos: GitLab tarda **hasta 5
minutos** en empujar el cambio a GitHub (1 minuto si se activa «Only mirror
protected branches»). En la prueba de verificación el commit llegó a GitHub a
los 300 segundos, así que el funcionamiento es el esperado.

Si necesitas sincronizar ya, lanza la sincronización manual:

```bash
glab api --method POST "projects/BENDER_5000%2Fyoutube-cli-tool/remote_mirrors/4173690/sync"
```

También puedes empujar directamente a GitLab; el mirror se encarga del resto:

```bash
git push https://oauth2:$GITLAB_TOKEN@gitlab.com/BENDER_5000/youtube-cli-tool.git main
```

Para que el espejo sea inmediato en ambos sentidos, lo habitual es trabajar
siempre contra GitHub: el workflow de GitHub Actions empuja a GitLab en segundos
y el push mirror cubre los cambios hechos directamente en GitLab.
