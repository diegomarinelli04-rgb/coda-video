# Come si pubblica il video del giorno

Istruzioni per l'attività programmata che ogni giorno, verso le 13:00 (ora di Roma), pubblica un video della coda.

## Formato della coda

Ogni video approvato da Diego è una cartella dentro `coda/`. Il nome della cartella comincia con un numero che decide l'ordine di uscita, per esempio `coda/001-moka/`.

Ogni cartella contiene:
- `video.mp4`: verticale 9:16, da 3 a 60 secondi, meno di 95 MB;
- `info.json`, con questi campi:

```json
{
  "titolo": "Perché il caffè sale nella moka? ☕",
  "descrizione": "Testo del post, con gli hashtag alla fine #perchefunziona #scienza",
  "piattaforme": ["instagram", "tiktok", "youtube"],
  "fatto_con_ai": false
}
```

Una cartella entra in `coda/` solo dopo che Diego ha approvato il video in chat.

## Procedura

1. Prendi la prima cartella di `coda/` in ordine alfabetico. Se `coda/` è vuota, non pubblicare niente e avvisa Diego che la coda è finita.
2. Il link pubblico del video è:
   `https://raw.githubusercontent.com/diegomarinelli04-rgb/coda-video/main/coda/<cartella>/video.mp4`
3. Pubblica con Windsor.ai (strumenti `mcp__Windsor_ai_for_Social_Media__*`), una piattaforma alla volta, solo su quelle elencate in `piattaforme`:
   - **instagram**: account `17841479859539604`, azione `create_video_post`, parametri `video_url` e `caption` = descrizione, `share_to_feed: true`; se `fatto_con_ai` è true, anche `is_ai_generated: true`.
   - **tiktok**: connector `tiktok_organic`, account `_000Mz4xUrmYVNa4bVoitdXH7G6vNZ7AsMwQ`, azione `create_video_post`, parametri `video_url` e `caption` = descrizione.
   - **youtube**: connector `youtube`, account dato da `get_connectors`. Azione `upload_video` con `video_url`, `title` = titolo + " #Shorts" (max 100 caratteri), `description`, `made_for_kids: false`, `privacy_status: "public"`. Se YouTube non risulta collegato, saltalo e scrivilo nel resoconto.
4. Se una piattaforma dà errore, riprova una sola volta. Se fallisce ancora, vai avanti con le altre e annota l'errore.
5. Sposta la cartella da `coda/` a `pubblicati/AAAA-MM-GG-<cartella>/` e aggiungi un file `esito.json` con id ed eventuali errori per piattaforma. Fai commit e push su `main`.
   Se **tutte** le piattaforme sono fallite, lascia la cartella in `coda/`, così domani si riprova.
6. Manda a Diego un messaggio breve, in italiano, con cosa è uscito, dove, gli eventuali errori e quanti video restano in coda. Se ne restano 2 o meno, ricordagli di aggiungerne altri.
