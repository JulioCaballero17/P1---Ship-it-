 ▐▛███▛█   Claude Code v2.1.352
▝▜██████▀  Opus 5.5 · Claude Pro
 ▝▝   ▝▝   ~/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-

▎ [✻] [✻] [✻] · Share Claude Code and earn $10 in usage credits · /passes

❯ Hola! Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?       
                                                                                
  ## 1. Contexto del proyecto                                                   
                                                                                
  Estoy haciendo el seminario **S2 "MPEG-4 Lab"** de la asignatura de           
  codificación de vídeo de la UPF (Containers · GOP · Motion vectors · AI       
  agents). El S2 se hace **en el mismo repo que la práctica P1 "Ship it! JPEG   
  as a Service"**: cada cosa nueva del S2 = un endpoint nuevo en la API que ya  
  tenemos.                                                                      
                                                                                
  Lo que ya hay en el repo (léelo tú mismo para confirmarlo, no te fíes solo de 
  este resumen):                                                                
                                                                                
  - `app/main.py`: la app de FastAPI (`GET /health`) y el registro de routers.  
  - `app/routers/`: `color.py`, `image.py`, `jpeg.py` (un router por grupo, con 
  `prefix` y `tags`). Los routers NO tienen comandos de ffmpeg: validan la      
  entrada, llaman a `services/` y traducen errores a 400/422/500.               
  - `app/schemas.py`: modelos de Pydantic y enums (p. ej. `ChromaMode`).        
  - `services/`: la lógica (código del S1 migrado: dct, dwt, rle, zigzag,       
  mini_jpeg, metrics, color, resize, chroma).                                   
  - `services/ffmpeg_runner.py`: **la única forma de ejecutar ffmpeg**          
  (`run_ffmpeg(args, context=...)`, sin `"ffmpeg"` delante) y                   
  `ffmpeg_work_dir()` para las carpetas temporales. Modo `FFMPEG_MODE=local`    
  (subprocess, Mac y tests) o `volume` (docker-compose: la API deja un `.job`   
  en el volumen y `ffmpeg/worker.sh` lo ejecuta en el contenedor de FFmpeg).    
  - `Dockerfile` (API, sin ffmpeg, UID 1000), `ffmpeg/Dockerfile` +             
  `ffmpeg/worker.sh`, `docker-compose.yml` (proyecto `practice1`, volumen       
  `shared-data` en `/data`).                                                    
  - `tests/` con pytest (`pytest.ini` con `pythonpath = .`, fixtures en         
  `conftest.py`, los tests que necesitan ffmpeg hacen skip si no está).         
  - `requirements.txt` (runtime, versiones fijadas con `==`) y                  
  `requirements-dev.txt` (pytest, flake8).                                      
  - `PROMPTS.md` (registro de prompts del P1, ejercicio a ejercicio),           
  `AI_REVIEW.md`, `EX5_JUSTIFICATION.md`, `screenshots/p1/`, `s1/`.             
                                                                                
  Este es el **ejercicio 1** del S2. Los siguientes (NO los hagas ahora, solo   
  para que sepas hacia dónde vamos) son endpoints que trabajan con **vídeo**    
  (Big Buck Bunny): cambiar resolución, chroma subsampling de un vídeo, info    
  del vídeo con ffprobe, montar un MP4 con 1 vídeo + 3 pistas de audio (AAC     
  mono, MP3 estéreo, AC3), contar pistas, vídeo con macroblocks y motion        
  vectors, vídeo con histograma YUV, explorador de GOP (tipos de frame I/P/B y  
  tamaños) y una "prompt battle" entre dos IAs.                                 
                                                                                
  ## 2. Enunciado del ejercicio 1                                               
                                                                                
  > **Give the AI some context.** Write an AI_CONTEXT.md (or CLAUDE.md /        
  AGENTS.md) for your repo:                                                     
  ──── (49 lines hidden) ────────────────────────────────────────────────────── 
  ivos y líneas cambiadas (`git diff --stat main`), tiempo y nº de              
  intervenciones mías.                                                          
  - Una sección vacía **"Conclusión: qué cambia"** para rellenar después.       
                                                                                
  ## 4. Cómo quiero el código / los archivos                                    
                                                                                
  - Todo en español salvo los mensajes de commit.                               
  - `CLAUDE.md` tiene que describir **lo que hay**, no lo que te gustaría que   
  hubiera. Si ves algo incoherente en el repo, dímelo en la explicación, no lo  
  arregles.                                                                     
  - No toques código de `app/`, `services/` ni `tests/` en este ejercicio.      
                                                                                
  ## 5. Verificación                                                            
                                                                                
  - `python -m pytest -v` y `flake8 app services tests` siguen pasando igual    
  que antes (enséñame el output).                                               
  - `git status` y `git ls-files | wc -l` antes y después del cambio del        
  `.gitignore`: no se deja de seguir ningún archivo que ya estaba.              
  - Prueba que el `.gitignore` funciona: crea un `media/prueba.mp4` vacío,      
  enséñame que `git status` no lo ve y bórralo.                                 
  - Relee `CLAUDE.md` comprobando cada ruta, nombre de función y comando contra 
  el repo real.                                                                 
                                                                                
  ## 6. EXPLÍCAMELO TODO (esto es lo más importante)                            
                                                                                
  Cuando acabes, como si fueras mi profe:                                       
                                                                                
  - Qué es un archivo de contexto para un agente, por qué existe (el agente     
  empieza cada sesión sin memoria del proyecto) y qué diferencia hay entre      
  `CLAUDE.md`, `AGENTS.md` y `AI_CONTEXT.md`.                                   
  - Cada sección de `CLAUDE.md`: por qué está y qué error del agente intenta    
  evitar.                                                                       
  - Qué esperas que cambie en la comparación con/sin contexto y por qué (para   
  luego ver si acierto).                                                        
  - Cualquier incoherencia que hayas visto en el repo.                          
  - 2-3 preguntas que me podría hacer el profe sobre este ejercicio, con sus    
  respuestas.                                                                   
                                                                                
  ## 7. Git                                                                     
                                                                                
  Commits separados, por ejemplo:                                               
  1. `docs: add CLAUDE.md with project context for AI agents`                   
  2. `chore: ignore media/ and video/audio files for S2`                        
  3. `docs: add ex1 comparison template`                                        
  4. `docs: add S2 ex1 prompt to PROMPTS.md`                                    
                                                                                
  NO hagas push y NO crees todavía las ramas de la comparación (las hago yo).   
                                                                                
  ## 8. PROMPTS.md                                                              
                                                                                
  Al final de `PROMPTS.md` añade un título `# S2 – MPEG-4 Lab` y debajo:        
                                                                                
  ## Ejercicio 1 – Dar contexto a la IA                                         
                                                                                
  ### Prompt                                                                    
  (este prompt entero, literal, dentro de un bloque `~~~~markdown`)             
                                                                                
  ### Log del agente                                                            
  (enlace a `agent_logs/ex1_context_file.md`, que lo exporto yo, y a los dos    
  logs de la comparación)                                                       
                                                                                
  ### Qué hizo la IA                                                            
  (resumen corto tuyo)                                                          
                                                                                
  ### Qué tuve que arreglar a mano                                              
  (déjalo vacío, lo relleno yo)                                                 
                                                                                
  ### Cómo lo he verificado                                                     
  (los comandos de la sección 5 con su output)                                  
                                                                                
  ## 9. Si algo no está claro                                                   
                                                                                
  Si algo del enunciado o del repo no te cuadra, pregúntame antes de            
  inventártelo.                                                                 

