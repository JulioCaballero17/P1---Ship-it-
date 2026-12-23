 ▐▛███▛█   Claude Code v2.1.352
▝▜██████▀  Opus 5.5 with medium effort · Claude Pro
 ▝▝   ▝▝   ~/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-


❯ # S2 "MPEG-4 Lab" – Ejercicio 2: cambiar la resolución de un vídeo            
                                                                                
  Hola! Seguimos con el S2 en este repo. Lee primero `CLAUDE.md` (arquitectura, 
  cómo se llama a FFmpeg, convenciones, tests, git y registro) y síguelo en     
  todo. Ignora las ramas `ex1-sin-contexto` y `ex1-con-contexto`: eran una      
  prueba del ejercicio 1 y no se van a usar.                                    
                                                                                
  ## 1. Enunciado del ejercicio 2                                               
                                                                                
  > **Resolution.** Create an endpoint to change the resolution of Big Buck     
  Bunny (FFmpeg in the backend). Free interpretation: output as you want.       
  > Deliver: endpoint + prompt in PROMPTS.md                                    
                                                                                
  ## 2. Qué quiero que hagas                                                    
                                                                                
  `POST /video/resize`, en un router nuevo `app/routers/video.py` (prefix       
  `/video`, tag `video`; ahí irán también los endpoints de vídeo de los         
  siguientes ejercicios) y un service nuevo `services/video_resize.py`.         
                                                                                
  - **Entrada** (`multipart/form-data`): el vídeo, `width` y `height` (enteros, 
  pares, con un mínimo y un máximo razonables; fuera de rango o impar → 422     
  con la validación de FastAPI).                                                
  - **Salida**: un MP4 con exactamente ese tamaño, vídeo H.264 (`libx264`,      
  `yuv420p`) y, si el vídeo de entrada tiene audio, el audio en AAC. Si la      
  proporción pedida no es la del original, el vídeo se deforma: es lo que se    
  pide y está bien, pero déjalo explicado en el docstring.                      
  - **Errores**: archivo vacío o que no es un vídeo → 400; fallo de ffmpeg o    
  del worker → 500 (como en `image.py`).                                        
  - **Límites** (punto abierto de `CLAUDE.md`, ya decidido): **no se cambian**. 
  Se mantienen los 20 MB por petición y los 30 s de espera al worker. Para      
  probar con Big Buck Bunny usaré un recorte de 20 s (`media/bbb_20s.mp4`, ~2   
  MB), que es también el vídeo con el que trabaja el resto del S2. Explícalo en 
  el docstring del router.                                                      
  - **ffprobe** (el otro punto abierto): en este ejercicio **no hace falta**;   
  no lo resuelvas todavía. Si necesitas comprobar algo del vídeo en los tests,  
  hazlo con ffmpeg.                                                             
  - **Tests**: `tests/test_video_resize.py` (service) y                         
  `tests/test_api_video.py` (endpoint), con vídeos sintéticos cortos (`testsrc` 
  + `sine`), nunca con Big Buck Bunny.                                          
  - Añade el endpoint a la tabla de endpoints del `README.md`.                  
  - Nada más: no adelantes otros ejercicios ni toques la P1.                    
                                                                                
  ## 3. Verificación                                                            
                                                                                
  1. `python -m pytest -v` y `flake8 app services tests`: enséñame el resumen.  
  2. **En local**, con la API arrancada (`uvicorn app.main:app --reload`):      
     ```bash                                                                    
     curl -s -o media/bbb_20s_640x360.mp4 -F "file=@media/bbb_20s.mp4" -F       
  width=640 -F height=360 http://localhost:8000/video/resize                    
     ffprobe -v error -select_streams v:0 -show_entries                         
  stream=codec_name,width,height,pix_fmt -of default=nw=1                       
  media/bbb_20s_640x360.mp4                                                     
     ```                                                                        
     Hazlo también con una reducción (por ejemplo 160x90) y con un caso de      
  error (un `width` impar → 422 y un `.txt` → 400).                             
  3. **En Docker** (Docker Desktop está abierto): `docker compose up --build    
  -d`, los mismos `curl` contra el contenedor, `docker compose logs ffmpeg`     
  para ver que el trabajo lo ha hecho el worker, y `docker compose down`. Si    
  Alpine no tuviera `libx264`, para y dímelo antes de cambiar nada.             
  4. Dime qué captura tengo que hacer de `/docs` y dónde guardarla              
  (`screenshots/s2/ex2_...png`).                                                
                                                                                
  ## 4. EXPLÍCAMELO TODO (esto es lo más importante)                            
                                                                                
  Como si fueras mi profe:                                                      
                                                                                
  - Qué es la resolución de un vídeo y qué hace el filtro `scale` (y `setsar`,  
  si lo usas). Qué pasa con la relación de aspecto.                             
  - Cada argumento del comando de ffmpeg que montas, y por qué hay que          
  **recodificar** (no se puede cambiar la resolución con `-c copy`).            
  - Por qué ancho y alto tienen que ser pares con H.264 y `yuv420p` (enlázalo   
  con el submuestreo de croma 4:2:0).                                           
  - Qué hace `libx264` y qué hace el audio (por qué AAC y no copiarlo tal       
  cual).                                                                        
  - Cómo viaja la petición por el router, el service, `run_ffmpeg` y el worker  
  de Docker.                                                                    
  - 2-3 preguntas que me podría hacer el profe, con sus respuestas.             
                                                                                
  ## 5. Git                                                                     
                                                                                
  Commits pequeños con el formato de `CLAUDE.md` (por ejemplo `feat(services):  
  add video resize with ffmpeg`, `feat(api): add POST /video/resize`, `test:    
  ...`, `docs: ...`). No hagas push.                                            
                                                                                
  ## 6. PROMPTS.md                                                              
                                                                                
  Debajo de lo del ejercicio 1, añade `## Ejercicio 2 – Resolución` con las     
  mismas secciones que el 1:                                                    
                                                                                
  - **Prompt**: este prompt entero, literal, en un bloque `~~~~markdown`.       
  - **Log del agente**: enlace a `agent_logs/ex2_resolution.md` (lo exporto     
  yo).                                                                          
  - **Qué hizo la IA**: resumen corto tuyo.                                     
  - **Qué tuve que arreglar a mano**: vacío, lo relleno yo.                     
  - **Cómo lo he verificado**: los comandos de la sección 3 con su output real. 
                                                                                
  ## 7. Si algo no está claro                                                   
                                                                                
  Pregúntame antes de inventártelo.                                             

