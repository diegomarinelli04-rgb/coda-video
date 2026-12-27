# Come si pubblicano i video di Diego (con Buffer)

Valido in qualsiasi chat. Il video si pubblica solo quando Diego lo approva e scrive "pubblicalo" (esce subito) oppure "mettilo in coda" (esce alle 13:00 del primo giorno libero).

## Dati fissi

- Buffer: organizzazione "My organization", id `6b1ecdb0165f42d624e61491`, fuso Europe/Rome.
- Canali (letti da `list_channels` il 13/12/2026; se uno non funziona, ricontrolla con `list_channels`):
  - Instagram **softisfaction** (ex turnthefatee, dal 27/12/2026): `6b1ed01fce80d47a499f6ef3`
  - TikTok **softisfaction** (ex turnthefate): `6b1ed04ece80d47a499f76e0`
  - YouTube **Softisfaction | Relaxing Videos** (ex Turn The Fate): `6b1ed14ece80d47a499f9992`
- Repository GitHub `diegomarinelli04-rgb/coda-video` (pubblico), da agganciare con `add_repo` e accesso push. Serve solo come appoggio, per dare a Buffer un link da cui scaricare il video.

> Dal 27/12/2026 questi tre canali sono solo per i video Softisfaction: vedi `categorie/06_softisfaction/SOFTISFACTION.md`. Niente storie horror o altri temi qui.

## Procedura

1. **Controlla il video**: MP4 verticale 9:16, da 3 secondi a 3 minuti, meno di 95 MB.
1b. **Versione per TikTok**: TikTok rovina la grana animata e le scene buie. Prepara sempre una copia pulita:
   `ffmpeg -i in.mp4 -vf "hqdn3d=10:8:40:40,unsharp=5:5:0.35,format=yuv420p" -c:v libx264 -preset slow -crf 18 -maxrate 14M -bufsize 28M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 192k -ar 48000 out_tiktok.mp4`
   Usala per il post TikTok; per Instagram e YouTube va bene l'originale.
2. **Caricalo su GitHub** in `video/AAAA-MM-GG-<nome>.mp4`, poi commit e push su `main`.
   Link pubblico: `https://raw.githubusercontent.com/diegomarinelli04-rgb/coda-video/main/video/<file>`
3. **Caricalo su Buffer** con `upload_asset` passando `url` = il link qui sopra. Se lo stato è "processing", controlla con `list_assets` finché non è "ready".
4. **Prepara il testo, uguale per tutti e tre i social**:
   - `text` = descrizione con hashtag (la stessa ovunque);
   - titolo breve per YouTube (max 100 caratteri) e per TikTok.
5. **Crea un post per ogni canale** con `create_post`, `schedulingType: "automatic"`, `assets: [{video: {id}}]`, e:
   - **Instagram**: `metadata.instagram = {type: "reel", shouldShareToFeed: true}`;
   - **TikTok**: `metadata.tiktok = {title}`;
   - **YouTube**: `metadata.youtube = {type: "short", title, categoryId: "22", madeForKids: false, privacy: "public"}`;
   - **niente etichetta AI** (`isAiGenerated` lasciato fuori o `false`): è una richiesta di Diego del 13/12/2026. Unica eccezione: un video fotorealistico che si possa scambiare per vero, o che imiti persone o fatti reali. In quel caso le regole delle piattaforme chiedono l'etichetta, e va chiesto prima a Diego.
6. **Quando esce**:
   - "pubblicalo" → `mode: "shareNow"`;
   - "mettilo in coda" → `mode: "customScheduled"` con `dueAt` alle 13:00 (+01:00 d'inverno, +02:00 d'estate) del primo giorno senza post programmati. Guarda i post programmati con `list_posts`, stato `scheduled`.
   - Il piano gratuito tiene al massimo 10 post programmati per canale.
7. **Avvisa Diego**: dove e quando esce il video, più gli eventuali errori.
