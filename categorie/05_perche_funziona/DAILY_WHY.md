# Daily Why — procedura per l'episodio del giorno (autonoma)

Diego ha affidato a Claude il profilo **Daily Why**: un episodio "Perché funziona?" al giorno, fatto e pubblicato in autonomia su Instagram, TikTok e YouTube Shorts. Deve essere tutto perfetto: contenuto corretto, video curato, descrizione giusta, orario giusto.

## Canali (Buffer "Buffer Daily Why", account chemmuowhy@gmail.com)
- Connettore: **Buffer_Daily_Why** (NON il connettore "Buffer", che è Turn The Fate).
- Organizzazione: `6b1fd761be9ad303685154b7`, fuso Europe/Rome.
- Instagram **dailyywhyy**: `6b203f34b77058c040c1f52e` → `metadata.instagram = {type: "reel", shouldShareToFeed: true}`
- TikTok **dailywhyy**: `6b204a06b77058c040c27c52` → `metadata.tiktok = {title}` (stesso file master degli altri)
- YouTube (canale "Chemmuo", da rinominare Daily Why): `6b203fe5b77058c040c20945` → `metadata.youtube = {type: "short", title: "... #shorts", categoryId: "27", madeForKids: false, privacy: "public"}`
- Se un id non funziona, rileggi con `list_channels`. Niente etichetta AI (animazioni col codice, non realistiche).
- Piano gratuito: max 10 post programmati per canale.
- **YouTube: max 1 Short al giorno** (Buffer rifiuta il secondo). Un recupero pubblicato di notte occupa lo slot YouTube di quel giorno.
- **Il limite YouTube è su 24 ore scorrevoli**, non sul giorno di calendario: ep. 09 (22/12 19:23) è stato rifiutato perché meno di 24 h dopo ep. 08 (21/12 20:37). L'orario di oggi deve essere almeno ~10 minuti dopo l'orario reale di uscita dello Short YouTube precedente (controlla `sentAt`).

## Orario di pubblicazione (deciso ogni giorno)
- Decisione di Diego (19/12/2026): **un episodio al giorno, tutti i giorni**, su Instagram, TikTok e YouTube. Ogni giorno Claude sceglie **il tema che può andare di più** e **l'orario che può rendere di più**, e programma lì l'uscita. La creazione parte alle **10:47** così c'è margine per uscire a qualunque ora dal primo pomeriggio in poi.
- Come scegliere l'orario, ogni giorno:
  1. Dati del profilo: `list_posts` (stato `sent`, `includeMetrics: true`) degli ultimi 14 giorni sui 3 canali → confronta visualizzazioni/interazioni per fascia oraria e giorno della settimana. Con meno di ~7 post usciti i dati sono pochi: pesano poco.
  2. Riferimenti per l'Italia (Reels/TikTok/Shorts): fascia serale 19–22 la più forte; pausa pranzo 12:30–14 seconda; nel weekend anche tarda mattinata. Controlla con una WebSearch veloce se ci sono novità o eventi del giorno (partite, feste, vigilie) che spostano il pubblico.
  3. Scegli UN orario (lo stesso per i 3 social, minuto non tondo tipo 19:20 o 13:10) tra le 12:30 e le 22:30, e scrivilo nella tabella episodi con il motivo in 3-4 parole. Varia ogni tanto per testare (es. 1 giorno su 5 prova una fascia diversa) e tieni le migliori.
