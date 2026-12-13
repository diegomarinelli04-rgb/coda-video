# Come si pubblicano i video di Diego (con Buffer)

Valido in qualsiasi chat. Il video si pubblica solo quando Diego lo approva e scrive "pubblicalo" (esce subito) oppure "mettilo in coda" (esce alle 13:00 del primo giorno libero).

## Dati fissi

- Buffer: organizzazione "My organization", id `6b1ecdb0165f42d624e61491`, fuso Europe/Rome.
- Canali: Instagram, TikTok e YouTube. Gli id si leggono con `list_channels` e non vanno mai inventati.
- Repository GitHub `diegomarinelli04-rgb/coda-video` (pubblico), da agganciare con `add_repo` e accesso push. Serve solo come appoggio, per dare a Buffer un link da cui scaricare il video.

## Procedura

1. **Controlla il video**: MP4 verticale 9:16, da 3 secondi a 3 minuti, meno di 95 MB.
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
   - se il video è fatto con l'AI, aggiungi `isAiGenerated: true` su tutti e tre.
6. **Quando esce**:
   - "pubblicalo" → `mode: "shareNow"`;
   - "mettilo in coda" → `mode: "customScheduled"` con `dueAt` alle 13:00 (+01:00 d'inverno, +02:00 d'estate) del primo giorno senza post programmati. Guarda i post programmati con `list_posts`, stato `scheduled`.
   - Il piano gratuito tiene al massimo 10 post programmati per canale.
7. **Avvisa Diego**: dove e quando esce il video, più gli eventuali errori.