⏺ Empiezo leyendo el repo para seguir las convenciones existentes.

  Read 1 file, ran 6 shell commands (ctrl+o to expand)
  ⎿  4 skills available

⏺ Ya tengo leído el repo (router image.py, ffmpeg_runner, tests, Docker). Ahora
  miro cómo está el ejercicio 1 en PROMPTS.md para copiar el formato, y después
  escribo el service.

  Ran 1 shell command (ctrl+o to expand)

⏺ Ya leí todo; mido cuánto tarda libx264 por resolución para fijar un
  width/height máximo que entre en los 30 s del worker. La prueba de recorte va
  al scratchpad, fuera de media/. · summary

  Ran 1 shell command (ctrl+o to expand)

⏺ Con un solo hilo, 1920x1080 tarda unos 16 s en el Mac, así que fijo Full HD
  como máximo y compruebo en Docker que también cabe en 30 s. Después escribo el
  service. · summary

⏺ Write(services/video_resize.py)
  ⎿  Wrote 124 lines to services/video_resize.py
       1 """Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg
         ``. S2, ex2.
       2 
       3 La salida es SIEMPRE un MP4 de exactamente ``width`` x ``height`
         ` píxeles,
       4 con vídeo H.264 (``libx264``, ``yuv420p``) y, si la entrada tien
         e audio, el
       5 primer audio recodificado a AAC.
       6 
       7 Relación de aspecto: el filtro ``scale=W:H`` estira el vídeo a e
     … +118 lines (~5 KB) (ctrl+o to expand)

⏺ Ahora el router:

⏺ Write(app/routers/video.py)
  ⎿  Wrote 163 lines to app/routers/video.py
       1 """Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize``.
       2 
       3 Aquí irán todos los endpoints de vídeo del S2. Igual que ``image
         .py``, el
       4 router no monta comandos de ffmpeg (eso es ``services/video_resi
         ze.py``):
       5 
       6 1. Lee la subida; si está vacía -> 400.
       7 2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombr
         e fijo.
     … +156 lines (ctrl+o to expand)

⏺ Update(app/main.py)
  ⎿  Added 1 line, removed 1 line
      25  from fastapi import FastAPI
      26 
      27  from app.limites import LimiteCuerpo
      28 -from app.routers import battle, color, image, jpeg             
      28 +from app.routers import battle, color, image, jpeg, video      
      29 
      30  # Instancia principal de la aplicación. uvicorn busca esta vari
          able
      31  # cuando le decimos "app.main:app" (paquete app -> módulo main 
          -> variable

⏺ Update(app/main.py)
  ⎿  Added 2 lines
      80  app.include_router(image.router)
      81  app.include_router(jpeg.router)
      82  app.include_router(battle.router)
      83 +# S2 (MPEG-4 Lab): endpoints de vídeo, a partir del ex2.       
      84 +app.include_router(video.router)                               

⏺ Update(app/main.py)
  ⎿  Added 1 line
       8  - ``/image/...`` -> ``app/routers/image.py``
       9  - ``/jpeg/...``  -> ``app/routers/jpeg.py``
      10  - ``/battle``    -> ``app/routers/battle.py`` (ejercicio 6)
      11 +- ``/video/...`` -> ``app/routers/video.py`` (S2, desde el ex2)
      12 
      13  Para arrancarla en local (desde la raíz del repo)::
      14 