- Uscita: `mode: "customScheduled"`, `dueAt` all'orario scelto con `+01:00` d'inverno, `+02:00` d'estate. Se il video è pronto dopo l'orario scelto, pubblica subito (`shareNow`).
- Decisione di Diego (19/12/2026): se un giorno salta (per esempio limite d'uso di Claude), **non si recupera**: alla prima esecuzione buona si riparte semplicemente dall'episodio successivo (ultimo della tabella + 1), con un solo episodio quel giorno.
- I video usciti di notte o di mattina presto su richiesta di Diego sono recuperi del giorno prima (es. ep. 05 alle 3 del 19/12 = episodio del 18/12).

## Regole fisse di Diego
- Temi **universali** (oggetti/fenomeni che tutti conoscono). Niente riferimenti a Diego, alla sua famiglia o a luoghi suoi (es. Agnone).
- Segui i **trend del momento**: leggi la memoria `/areas/trend-video.md` se disponibile (ricerca vidIQ del lunedì) e la lista idee qui sotto. Feste e ricorrenze contano (Natale → panettone ecc.).
- **Verifica i fatti** con WebSearch prima di scrivere: un errore scientifico nei commenti distrugge il canale.
- Formato vincente: **domanda-gancio** con due risposte (quasi tutti sbagliano) → animazione che costruisce la spiegazione pezzo per pezzo → colpo finale → "Tu lo sapevi? Scrivilo nei commenti!" → outro fisso "Seguimi per altri video e altre curiosità!" con la foto profilo (`kit/outro.py`, `kit/outro_seguimi.mp3`, già registrato: non rigenerarlo).
- Durata 30–45 s, verticale 1080×1920, 30 fps. Scritte al centro (sottotitoli a y≈1440, etichette in alto).
- Video **fatti col codice** (cairo + ffmpeg). MAI generare video o immagini con ElevenLabs o altri generatori a pagamento.
- **Voce**: ElevenLabs `creative_generate_speech`, voce **Giulia** `uC9VI5XrTxXRNlCzGSKR`, modello `eleven_v4`, `generations_count: 1`, tag `[excited]`, `[laughs softly]` prima del finale. Le parole con i tempi arrivano in `creative_get_flow_run_status` → usale per sottotitoli e sincronia.
- **Crediti ElevenLabs**: prima di generare controlla con `account_get_usage`. Se non bastano (~700 crediti a episodio), NON usare voci sintetiche brutte: salta il giorno e avvisa Diego.
- **Musica**: sempre una canzone **diversa** dall'episodio precedente, **adatta al tema** (natalizia a Natale…), **molto bassa** sotto la voce: `kit/mix.py` con `vol=0.12` (0.17 per le .wav sintetiche) + ducking automatico. Canzoni in `kit/music/` (Pixabay, uso libero) — tieni il registro nella tabella episodi. Niente canzoni famose protette nel file.
- Effetti sonori sintetizzati (vedi `kit/esempi/*_sfx.py`).

## Come si fa (ogni giorno)
1. `git clone` del repo (già agganciato), leggi questo file e la tabella episodi.
2. Scegli il tema che può andare di più (non già fatto): guarda quali episodi del profilo hanno reso meglio (metriche Buffer), i trend della settimana (memoria `/areas/trend-video.md`, una WebSearch su cosa è attuale oggi: stagione, feste, notizie) e la lista idee. Poi verifica i fatti e scrivi il testo (~70–90 parole).
3. Voce ElevenLabs → scarica l'mp3 → parole con tempi in `words.json` (+ outro con `kit/outro_words.json` spostato al momento dell'outro, ~0,25 s dopo l'ultima parola).
4. Animazione: copia uno degli `kit/esempi/*_render.py` come base (stesse funzioni `helpers.py`, header "PERCHÉ FUNZIONA?" + "#NN", bottoni domanda, etichette, sottotitoli, `draw_outro`). Controlla alcuni fotogrammi prima del render completo.
5. Effetti + mix (`kit/mix.py`): voce + outro + effetti + musica bassa. Picco < -0.3 dBFS.
6. **Qualità video (importantissimo, soprattutto per TikTok):** il render deve usare `kit/encode.py` (`from encode import ENC` → `[...'-i','-', *ENC, out]`): colori bt709 corretti, crf 14 preset slow, grana invisibile anti-bande per gli sfondi scuri, bitrate alto (~3 Mbps). Un **unico file master** per Instagram, TikTok e YouTube: NON fare più la versione `-tiktok` con hqdn3d/unsharp (impastava l'animazione). Il mix (`kit/mix.py`) copia il video senza ricomprimerlo. Prima di pubblicare controlla un fotogramma del file finale ingrandito: scritte nitide, niente bande, colori uguali al render.
7. Copia in `video/AAAA-MM-GG-dailywhy-NN-<tema>.mp4`, commit e push su `main`.
8. Buffer_Daily_Why: `upload_asset` con `url` = `https://raw.githubusercontent.com/diegomarinelli04-rgb/coda-video/main/video/<file>`; poi `create_post` sui 3 canali, `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt` all'orario scelto oggi (o `shareNow` se è tardi, vedi "Orario di pubblicazione"). Poi controlla con `get_post` che i 3 post siano a posto, senza errori.
9. Descrizione (uguale sui 3): gancio con emoji + domanda + "Tu lo sapevi? 👇" + "Segui per un perché al giorno 🤔" + 6–7 hashtag (#perchéfunziona #curiosità #losapevi #scienza #dailywhy + 2 sul tema). Titolo YouTube/TikTok = la domanda + emoji (YouTube + " #shorts").
10. Aggiorna la tabella episodi qui sotto (commit + push) e manda a Diego un messaggio breve: tema, orario, link al video su GitHub.

## Episodi
| # | Data uscita | Tema | Musica | Note |
|---|---|---|---|---|
| 01 | 14/12 (Diego, IG+YT; TikTok a mano) | Linguetta della lattina (in su o in giù?) | 01 funky | |
| 02 | 14/12 (Diego, IG+YT; TikTok a mano) | Panettone a testa in giù | 09 jingle bells (sintetizzata) | |
| 03 | 15/12 19:30 (Buffer, tutti e 3) | Sciacquone e galleggiante | 02 quirky | rifatto in alta qualità (`-hq.mp4`) |
| 04 | 16/12 19:30 (Buffer, tutti e 3) | Luci di Natale: se una si brucia le altre restano accese (filino di riserva) | 09 jingle bells (sintetizzata) | chiesto da Diego in chat; `kit/esempi/ep04_*` |
| 05 | 19/12 ~03:07 (Buffer, tutti e 3, pubblicato subito su richiesta di Diego; vale per il 18/12) | Thermos: come fa a sapere se è caldo o freddo? (vuoto + pareti a specchio) | 03 lofi chill | il run del 18/12 è fallito per limite d'uso; `kit/esempi/ep05_*` |
| 06 | 19/12 19:10 (Buffer IG+TikTok; YouTube rifiutato: limite 1 Short al giorno già usato dal recupero ep. 05 delle 3:07) | Palla di vetro con la neve: perché scende lenta? (glicerina = liquido più viscoso + fiocchi piatti che ondeggiano; nata per sbaglio cercando luce per le sale operatorie) | 10 carillon "We Wish You a Merry Christmas" (sintetizzata, `kit/musicbox.py`) | orario: sabato prima di Natale, sera prima di uscire (19:10, test leggermente prima del solito 19:30); `kit/esempi/ep06_*` |
| 07 | 20/12 18:40 (Buffer, tutti e 3) | Scotch: come fa ad attaccare? (adesivo che non si asciuga, viscoelastico, cola nelle valli microscopiche + forze di van der Waals; nel vuoto emette raggi X, UCLA/Nature 2008) | 11 "Deck the Halls" pizzicato (sintetizzata, `kit/deckhalls.py`, vol 0.26 perché più piano delle altre) | orario: domenica pre-Natale, tardo pomeriggio sul divano mentre si incartano i regali (test fascia 18:40); `kit/esempi/ep07_*` |
| 08 | 21/12 20:37 (Buffer, tutti e 3) | Metro a nastro: perché il gancio balla? (si sposta esattamente del suo spessore, ~1 mm: fuori se agganci e tiri, dentro se spingi contro il muro → lo zero è sempre giusto; fessura per il chiodo = compasso) | 07 happy whistle | tema: trend n. 1 della settimana ("il difetto fatto apposta"); orario: lunedì sera, stessa fascia del 14/12 quando YouTube (20:43, 2.974 views) e TikTok (21:05) hanno reso di più. ATTENZIONE TikTok: i video pubblicati da Buffer (ep. 03–06) sono a 0–1 views, quelli a mano del 14/12 a 1.449 e 683; `kit/esempi/ep08_*` |
| 09 | 22/12 19:23 (Buffer IG+TikTok; YouTube rifiutato: meno di 24 h dopo ep. 08) | Gru in cima al grattacielo: come scende? (cresce da sola col pistone idraulico + un pezzo di torre alla volta; per scendere solleva sul tetto una gru più piccola che la smonta e la cala giù, poi una ancora più piccola… come una matrioska; l'ultima si smonta e scende in ascensore; elicottero quasi mai) | 06 upbeat electronic | tema: trend "come fanno a…?" sulle grandi opere (gru giù dal grattacielo 5,5M = 428x); orario: martedì pre-Natale, fascia 18:40–19:30 che su IG ha reso di più (ep. 07 1.380 views, ep. 04 1.240); `kit/esempi/ep09_*` |
| 10 | 23/12 18:47 (Buffer, tutti e 3, programmato) | Buchino nel finestrino dell'aereo: a cosa serve? (3 strati; il foro di sfiato è in quello di mezzo e pareggia la pressione con la cabina → tutta la spinta, centinaia di kg, va sullo strato esterno, il più robusto; quello di mezzo resta a riposo come riserva; in più fa uscire l'umidità → niente appannamento. Fonti: Il Post 2015 con Boeing, Mental Floss) | 04 ukulele upbeat | tema: trend "il difetto fatto apposta" (come il metro) + esodo di Natale in aereo; orario: mercoledì antivigilia, riprova la fascia 18:40 che su IG ha reso di più (scotch 1.384) prima di cene e aperitivi; `kit/esempi/ep10_*` |
| 11 | 24/12 19:03 (Buffer, tutti e 3, programmato) | Tappo dello spumante: nasce a fungo o lo diventa? (nasce cilindro da 31 mm, la macchina lo schiaccia a ~17 mm e lo spinge dentro per metà; la parte fuori viene pressata e chiusa con la gabbietta = testa del fungo; dentro ~6 bar, 3 volte una gomma; stappato il gambo si riallarga, meno se è rimasto chiuso a lungo. Fonti: Maisons de Champagne/UMC, GuildSomm, Decanter, Geopop) | 12 carillon "Astro del ciel" (sintetizzata, `kit/astrodelciel.py`, vol 0.17) | tema: vigilia di Natale, brindisi + trend "come fanno a…?"; orario: vigilia, prima del cenone e **dopo le 18:48** perché YouTube conta 24 ore dal post precedente (ep. 10 uscito alle 18:47 del 23/12); `kit/esempi/ep11_*` |

## Idee da fare
Frigorifero · Wi-Fi · ascensore (freni di sicurezza) · fuochi d'artificio (colori, Capodanno) · microonde · aereo che vola · finestrini dell'aereo rotondi (Comet 1954) · lucchetto a combinazione · campanello · pentola a pressione · cerniera lampo · accendino · ombrello · velcro · specchio retrovisore notte/giorno · forchette nella mela (trend) · grattugia (strappa o taglia?) · braccialetto luminoso (entro Capodanno) · neve artificiale.