⏺ Empiezo leyendo el repo de verdad y guardando el estado «antes».

  Read 1 file, listed 1 directory, ran 1 shell command · 1 failed (ctrl+o to expand)

⏺ Sigo con lo que se ha cortado (routers, schemas, runner, worker, Docker) y a
  la vez lanzo los tests de partida.

  Read 4 files, ran 2 shell commands (ctrl+o to expand)

⏺ Un detalle importante: main va 6 commits por delante de esta rama, y la
  comparación sale de main. Lo miro antes de escribir nada.

  Ran 1 shell command (ctrl+o to expand)

⏺ origin/main tiene mucho más que esta rama (los ejercicios 6-10 del P1).
  Compruebo que mi copia del remoto está al día y si se puede avanzar sin
  conflictos.

  Ran 1 shell command (ctrl+o to expand)

⏺ Answered Claude's questions:
  ⎿  · Tu rama Julio-Caballero está 53 commits por detrás de origin/main: le 
     faltan los ejercicios 6-10 del P1 (/battle, límites de app/limites.py, 
     FFmpeg en Alpine, coverage, README...). Si escribo CLAUDE.md sobre lo que 
     hay ahora, describiría un repo antiguo, y la comparación sale de main. 
     ¿Sobre qué base trabajo? → Actualizar mi rama (Recommended)