⏺ Ahora escribo en tests/helpers.py funciones que generan y verifican vídeos con
  run_ffmpeg, para que los tests de endpoint también pasen en docker compose 
  run api pytest, donde el trabajo lo hace el worker. · summary

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && cat >> tests/helpers.py <<'EOF'…)
  ⎿  """Funciones de ayuda para los tests de los endpoints (ejercicio 7).

     Van aquí y no en conftest.py porque conftest.py es para fixtures: pyte
     … +20 lines (ctrl+o to expand)
  ⎿  Updated tests/helpers.py +85
      11 
      12  from PIL import Image
      13 
      14 +from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir
         +, run_ffmpeg                                                   
      15 
      16 +                                                               
      17  def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> b
          ytes:
      18      """Guarda una imagen de Pillow en memoria y devuelve sus by
          tes, para
      19      subirla en un test como si fuera un archivo.
     ...
       28      buffer = BytesIO()
       29      img.save(buffer, format=formato)
       30      return buffer.getvalue()
       31 +                                                              
       32 +                                                              
       33 +# --- S2, ex2: vídeos sintéticos -----------------------------
          +----------------                                              
       34 +#                                                             
       35 +# Los tests NUNCA usan Big Buck Bunny: generan vídeos pequeños
          + con las                                                      
       36 +# fuentes "lavfi" de ffmpeg (testsrc = carta de ajuste con un 
          +contador,                                                     
       37 +# sine = un pitido). Todo pasa por run_ffmpeg, así que funcion
          +a igual en                                                    
       38 +# local que dentro de "docker compose run api pytest" (allí la
          + API no tiene                                                 
       39 +# ffmpeg y lo hace el worker, por eso las rutas salen de ffmpe
          +g_work_dir).                                                  
       40 +# Fuentes:                                                    
       41 +#   - testsrc: https://ffmpeg.org/ffmpeg-filters.html#allrgb_0
          +02c-allyuv_002c-color_002c-colorchart_002c-colorspectrum_002c-
          +haldclutsrc_002c-nullsrc_002c-pal75bars_002c-pal100bars_002c-r
          +gbtestsrc_002c-smptebars_002c-smptehdbars_002c-testsrc_002c-te
          +stsrc2_002c-yuvtestsrc                                        
       42 +#   - sine: https://ffmpeg.org/ffmpeg-filters.html#sine       
       43 +#   - lavfi: https://ffmpeg.org/ffmpeg-devices.html#lavfi     
       44 +                                                              
       45 +                                                              
       46 +def generar_video(ancho: int = 64, alto: int = 48, segundos: i
          +nt = 1,                                                       
       47 +                  audio: bool = True) -> bytes:               
       48 +    """Genera un MP4 sintético (H.264 y, si ``audio``, AAC) y 
          +devuelve sus                                                  
       49 +    bytes.                                                    
       50 +                                                              
       51 +    Args:                                                     
       52 +        ancho: Ancho en píxeles.                              
       53 +        alto: Alto en píxeles.                                
       54 +        segundos: Duración.                                   
       55 +        audio: Si lleva una pista de audio (un seno de 440 Hz)
          +.                                                             
       56 +                                                              
       57 +    Returns:                                                  
       58 +        Los bytes del MP4.                                    
     … +55 lines (ctrl+o to expand)

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && python - <<'EOF'
      p="tests/helpers.py"…)
  ⎿  41:#   - testsrc (fuentes de vídeo):
     42-#     https://ffmpeg.org/ffmpeg-filters.html#Video-Sources
  ⎿  Updated tests/helpers.py +2 -1
      38  # local que dentro de "docker compose run api pytest" (allí la 
          API no tiene
      39  # ffmpeg y lo hace el worker, por eso las rutas salen de ffmpeg
          _work_dir).
      40  # Fuentes:
      41 -#   - testsrc: https://ffmpeg.org/ffmpeg-filters.html#allrgb_00
         -2c-allyuv_002c-color_002c-colorchart_002c-colorspectrum_002c-ha
         -ldclutsrc_002c-nullsrc_002c-pal75bars_002c-pal100bars_002c-rgbt
         -estsrc_002c-smptebars_002c-smptehdbars_002c-testsrc_002c-testsr
         -c2_002c-yuvtestsrc                                             
      41 +#   - testsrc (fuentes de vídeo):                              
      42 +#     https://ffmpeg.org/ffmpeg-filters.html#Video-Sources     
      43  #   - sine: https://ffmpeg.org/ffmpeg-filters.html#sine
      44  #   - lavfi: https://ffmpeg.org/ffmpeg-devices.html#lavfi
      45 

⏺ Ahora los tests del service:

⏺ Write(tests/test_video_resize.py)
  ⎿  Wrote 178 lines to tests/test_video_resize.py
       1 """Tests de services.video_resize (S2, ex2: cambiar la resolució
         n).
       2 
       3 Dos tipos, como en ``test_resize.py``:
       4 
       5 - **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE q
         ué comando
       6   de ffmpeg se monta, sin necesitar ffmpeg.
       7 - **Con ffmpeg de verdad** (skip si no está instalado): generan
         vídeos
     … +171 lines (ctrl+o to expand)

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && sed -i ''
      's/test_sin_setsar_el_vidrio_no_se_veria_deformado(video_con_au…)
  ⎿  130:def test_sin_setsar_el_video_no_se_veria_deformado(video_con_audio
     ,
     131-                                                    tmp_path):
     … +3 lines (ctrl+o to expand)
  ⎿  Updated tests/test_video_resize.py +2 -2
      127 
      128 
      129  @hay_ffmpeg
      130 -def test_sin_setsar_el_vidrio_no_se_veria_deformado(video_con_
          -audio,                                                        
      131 -                                                     tmp_path)
          -:                                                             
      130 +def test_sin_setsar_el_video_no_se_veria_deformado(video_con_a
          +udio,                                                         
      131 +                                                    tmp_path):
      132      """Por qué hace falta ``setsar=1``: con solo ``scale``, 64
           x48 (4:3) ->
      133      64x64 deja el SAR en 4:3, así el reproductor lo vuelve a m
           ostrar en
      134      4:3 (DAR 4:3) y no del tamaño pedido. Con setsar=1, DAR =
           1:1."""

⏺ Los 13 pasan, también el que demuestra que sin setsar el SAR queda en 4:3.
  Ahora los tests del endpoint:

⏺ Write(tests/test_api_video.py)
  ⎿  Wrote 156 lines to tests/test_api_video.py
       1 """Tests de POST /video/resize (S2, ex2).
       2 
       3 Como en ``test_api_image.py``:
       4 
       5 - **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en lo
         cal usan el
       6   ffmpeg instalado; dentro de ``docker compose run api pytest``
         el vídeo
       7   sintético, el resize y las comprobaciones los hace el contened
         or de
     … +149 lines (ctrl+o to expand)

  Ran 1 shell command · 1 failed (ctrl+o to expand)

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && python - <<'EOF'
      import re…)
  ⎿  FLAKE8-OK
  ⎿  Updated services/video_resize.py +2 -1
      28 
      29  Fuentes:
      30      - Filtro ``scale``: https://ffmpeg.org/ffmpeg-filters.html#
          scale-1
      31 -    - Filtro ``setsar``: https://ffmpeg.org/ffmpeg-filters.html
         -#setdar_002c-setsar                                            
      31 +    - Filtro ``setsar``:                                       
      32 +      https://ffmpeg.org/ffmpeg-filters.html#setdar_002c-setsar
      33      - Opción ``-map`` (y el ``?`` para que sea opcional):
      34        https://ffmpeg.org/ffmpeg.html#Advanced-options
      35      - Stream copy y por qué no se puede filtrar:
  ⎿  Updated tests/test_api_video.py +2 -2
      41      return generar_video(64, 48, audio=True)
      42 
      43 
      44 -# --- Con ffmpeg de verdad ------------------------------------
         -------------------                                             
      44 +# --- Con ffmpeg de verdad ------------------------------------
         +----------------                                               
      45 
      46  @pytest.mark.parametrize("ancho, alto", [(32, 24), (128, 96), (
          160, 90)])
      47  def test_resize_devuelve_mp4_del_tamano_pedido(client, mp4_con_
          audio,
     ...
      76      assert "no es un vídeo" in r.json()["detail"]
      77 
      78 
      79 -# --- Sin ffmpeg (validación y errores) -----------------------
         --------------------                                            
      79 +# --- Sin ffmpeg (validación y errores) -----------------------
         +----------------                                               
      80 
      81  def test_archivo_vacio_da_400(client):
      82      """Vacío -> 400 antes de llamar a ffmpeg."""
  ⎿  Updated tests/test_video_resize.py +3 -3
      101      assert "Invalid data found" in str(info.value)
      102 
      103 
      104 -# --- Con ffmpeg de verdad -----------------------------------
          --------------------                                           
      104 +# --- Con ffmpeg de verdad -----------------------------------
          +-----------------                                             
      105 
      106  @pytest.fixture
      107  def video_con_audio(tmp_path) -> Path:
     ...
      127 
      128 
      129  @hay_ffmpeg
      130 -def test_sin_setsar_el_video_no_se_veria_deformado(video_con_a
          -udio,                                                         
      131 -                                                    tmp_path):
      130 +def test_sin_setsar_el_video_no_se_veria_deformado(           
      131 +        video_con_audio, tmp_path):                           
      132      """Por qué hace falta ``setsar=1``: con solo ``scale``, 64
           x48 (4:3) ->
      133      64x64 deja el SAR en 4:3, así el reproductor lo vuelve a m
           ostrar en
      134      4:3 (DAR 4:3) y no del tamaño pedido. Con setsar=1, DAR =
           1:1."""

⏺ Ahora la suite completa:

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -v 2>&1
      | grep -E "video|pa…)  ⎿  tests/test_api_video.py::test_resize_devuelve_mp4_del_tamano_pedido[32
     -24] PASSED [ 14%]
     tests/test_api_video.py::test_resize_devuelve_mp4_del_tamano_pedido[12
     … +50 lines (ctrl+o to expand)
  ⎿  1 file changed (binary, mode only, too large, or hidden by a rule or 
     hook)
     .coverage
  ⎿  (timeout 10m)

⏺ Todo verde: 357 passed, 1 skipped (el de scikit-image de siempre) y 99,32 % de
  cobertura. Arreglo un detalle (el id del test con \x00 sale ilegible) y añado
  la fila al README.

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && python - <<'EOF'
      p="tests/test_video_resize.py"; s=open(p).read()…)
  ⎿  ...................................
        [100%]
     35 passed in 1.16s
  ⎿  Updated tests/test_video_resize.py +2 -1
      169 
      170 
      171  @hay_ffmpeg
      172 -@pytest.mark.parametrize("contenido", [b"esto no es un video",
          - b"\x00" * 64])                                               
      172 +@pytest.mark.parametrize("contenido", [b"esto no es un video",
          + b"\x00" * 64],                                               
      173 +                         ids=["texto", "ceros"])              
      174  def test_check_video_rechaza_lo_que_no_es_video(tmp_path, cont
           enido):
      175      """Texto o basura -> FFmpegError (el router da 400)."""
      176      entrada = tmp_path / "entrada"
  ⎿  Updated tests/test_api_video.py +2 -1
      66 
      67 
      68  @pytest.mark.parametrize("contenido", [b"esto no es un video",
      69 -                                       b"\x00" * 1000])        
      69 +                                       b"\x00" * 1000],        
      70 +                         ids=["texto", "ceros"])               
      71  def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verda
          d,
      72                                          contenido):
      73      """Texto o basura: ffmpeg no lo puede leer -> 400 (culpa de
          l
  ⎿  Updated README.md +1
      19  | `POST /image/chroma` | Pasa la imagen por 4:4:4, 4:2:2 o 4:2:
          0 (con ffmpeg) | imagen + `mode` | PNG |
      20  | `POST /jpeg/encode` | Nuestro mini-JPEG del S1 (en gris): tam
          año estimado y PSNR | imagen + `q` (1..100, por defecto 50) | J
          SON |
      21  | `POST /battle` | JPEG vs JPEG 2000 con un tamaño máximo: PSNR
           y SSIM de cada uno | imagen + `target_bytes` (500..20 000 000)
           | JSON |
      22 +| `POST /video/resize` | Cambia la resolución de un vídeo a `wi
         +dth`x`height` exactos (con ffmpeg; si la proporción cambia, se 
         +deforma) | vídeo (máx. 20 MB) + `width` (16..1920, par) + `heig
         +ht` (16..1080, par) | MP4 (H.264 + AAC) |                      
      23 
      24  La documentación interactiva (Swagger) está en **http://localho
          st:8000/docs**: desde ahí se puede probar todo sin escribir nin
          gún comando.
      25 

⏺ Hago los commits (uno por cambio lógico, añadiendo cada archivo por su
  nombre):

  Ran 1 shell command (ctrl+o to expand)

⏺ El código y los tests ya están en commits. Para la verificación con curl falta
  una cosa: en media/ solo está bbb.mp4 (320x180, 62 MB, ~10 min). No existe
  media/bbb_20s.mp4.

⏺ Answered Claude's questions:
  ⎿  · media/bbb_20s.mp4 no existe todavía (solo está media/bbb.mp4, 320x180, 62
     MB). ¿Cómo hago el recorte de 20 s para la verificación? → Primeros 20 s, 
     -c copy (Recommended)

  Ran 1 shell command (ctrl+o to expand)

⏺ Ya está el recorte (2,05 MB, ignorado por git). Arranco la API en local en
  segundo plano:

  Ran 2 shell commands (ctrl+o to expand)

⏺ Todo responde como se pide. Pruebo también el máximo (1920x1080) y que Big
  Buck Bunny entero da 413, y paro uvicorn:

  Ran 1 shell command (ctrl+o to expand)

⏺ Stop Task
  ⎿  cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
     it/P1---Ship-it-" && source .venv/bin/activate && exec uvicorn
     app.main:app --port 8000 · stopped

⏺ Ahora Docker. Primero construyo y miro si el ffmpeg de Alpine trae libx264 (si
  no, paro y te aviso):

  Ran 1 shell command (ctrl+o to expand)

⏺ Alpine sí trae libx264 y aac. Levanto los contenedores y repito los mismos
  curl:

  Ran 1 shell command (ctrl+o to expand)

⏺ En Docker, 1920x1080 agota el tiempo de 30 s, porque este worker tiene una
  sola CPU y es mucho más lento. Así que mis docstrings de Full HD son falsos;
  voy a medir con qué tamaños sí cabe, tras esperar a que el worker termine el
  trabajo abandonado. · summary

  Ran 1 shell command (ctrl+o to expand)

⏺ (El 422 es un fallo de mi bucle en zsh, que no separa "960 540". No es de la
  API.) Dato útil: en el worker, 1920x1080 tarda 59 s. Repito el bucle bien:

  Ran 1 shell command (ctrl+o to expand)

⏺ Medido en Docker con un worker de 1 CPU, 1280x720 tarda unos 27 s y 1920x1080
  llega a 59 s y da error 500; te pido que decidas si 1280x720 es el límite. 
  · summary

⏺ Answered Claude's questions:
  ⎿  · En Docker (worker con 1 CPU, espera de 30 s), el recorte de 20 s de BBB 
     tarda 16,6 s a 960x540, 26,7 s a 1280x720 y 59 s a 1920x1080 (da 500 por 
     timeout). ¿Qué hago con el máximo de width/height? → Máximo 960x540

⏺ Cambio el máximo a 960x540 en el router, sus docstrings, los tests y el
  README:

  Read 1 file, ran 1 shell command (ctrl+o to expand)

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && python - <<'EOF'
      p="app/routers/video.py"; s=open(p).read()…)
  ⎿  FLAKE8-OK
     ---------------------------------------------------------
     TOTAL                         735      5    99%
     … +2 lines (ctrl+o to expand)
  ⎿  Updated app/routers/video.py +14 -12
      18    probar se usa un recorte de 20 s (``media/bbb_20s.mp4``, ~2 M
          B), que es
      19    también el vídeo con el que trabaja el resto del S2.
      20  - **30 s de espera al worker** (``FFMPEG_TIMEOUT``) por cada ej
          ecución de
      21 -  ffmpeg. Con el recorte de 20 s (320x180), incluso la salida m
         -ás grande                                                      
      22 -  permitida (1920x1080) se codifica en menos tiempo con 1 CPU. 
      21 +  ffmpeg. Por eso la salida es como mucho 960x540 (ver ``ANCHO_
         +MAX`` y                                                        
      22 +  ``ALTO_MAX``): es lo más grande que, con el recorte de 20 s, 
         +se codifica                                                    
      23 +  con holgura en el contenedor de FFmpeg (1 CPU).              
      24  - Como mucho ``MAX_PESADAS`` peticiones pesadas a la vez (503 s
          i no).
      25 
      26  ``comprobar_pixeles`` (el límite de 4 megapíxeles de las imágen
          es) no se
      27  usa: Pillow no abre un vídeo, así que no haría nada. El tamaño
          de SALIDA
      27 -está limitado por ``width`` <= 1920 y ``height`` <= 1080.      
      28 +está limitado por ``width`` <= 960 y ``height`` <= 540.        
      29 
      30  Fuentes:
      31      - Request Forms and Files:
     ...
      70  }
      71 
      72  # Límites de ancho y alto. Mínimo 16: menos no tiene sentido pa
          ra ver un
      72 -# vídeo. Máximo Full HD (1920x1080): medido en el ex2, el recor
         -te de 20 s                                                     
      73 -# de Big Buck Bunny a 1920x1080 tarda ~16 s con un solo hilo, d
         -entro de los                                                   
      74 -# 30 s de espera al worker (que tiene 1 CPU).                  
      75 -ANCHO_MIN, ANCHO_MAX = 16, 1920                                
      76 -ALTO_MIN, ALTO_MAX = 16, 1080                                  
      73 +# vídeo. Máximo 960x540 (qHD, 16:9 como Big Buck Bunny), por lo
         +s 30 s de                                                      
      74 +# espera al worker. Medido en el ex2 con docker compose (worker
         + con 1 CPU)                                                    
      75 +# y media/bbb_20s.mp4: 640x360 -> 6,6 s; 960x540 -> 16,6 s;    
      76 +# 1280x720 -> 26,7 s (demasiado justo); 1920x1080 -> 59 s (daba
         + 500).                                                         
      77 +ANCHO_MIN, ANCHO_MAX = 16, 960                                 
      78 +ALTO_MIN, ALTO_MAX = 16, 540                                   
      79 
      80 
      81  def _error_500(error: Exception) -> HTTPException:
     ...
      105                                                   "(MP4, MKV, M
           OV...).")],
      106      width: Annotated[int, Form(ge=ANCHO_MIN, le=ANCHO_MAX, mul
           tiple_of=2,
      107                                 description="Ancho de salida en
            píxeles, "
      106 -                                           "par (16..1920).")]
          -,                                                             
      108 +                                           "par (16..960).")],
      109      height: Annotated[int, Form(ge=ALTO_MIN, le=ALTO_MAX, mult
           iple_of=2,
     … +16 lines (ctrl+o to expand)
  ⎿  Updated tests/test_api_video.py +5 -5
      91      (640, 361),       # alto impar
      92      (14, 360),        # ancho < 16
      93      (640, 14),        # alto < 16
      94 -    (1922, 360),      # ancho > 1920                           
      95 -    (640, 1082),      # alto > 1080                            
      94 +    (962, 360),       # ancho > 960                            
      95 +    (640, 542),       # alto > 540                             
      96      ("ancho", 360),   # no es un número
      97  ])
      98  def test_tamano_invalido_da_422(client, width, height):
     ...
      110 
      111 
      112  def test_limites_del_rango_se_aceptan(client, monkeypatch):
      113 -    """16x16 y 1920x1080 son válidos (llegan al service)."""  
      113 +    """16x16 y 960x540 son válidos (llegan al service)."""    
      114      pedidos = []
      115      monkeypatch.setattr("app.routers.video.check_video", lambd
           a e: None)
      116 
     ...
      119          salida.write_bytes(b"mp4")
      120 
      121      monkeypatch.setattr("app.routers.video.resize_video", resi
           ze_falso)
      122 -    for w, h in [(16, 16), (1920, 1080)]:                     
      122 +    for w, h in [(16, 16), (960, 540)]:                       
      123          assert _subir(client, b"video", w, h).status_code == 2
           00
      124 -    assert pedidos == [(16, 16), (1920, 1080)]                
      124 +    assert pedidos == [(16, 16), (960, 540)]                  
      125 
      126 
      127  @pytest.mark.parametrize("error, texto", [
  ⎿  Updated README.md +1 -1
      19  | `POST /image/chroma` | Pasa la imagen por 4:4:4, 4:2:2 o 4:2:
          0 (con ffmpeg) | imagen + `mode` | PNG |
      20  | `POST /jpeg/encode` | Nuestro mini-JPEG del S1 (en gris): tam
          año estimado y PSNR | imagen + `q` (1..100, por defecto 50) | J
          SON |
      21  | `POST /battle` | JPEG vs JPEG 2000 con un tamaño máximo: PSNR
           y SSIM de cada uno | imagen + `target_bytes` (500..20 000 000)
           | JSON |
      22 -| `POST /video/resize` | Cambia la resolución de un vídeo a `wi
         -dth`x`height` exactos (con ffmpeg; si la proporción cambia, se 
         -deforma) | vídeo (máx. 20 MB) + `width` (16..1920, par) + `heig
         -ht` (16..1080, par) | MP4 (H.264 + AAC) |                      
      22 +| `POST /video/resize` | Cambia la resolución de un vídeo a `wi
         +dth`x`height` exactos (con ffmpeg; si la proporción cambia, se 
         +deforma) | vídeo (máx. 20 MB) + `width` (16..960, par) + `heigh
         +t` (16..540, par) | MP4 (H.264 + AAC) |                        
      23 
      24  La documentación interactiva (Swagger) está en **http://localho
          st:8000/docs**: desde ahí se puede probar todo sin escribir nin
          gún comando.
      25 
  ⎿  … +1 file changed
     .coverage
  ⎿  (timeout 10m)

⏺ Las pruebas pasan y flake8 está limpio. Ahora repito todo en Docker desde
  cero, con la imagen reconstruida, incluidos los curl, el nuevo máximo, los
  logs del worker y docker compose run --rm api pytest. · summary

  Ran 2 shell commands (ctrl+o to expand)

⏺ Los 330 tests pasan en Docker (28 omitidos por falta de ffmpeg en el
  contenedor de la API, lo cual es esperado). Ahora hago commit del cambio de
  máximo y escribo PROMPTS.md. · summary

  Ran 1 shell command (ctrl+o to expand)

⏺ Bash(cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship
      it/P1---Ship-it-" && cat >> PROMPTS.md <<'PROMPTS_EOF'…)
  ⎿  3964def docs: add S2 ex2 prompt and verification to PROMPTS.md
     ee71d66 fix: cap /video/resize at 960x540 to fit the worker timeout
     526ccdf docs: add POST /video/resize to README
     … +5 lines (ctrl+o to expand)
  ⎿  Updated PROMPTS.md +190
      2291  (Docker Desktop estaba cerrado: "docker compose up --build" y
      2292   "docker compose run --rm api pytest" NO se han ejecutado)
      2293  ```
      2294 +                                                             
      2295 +## Ejercicio 2 – Resolución                                  
      2296 +                                                             
      2297 +### Prompt                                                   
      2298 +                                                             
      2299 +~~~~markdown                                                 
      2300 +# S2 "MPEG-4 Lab" – Ejercicio 2: cambiar la resolución de un 
           +vídeo                                                        
      2301 +                                                             
      2302 +Hola! Seguimos con el S2 en este repo. Lee primero `CLAUDE.md
           +` (arquitectura, cómo se llama a FFmpeg, convenciones, tests,
           + git y registro) y síguelo en todo. Ignora las ramas `ex1-sin
           +-contexto` y `ex1-con-contexto`: eran una prueba del ejercici
           +o 1 y no se van a usar.                                      
      2303 +                                                             
      2304 +## 1. Enunciado del ejercicio 2                              
      2305 +                                                             
      2306 +> **Resolution.** Create an endpoint to change the resolution
           + of Big Buck Bunny (FFmpeg in the backend). Free interpretati
           +on: output as you want.                                      
      2307 +> Deliver: endpoint + prompt in PROMPTS.md                   
      2308 +                                                             
      2309 +## 2. Qué quiero que hagas                                   
      2310 +                                                             
      2311 +`POST /video/resize`, en un router nuevo `app/routers/video.p
           +y` (prefix `/video`, tag `video`; ahí irán también los endpoi
           +nts de vídeo de los siguientes ejercicios) y un service nuevo
           + `services/video_resize.py`.                                 
      2312 +                                                             
      2313 +- **Entrada** (`multipart/form-data`): el vídeo, `width` y `h
           +eight` (enteros, pares, con un mínimo y un máximo razonables;
           + fuera de rango o impar → 422 con la validación de FastAPI). 
      2314 +- **Salida**: un MP4 con exactamente ese tamaño, vídeo H.264 
           +(`libx264`, `yuv420p`) y, si el vídeo de entrada tiene audio,
           + el audio en AAC. Si la proporción pedida no es la del origin
           +al, el vídeo se deforma: es lo que se pide y está bien, pero 
           +déjalo explicado en el docstring.                            
      2315 +- **Errores**: archivo vacío o que no es un vídeo → 400; fall
           +o de ffmpeg o del worker → 500 (como en `image.py`).         
      2316 +- **Límites** (punto abierto de `CLAUDE.md`, ya decidido): **
           +no se cambian**. Se mantienen los 20 MB por petición y los 30
           + s de espera al worker. Para probar con Big Buck Bunny usaré 
           +un recorte de 20 s (`media/bbb_20s.mp4`, ~2 MB), que es tambi
           +én el vídeo con el que trabaja el resto del S2. Explícalo en 
           +el docstring del router.                                     
      2317 +- **ffprobe** (el otro punto abierto): en este ejercicio **no
           + hace falta**; no lo resuelvas todavía. Si necesitas comproba
           +r algo del vídeo en los tests, hazlo con ffmpeg.             
      2318 +- **Tests**: `tests/test_video_resize.py` (service) y `tests/
           +test_api_video.py` (endpoint), con vídeos sintéticos cortos (
           +`testsrc` + `sine`), nunca con Big Buck Bunny.               
      2319 +- Añade el endpoint a la tabla de endpoints del `README.md`. 
      2320 +- Nada más: no adelantes otros ejercicios ni toques la P1.   
      2321 +                                                             
      2322 +## 3. Verificación                                           
      2323 +                                                             
      2324 +1. `python -m pytest -v` y `flake8 app services tests`: enséñ
           +ame el resumen.                                              
      2325 +2. **En local**, con la API arrancada (`uvicorn app.main:app 
           +--reload`):                                                  
      2326 +   ```bash                                                   
      2327 +   curl -s -o media/bbb_20s_640x360.mp4 -F "file=@media/bbb_2
           +0s.mp4" -F width=640 -F height=360 http://localhost:8000/vide
           +o/resize                                                     
      2328 +   ffprobe -v error -select_streams v:0 -show_entries stream=
           +codec_name,width,height,pix_fmt -of default=nw=1 media/bbb_20
           +s_640x360.mp4                                                
      2329 +   ```                                                       
      2330 +   Hazlo también con una reducción (por ejemplo 160x90) y con
           + un caso de error (un `width` impar → 422 y un `.txt` → 400).
     … +153 lines (ctrl+o to expand)

⏺ Ya está el ejercicio 2: POST /video/resize funciona en local y en Docker,
  todos los tests pasan y hay 6 commits sin push. Tuve que cambiar una cosa
  respecto a mi primer plan: el tamaño máximo. Lo había puesto en 1920x1080,
  pero en Docker eso tardaba 59 s y daba 500. Con lo que elegiste, ahora el
  máximo es 960x540.

  Resultado

  - Tests: python -m pytest -v da 357 passed, 1 skipped (el de scikit-image de
    siempre), con 99,32 % de cobertura; los dos archivos nuevos están al 100 %.
    flake8 app services tests no da ningún error.
  - En local: 640x360 y 160x90 salen en H.264, yuv420p, con el tamaño exacto y
    el audio en AAC. Un width=641 da 422, un .txt da 400 y Big Buck Bunny entero
    (62 MB) da 413.
  - En Docker: Alpine sí trae libx264 y aac. Con los mismos curl sale lo mismo
    (640x360 tarda 7,7 s, 160x90 1,7 s y 960x540 17 s). docker compose logs 
    ffmpeg enseña cada trabajo hecho por el worker. docker compose run --rm api 
    pytest da 330 passed, 28 skipped: los skips son los tests que necesitan
    ffmpeg dentro del contenedor de la API, que no lo tiene. Al final hice
    docker compose down.
  - PROMPTS.md: sección ## Ejercicio 2 – Resolución con el prompt literal, todo
    este output y "Qué tuve que arreglar a mano" vacío.

  Cosas que debes saber:
  - Recorte de 20 s: media/bbb_20s.mp4 no existía. Con tu OK lo hice con -t 20 
    -c copy (2,05 MB). Git lo ignora.
  - Cambio de máximo: está en un commit aparte (fix:), así que se ve en el
    historial.
  - Una imagen PNG o JPG probablemente pasaría como "vídeo". ffmpeg la lee como
    un vídeo de un fotograma y saldría un MP4 de un fotograma con 200. No lo he
    probado ni lo he cambiado.
  - El worker se queda ocupado tras un timeout. Cuando la API da 500 por tiempo,
    el worker sigue hasta acabar el trabajo (el de 1920x1080 siguió 59 s).
    Mientras tanto, las demás peticiones hacen cola. Esto ya pasaba en la P1 y
    no lo he tocado.
  - Arranqué uvicorn sin --reload. Para la prueba da igual.

  Captura de /docs

  Con la API en marcha, abre http://localhost:8000/docs y despliega video → POST
  /video/resize. Pulsa Try it out, sube media/bbb_20s.mp4 con width=640 y
  height=360 y pulsa Execute. Haz la captura cuando se vean el formulario, el
  200, content-type: video/mp4 y el enlace Download file. Guárdala como
  screenshots/s2/ex2_docs_video_resize.png.

  ---

  Explicación

  1. Resolución, scale y setsar

  La resolución es cuántos píxeles tiene cada fotograma: ancho x alto. BBB es
  320x180, es decir, 57.600 píxeles por fotograma y 24 fotogramas por segundo.
  El filtro scale=W:H remuestrea cada fotograma a ese tamaño. Por defecto usa
  interpolación bicúbica: al ampliar se inventan píxeles intermedios y al
  reducir se promedian.

  La relación de aspecto depende de dos números:
  - El SAR (sample aspect ratio) es la forma de cada píxel.
  - El DAR (display aspect ratio) es la forma con la que el reproductor muestra
    el vídeo: DAR = (W/H)·SAR.

  Si pides 64x64 a partir de un 64x48 (4:3), scale "te protege": pone SAR 4:3
  para que el DAR siga siendo 4:3. Entonces el reproductor lo estira y lo enseña
  igual que antes. setsar=1 obliga a que los píxeles sean cuadrados, y así el
  vídeo se ve del tamaño que pediste: deformado, que es lo que pide el
  ejercicio. Hay un test que lo demuestra: sin setsar sale SAR 4:3 DAR 4:3 y con
  setsar sale SAR 1:1 DAR 1:1.

  2. El comando, argumento a argumento

  ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -vf scale=W:H,setsar=1 -c:v 
  libx264 -pix_fmt yuv420p -c:a aac salida.mp4

  ┌──────────────────────┬──────────────────────────────────────────────────┐
  │      Argumento       │                     Qué hace                     │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -y                   │ Sobrescribe la salida si ya existe               │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -i entrada           │ Archivo de entrada; ffmpeg reconoce el formato   │
  │                      │ por el contenido, sin extensión                  │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -map 0:v:0           │ Coge el primer stream de vídeo                   │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -map 0:a:0?          │ Coge el primer audio si existe; el ? evita el    │
  │                      │ error cuando no hay                              │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -vf                  │ Cadena de filtros: escala y deja los píxeles     │
  │ scale=W:H,setsar=1   │ cuadrados                                        │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -c:v libx264         │ Codifica el vídeo en H.264 con x264              │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -pix_fmt yuv420p     │ Croma 4:2:0 de 8 bits: lo reproduce cualquier    │
  │                      │ navegador o móvil                                │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ -c:a aac             │ Codifica el audio en AAC                         │
  ├──────────────────────┼──────────────────────────────────────────────────┤
  │ salida.mp4           │ La extensión hace que el contenedor sea MP4      │
  └──────────────────────┴──────────────────────────────────────────────────┘

  Antes de eso, check_video ejecuta ffmpeg -v error -i entrada -map 0:v:0 
  -frames:v 1 -f null -. Decodifica un solo fotograma y lo tira: si ffmpeg no
  puede, no es un vídeo y la API responde 400.

  Por qué no sirve -c copy: copy mueve los paquetes comprimidos sin abrirlos. El
  bitstream H.264 lleva el tamaño grabado en su cabecera (el SPS), y toda la
  predicción (los vectores de movimiento y los residuos DCT de cada macrobloque
  de 16x16) está hecha sobre esa rejilla de píxeles. Para cambiar el tamaño hay
  que decodificar a píxeles, filtrar y volver a codificar. Por eso ffmpeg no
  deja combinar filtros con copy.

  3. Por qué ancho y alto pares

  En yuv420p, la luma (Y) va a resolución completa, pero U y V van a la mitad en
  ancho y en alto: hay un color para cada bloque de 2x2 píxeles, como el 4:2:0
  del S1. Con un ancho de 641 el plano de croma tendría 320,5 muestras, y eso no
  existe.

  En H.264 además se codifica en macrobloques de 16x16 y el sobrante se
  "recorta" con el cropping del SPS. En 4:2:0 ese recorte solo se puede expresar
  en unidades de 2 píxeles. Por eso libx264 se niega con un tamaño impar (hay
  un test que lo comprueba) y la API lo para antes con multiple_of=2, que da
  422.

  4. libx264 y el audio

  x264 es el codificador libre de H.264: estima el movimiento entre fotogramas,
  aplica la transformada entera (la "DCT" de H.264), cuantiza y comprime con
  CABAC. Usamos sus valores por defecto: CRF 23, que mantiene una calidad
  constante y deja variar el bitrate, y preset medium, el equilibrio entre
  velocidad y compresión.

  Audio: el audio no depende de la resolución, así que se podría copiar. Al
  recodificar a AAC, la salida siempre es compatible con MP4 y con los
  navegadores, sea cual sea la entrada (por ejemplo, un MKV con Vorbis o PCM).
  El precio es una pequeña pérdida de generación, porque ya era AAC con pérdidas
  y se vuelve a comprimir.

  5. El viaje de la petición

  1. El middleware LimiteCuerpo corta lo que pase de 20 MB (413). Después,
     limitar_concurrencia deja pasar como mucho 4 peticiones pesadas a la vez
     (503).
  2. FastAPI valida el formulario: ge, le y multiple_of dan 422 sin ejecutar
     nada.
  3. El router (app/routers/video.py) mira si el archivo está vacío (400). Abre
     ffmpeg_work_dir() y escribe entrada con un nombre fijo.
  4. El service (services/video_resize.py) monta la lista de argumentos y llama
     a run_ffmpeg.
  5. run_ffmpeg mira FFMPEG_MODE:
     - En local hace subprocess.run.
     - En Docker escribe /data/jobs/<id>.job, con un argumento por línea. El
       worker lo reclama con mv, ejecuta ffmpeg -nostdin ... y deja .done o
       .err. Si en 30 s no hay respuesta, FFmpegTimeoutError → 500.
  6. El router lee salida.mp4 dentro del with y la devuelve como video/mp4. Al
     salir, la carpeta se borra.

  6. Preguntas que te podría hacer el profe

  - "¿Por qué hay dos trabajos por petición en los logs?" El primero, de 11
    argumentos, es check_video y el segundo, de 16, es el resize. Hace falta
    separarlos para distinguir quién tiene la culpa: si ffmpeg no puede leer el
    archivo, es del cliente (400); si falla al codificar, es nuestra (500). Con
    un solo comando, los dos errores serían iguales.
  - "¿Por qué el máximo es 960x540 y no Full HD?" Por el límite de 30 s de
    espera al worker, que tiene 1 CPU. Medido con el recorte de 20 s: 960x540
    tarda 17 s, 1280x720 tarda 26,7 s (demasiado justo) y 1920x1080 tarda 59 s
    (500). El coste de codificar crece más o menos con el número de píxeles.
  - "¿Ampliar a 640x360 mejora la calidad?" No. scale interpola: no aparece
    detalle que no estuviera en el original de 320x180. Por eso el MP4 de
    640x360 pesa 1,46 MB y no 4 veces más: x264 comprime bien una imagen "suave"
    que no tiene detalle nuevo.

✻ Baked for 11m 4s · done 4:27 PM