⏺ Bash(git merge --ff-only origin/main 2>&1 | tail -2; git status -sb | head -3;
      git ls-files | wc -l;
      SP="/private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop…)
  ⎿   create mode 100644 tests/test_battle.py
      create mode 100644 tests/test_limites.py
     ## Julio-Caballero...origin/Julio-Caballero [ahead 53]
     … +173 lines (ctrl+o to expand)
  ⎿  Updated .dockerignore +4
  ⎿  Created .gitattributes +24
  ⎿  Created AI_ATTACKS.md +163
  ⎿  Updated AI_REVIEW.md +165
  ⎿  Updated Dockerfile +34 -5
  ⎿  … +39 files changed
     PROMPTS.md
     README.md
     app/limites.py
     +36 more
  ⎿  (a git step in this command can move the working tree, so these may be
     its changes, not edits) (ctrl+o to expand)

  Ran 5 shell commands (ctrl+o to expand)

⏺ Rama actualizada (103 archivos). Al venv le faltan pytest-cov y httpx2, que
  ahora piden los requirements: los instalo como indica el README y saco el
  «antes» de verdad.

⏺ Bash(SP="/private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audi
      o-Coding-P1-Ship-it-P1---Ship-it-/8ba85c00-ba0b-4c84-b775-da36a0600e92/scr
      atchpad"
      sour…)
  ⎿  [notice] A new release of pip is available: 26.2.2 -> 26.3.1
     [notice] To update, run: pip install --upgrade pip
     pytest=0
     … +36 lines (ctrl+o to expand)
  ⎿  1 file changed (binary, mode only, too large, or hidden by a rule or 
     hook)
     .coverage

  Ran 1 shell command (ctrl+o to expand)

⏺ Estado de partida: 322 passed, 1 skipped, flake8 limpio. Compruebo los últimos
  datos que quiero afirmar en CLAUDE.md (comentarios desfasados, ffprobe en la
  imagen, ejecutar un solo test).

⏺ Bash(rm -f .coverage; grep -rniE "debian|bookworm|dash" ffmpeg
      docker-compose.yml services app README.md Dockerfile | cut -c1-180; sed -n
      1,18p app/main.py; sed -n 1…)
  ⎿  ffmpeg/worker.sh:19:# Está en POSIX sh (no bash): la imagen es debian:
     bookworm-slim, donde
     ffmpeg/worker.sh:20:# /bin/sh es dash. Es la única pieza del proyecto
     … +66 lines (ctrl+o to expand)
  ⎿  1 file changed (binary, mode only, too large, or hidden by a rule or 
     hook)
     .coverage (deleted)

  Ran 2 shell commands (ctrl+o to expand)

⏺ Ya tengo los datos. Escribo los archivos y pruebo el .gitignore.

⏺ Bash(cat > CLAUDE.md <<'EOF'
      # CLAUDE.md – contexto del repo para agentes de IA…)
  ⎿       125 CLAUDE.md
     == ls-files después
          103
     … +22 lines (ctrl+o to expand)
  ⎿  Created CLAUDE.md +125
        1 +# CLAUDE.md – contexto del repo para agentes de IA            
        2 +                                                              
        3 +## 1. Qué es el proyecto                                      
        4 +                                                              
        5 +- **P1 "Ship it! JPEG as a Service"** (terminada): el seminari
          +o S1 (mini-JPEG, color, croma...) convertido en una API con Fa
          +stAPI y Docker.                                               
        6 +- **S2 "MPEG-4 Lab"** (en curso, mismo repo): cada ejercicio a
          +ñade a esa API un endpoint nuevo que trabaja con vídeo (FFmpeg
          +).                                                            
        7 +                                                              
        8 +Autores: Julio Caballero y Alex Carrascal (UPF). Python 3.13. 
          +Uso y ejemplos con curl: `README.md`.                         
        9 +                                                              
       10 +## 2. Arquitectura                                            
       11 +                                                              
       12 +```text                                                       
       13 +app/                    la API: solo HTTP                     
       14 +  main.py               crea la app, GET /health, middleware L
          +imiteCuerpo, include_router                                   
       15 +  limites.py            límites contra abusos: tamaño (413), p
          +íxeles (413), concurrencia (503)                              
       16 +  schemas.py            modelos de Pydantic y enums (p. ej. Ch
          +romaMode)                                                     
       17 +  routers/              un archivo por grupo: color.py, image.
          +py, jpeg.py, battle.py                                        
       18 +services/               la lógica, sin nada de HTTP           
       19 +  ffmpeg_runner.py      ÚNICO sitio que ejecuta ffmpeg        
       20 +  resize.py chroma.py   servicios que usan ffmpeg             
       21 +  color, dct, zigzag, rle, mini_jpeg, metrics, battle, dwt (.p
          +y)   numpy/Pillow, sin ffmpeg                                 
       22 +ffmpeg/                 Dockerfile (Alpine) y worker.sh del co
          +ntenedor de FFmpeg                                            
       23 +tests/                  pytest: conftest.py (fixtures), helper
          +s.py, test_*.py                                               
       24 +Dockerfile              imagen de la API (SIN ffmpeg, UID 1000
          +)                                                             
       25 +docker-compose.yml      proyecto practice1: servicios api + ff
          +mpeg, volumen shared-data en /data                            
       26 +ataques/                script de ataques del ex10 de la P1   
       27 +s1/  screenshots/       código original del S1 y capturas: sol
          +o referencia                                                  
       28 +media/                  vídeos en local, ignorada por git     
       29 +agent_logs/             logs completos del agente (S2)        
       30 +```                                                           
       31 +                                                              
       32 +Petición que usa ffmpeg (ejemplo: `POST /image/resize`):      
       33 +                                                              
       34 +1. El router (`app/routers/image.py`) valida la subida y abre 
          +`ffmpeg_work_dir()`.                                          
       35 +2. Llama al service (`services/resize.py`), que monta la lista
          + de argumentos.                                               
       36 +3. El service llama a `run_ffmpeg(args, context=...)`, que mir
          +a `FFMPEG_MODE`:                                              
       37 +   - `local` (por defecto: Mac y tests): `subprocess.run` en l
          +a misma máquina.                                              
       38 +   - `volume` (docker-compose): deja `/data/jobs/<id>.job`; `f
          +fmpeg/worker.sh` lo ejecuta en el otro contenedor y deja `<id>
          +.done` o `<id>.err`.                                          
       39 +4. El router lee la salida, la devuelve y la carpeta se borra.
       40 +                                                              
     … +85 lines (ctrl+o to expand)
  ⎿  Created media/.gitkeep
  ⎿  Created agent_logs/.gitkeep
  ⎿  Updated .gitignore +22
      18 
      19  # Archivos del sistema (Mac)
      20  .DS_Store
      21 +                                                               
      22 +# --- S2 (MPEG-4 Lab): vídeos y audios ---                     
      23 +# Big Buck Bunny y todo lo que generemos va en media/ y nunca s
         +e sube.                                                        
      24 +# Es "media/*" y no "media/": si se ignora la carpeta entera, g
         +it no mira                                                     
      25 +# dentro y la excepción de .gitkeep no funcionaría.            
      26 +media/*                                                        
      27 +!media/.gitkeep                                                
      28 +# Y por si algún vídeo o audio acaba fuera de media/:          
      29 +*.mp4                                                          
      30 +*.m4a                                                          
      31 +*.mkv                                                          
      32 +*.mov                                                          
      33 +*.avi                                                          
      34 +*.webm                                                         
      35 +*.aac                                                          
      36 +*.mp3                                                          
      37 +*.ac3                                                          
      38 +*.wav                                                          
      39 +*.y4m                                                          
      40 +*.yuv                                                          
      41 +# Los .yuv del ex3 del S1 ya están en el repo y se tienen que q
         +uedar.                                                         
      42 +!s1/**/*.yuv                                                   
  ⎿  Updated .dockerignore +3
      44  # Ejercicio 10: los scripts de los ataques (ataques/ataques.py)
           no hacen
      45  # falta dentro de la imagen de la API: se lanzan DESDE FUERA co
          ntra ella.
      46  ataques/
      47 +                                                               
      48 +# S2 (MPEG-4 Lab): los vídeos pesan mucho y la imagen no los ne
         +cesita.                                                        
      49 +media/                                                         
  ⎿  … +1 file changed
     EX1_COMPARISON.md

  Ran 1 shell command (ctrl+o to expand)

⏺ Todo sigue igual. Ahora contrasto CLAUDE.md con el repo de forma automática,
  repito la prueba del .gitignore con -uall y, si cuadra, hago los tres primeros
  commits. · summary

  Ran 1 shell command (ctrl+o to expand)

⏺ Solo falta probar los comandos uvicorn y docker compose (sin Docker abierto,
  solo puedo validar el YAML) y registrar el ejercicio en PROMPTS.md.

⏺ Bash(set -e
      SP="/private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio
      -Coding-P1-Ship-it-P1---Ship-it-/8ba85c00-ba0b-4c84-b775-da36a0600e92/scra
      tchpa…)
  ⎿  compose config OK
     health: {"status":"ok"}
     0000000   \n
     … +19 lines (ctrl+o to expand)
  ⎿  Updated PROMPTS.md +204
      2072 
      2073  Capturas en `screenshots/p1/ex10_tests.png`, `ex10_ataques.pn
            g` y
      2074  `ex10_docker_stats.png`.
      2075 +                                                             
      2076 +# S2 – MPEG-4 Lab                                            
      2077 +                                                             
      2078 +## Ejercicio 1 – Dar contexto a la IA                        
      2079 +                                                             
      2080 +### Prompt                                                   
      2081 +                                                             
      2082 +~~~~markdown                                                 
      2083 +Hola! Te pongo en contexto rápido y luego te explico qué quie
           +ro, ¿vale?                                                   
      2084 +                                                             
      2085 +## 1. Contexto del proyecto                                  
      2086 +                                                             
      2087 +Estoy haciendo el seminario **S2 "MPEG-4 Lab"** de la asignat
           +ura de codificación de vídeo de la UPF (Containers · GOP · Mo
           +tion vectors · AI agents). El S2 se hace **en el mismo repo q
           +ue la práctica P1 "Ship it! JPEG as a Service"**: cada cosa n
           +ueva del S2 = un endpoint nuevo en la API que ya tenemos.    
      2088 +                                                             
      2089 +Lo que ya hay en el repo (léelo tú mismo para confirmarlo, no
           + te fíes solo de este resumen):                              
      2090 +                                                             
      2091 +- `app/main.py`: la app de FastAPI (`GET /health`) y el regis
           +tro de routers.                                              
      2092 +- `app/routers/`: `color.py`, `image.py`, `jpeg.py` (un route
           +r por grupo, con `prefix` y `tags`). Los routers NO tienen co
           +mandos de ffmpeg: validan la entrada, llaman a `services/` y 
           +traducen errores a 400/422/500.                              
      2093 +- `app/schemas.py`: modelos de Pydantic y enums (p. ej. `Chro
           +maMode`).                                                    
      2094 +- `services/`: la lógica (código del S1 migrado: dct, dwt, rl
           +e, zigzag, mini_jpeg, metrics, color, resize, chroma).       
      2095 +- `services/ffmpeg_runner.py`: **la única forma de ejecutar f
           +fmpeg** (`run_ffmpeg(args, context=...)`, sin `"ffmpeg"` dela
           +nte) y `ffmpeg_work_dir()` para las carpetas temporales. Modo
           + `FFMPEG_MODE=local` (subprocess, Mac y tests) o `volume` (do
           +cker-compose: la API deja un `.job` en el volumen y `ffmpeg/w
           +orker.sh` lo ejecuta en el contenedor de FFmpeg).            
      2096 +- `Dockerfile` (API, sin ffmpeg, UID 1000), `ffmpeg/Dockerfil
           +e` + `ffmpeg/worker.sh`, `docker-compose.yml` (proyecto `prac
           +tice1`, volumen `shared-data` en `/data`).                   
      2097 +- `tests/` con pytest (`pytest.ini` con `pythonpath = .`, fix
           +tures en `conftest.py`, los tests que necesitan ffmpeg hacen 
           +skip si no está).                                            
      2098 +- `requirements.txt` (runtime, versiones fijadas con `==`) y 
           +`requirements-dev.txt` (pytest, flake8).                     
      2099 +- `PROMPTS.md` (registro de prompts del P1, ejercicio a ejerc
           +icio), `AI_REVIEW.md`, `EX5_JUSTIFICATION.md`, `screenshots/p
           +1/`, `s1/`.                                                  
      2100 +                                                             
      2101 +Este es el **ejercicio 1** del S2. Los siguientes (NO los hag
           +as ahora, solo para que sepas hacia dónde vamos) son endpoint
           +s que trabajan con **vídeo** (Big Buck Bunny): cambiar resolu
           +ción, chroma subsampling de un vídeo, info del vídeo con ffpr
           +obe, montar un MP4 con 1 vídeo + 3 pistas de audio (AAC mono,
           + MP3 estéreo, AC3), contar pistas, vídeo con macroblocks y mo
           +tion vectors, vídeo con histograma YUV, explorador de GOP (ti
           +pos de frame I/P/B y tamaños) y una "prompt battle" entre dos
           + IAs.                                                        
      2102 +                                                             
      2103 +## 2. Enunciado del ejercicio 1                              
      2104 +                                                             
      2105 +> **Give the AI some context.** Write an AI_CONTEXT.md (or CL
           +AUDE.md / AGENTS.md) for your repo: architecture, conventions
           +, how you call FFmpeg, how you test. Set up an AI coding agen
           +t of your choice on your repo and feed it this file. Give the
           + agent the same task with and without the context file. What 
           +changes?                                                     
      2106 +> Deliver: AI_CONTEXT.md + the before/after comparison       
      2107 +                                                             
      2108 +## 3. Qué quiero que hagas                                   
      2109 +                                                             
      2110 +En esta sesión SOLO haces la parte 1 (el archivo de contexto)
           + y preparas la parte 2 (la comparación la lanzo yo en sesione
           +s nuevas, ver 3.3).                                          
      2111 +                                                             
     … +167 lines (ctrl+o to expand)

⏺ El ejercicio 1 está listo en tu rama Julio-Caballero: cuatro commits, sin push
  y sin crear las ramas de la comparación. No he tocado app/, services/ ni
  tests/. Docker Desktop estaba cerrado, así que no he probado docker compose up
  --build ni los tests dentro de Docker; solo he validado el YAML.

  Antes de lanzar la comparación

  1. Lleva CLAUDE.md a main (push y PR) y luego haz git switch main && git pull.
     Tu main local va 47 commits por detrás de origin/main.
  2. El «sin contexto» tiene una fuga. PROMPTS.md y EX1_COMPARISON.md también
     estarán en esa rama, y cuentan las reglas y los criterios de la tabla. Te
     recomiendo borrarlos en las dos ramas, para que la única diferencia sea
     CLAUDE.md. Tu procedimiento no lo incluía, así que solo lo he dejado
     avisado en la plantilla.

  Verificación

  ┌─────────────────────────────────────┬──────────────────┬────────────────┐
  │            Comprobación             │      Antes       │    Después     │
  ├─────────────────────────────────────┼──────────────────┼────────────────┤
  │ python -m pytest -v                 │ 322 passed, 1    │ igual, test a  │
  │                                     │ skipped          │ test           │
  ├─────────────────────────────────────┼──────────────────┼────────────────┤
  │ Cobertura                           │ 99.27 %          │ 99.27 %        │
  ├─────────────────────────────────────┼──────────────────┼────────────────┤
  │ flake8 app services tests           │ limpio           │ limpio         │
  ├─────────────────────────────────────┼──────────────────┼────────────────┤
  │ git ls-files | wc -l con el cambio  │ 103              │ 103, misma     │
  │ del .gitignore                      │                  │ lista          │
  └─────────────────────────────────────┴──────────────────┴────────────────┘

  - Total de archivos: ahora son 107, por los cuatro nuevos.
  - media/prueba.mp4: git status no lo ve, y ya está borrado.
  - CLAUDE.md (125 líneas): he contrastado rutas, funciones y límites con un
    script, con 0 fallos. uvicorn arranca y /health responde.
  - Tu .venv: le faltaban pytest-cov y httpx2, y los he instalado con
    requirements-dev.txt.

  El output completo está en PROMPTS.md.

  Sobre el .gitignore: he puesto media/* y no media/, porque si ignoras la
  carpeta entera git no mira dentro y no se puede salvar el .gitkeep. La regla
  *.yuv coincidía con los cuatro .yuv del S1. Git no deja de seguir lo que ya
  sigue, pero he añadido la excepción !s1/**/*.yuv para que quede claro.

  Qué es un archivo de contexto

  Un agente empieza cada sesión sin recordar nada del proyecto. Puede leer el
  código, pero no siempre deduce el porqué, ni sabe qué está prohibido. El
  archivo de contexto le da eso desde el primer momento.

  - CLAUDE.md: lo carga solo Claude Code al arrancar.
  - AGENTS.md: la misma idea, como convención común a varios agentes.
  - AI_CONTEXT.md: un nombre genérico; normalmente ninguna herramienta lo carga
    sola, hay que pasárselo.

  El contenido puede ser idéntico; lo que cambia es quién lo lee
  automáticamente.

  Cada sección y el error que evita

  ┌───────────────┬─────────────────────────────────────────────────────────┐
  │    Sección    │                Error que intenta evitar                 │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 1. Qué es     │ Tratarlo como un proyecto nuevo o crear otra app        │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 2.            │ Poner la lógica en el router o archivos donde no tocan  │
  │ Arquitectura  │                                                         │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 3. FFmpeg     │ Usar subprocess o /tmp: funciona en el Mac y falla en   │
  │               │ Docker                                                  │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 4.            │ Código en inglés, sin fuentes o con códigos de error    │
  │ Convenciones  │ distintos                                               │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 5. Vídeos     │ Subir Big Buck Bunny o usarlo en los tests              │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 6. Tests      │ No probar, o creer que algo falla al lanzar un solo     │
  │               │ archivo (hace falta --no-cov por el mínimo del 70 %)    │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 7. Git        │ Un commit gigante o colar archivos con git add -A       │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 8. Registro   │ No documentar, o rellenar lo que te toca a ti           │
  ├───────────────┼─────────────────────────────────────────────────────────┤
  │ 9. Qué no     │ «Mejorar» la P1 o añadir extras                         │
  │ hacer         │                                                         │
  └───────────────┴─────────────────────────────────────────────────────────┘

  Qué espero que cambie

  - Cambiará poco: usar run_ffmpeg y separar router y service. El agente puede
    copiarlo de image.py, y el README ya explica la arquitectura.
  - Cambiará más: lo que no se ve en el código, como el formato de los commits,
    no subir vídeos, probar en Docker y preguntar por los límites en vez de
    decidir solo.
  - Puede fallar en las dos: vídeos de más de 20 MB (413) o que tarden más de 30
    s (500). Con contexto, al menos debería avisarte.

  Incoherencias que he visto (no he arreglado nada)

  1. Tu resumen era del ejercicio 5. Ya existen /battle, app/limites.py, la
     cobertura mínima y FFmpeg en Alpine.
  2. Los límites son para imágenes. Son 20 MB por petición, 30 s de espera y un
     trabajo a la vez en el worker. Habrá que decidirlo en el ejercicio 2, igual
     que ffprobe.
  3. .coverage no está en el .gitignore, y pytest lo crea cada vez.
  4. Comentarios desfasados:
     - ffmpeg/worker.sh:19 dice que la imagen es Debian, y es Alpine.
     - app/routers/__init__.py no menciona battle.py.
     - services/__init__.py habla del ejercicio 4 en futuro.
  5. scipy sigue en tu .venv aunque se quitó de los requirements: un import 
     scipy funcionaría en tu Mac y fallaría en Docker.

  Preguntas que te podría hacer el profe

  ¿Por qué no basta con que el agente lea el código?
  El código dice qué hay, no por qué ni qué está prohibido. Nada en resize.py te
  dice que no subas vídeos o que pruebes también en Docker.

  ¿Por qué no un CLAUDE.md de 1000 líneas?
  Se carga en cada sesión: ocupa contexto y diluye lo importante. Además, cuanto
  más largo, antes se queda desactualizado, y un contexto falso es peor que
  ninguno.

  ¿Tu comparación demuestra que el archivo funciona?
  No del todo: es una ejecución de cada, y los agentes no dan siempre el mismo
  resultado. Es un indicio; para demostrarlo habría que repetirla varias veces.

  Lo que te queda

  - Exportar esta sesión a agent_logs/ex1_context_file.md. Los enlaces a los
    tres logs no funcionarán hasta que existan.
  - Copiar a main los dos logs de la comparación, porque esas ramas no se
    mergean.
  - Rellenar «Qué tuve que arreglar a mano» en PROMPTS.md.

✻ Churned for 3m 19s · done Sunday 9:13 PM

※ recap: You're doing S2 exercise 1, giving the AI context; CLAUDE.md, the gitignore changes, the comparison template and the PROMPTS.md entry are committed locally. Next, push your Julio-Caballero branch and merge it into main before launching the two comparison sessions. (turn off recaps in /config)