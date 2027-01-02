# Softisfaction — gestione autonoma dei tre canali

Il 27/12/2026 Diego ha affidato a Claude i tre profili **Softisfaction**: "da ora in poi gestisci tu tutti e tre i social". Claude crea i video e li pubblica da solo, senza chiedere conferma ogni volta.

## NUOVA LINEA (Diego, 29/12/2026 sera: vale sopra TUTTO il resto di questo file)
"I video con le palline che cadono sul muro non funzionano: deve fare solamente quelli rilassanti con le varie densità, soft e così via, e quelli dove c'è il cerchio e taglia con le forbici, con i pistoni, con le altre cose e si dividono le palline."

### CALENDARIO DELLA SETTIMANA (Diego, 30/12/2026: vale sopra i ritmi scritti più sotto)
"Quello delle forbici su TikTok è andato molto bene, 35.000 visualizzazioni. Dobbiamo seguire quell'andamento: 3 giorni video così, 2 giorni video soft e gli altri 2 giorni video come quello delle forbici. Però cerchiamo di seguire un trend che funziona."

| Giorno | 01:00 | 20:00 |
|---|---|---|
| lunedì, martedì, mercoledì | C | C |
| giovedì, venerdì | R | R |
| sabato, domenica | C | C |

Il giorno è quello della data di uscita (l'01:00 di sabato è già sabato). In tutto 10 video C e 4 R a settimana.

**C, le varianti del vincitore.** Punto di partenza sempre le tre forbici del 28/12 (`cerchio_mancate`): un'idea sola, cerchio grande, attrezzi che per poco non prendono la pallina, il numero che cresce, la domanda aperta fino alla fine.
- I due C dello stesso giorno hanno **attrezzo, materiale e sfondo diversi**: uno di taglio (forbici, ghigliottina, elica, seghe, lama a molla) e uno che schiaccia o buca (pistoni, pressa, pinze, martello, spilli).
- Le **forbici** possono tornare ogni **3 giorni**, cambiando almeno tre cose: numero di forbici, materiale della pallina, colori e sfondo, partenza, finale. Gli altri attrezzi ogni 6 giorni.
- Mai ripubblicare lo stesso video o cambiare solo i colori: il primo C dopo un vincitore cambia UNA cosa importante, così si capisce cosa funziona.

**L'ATTESA: la regola più importante dei C (Diego, 30/12/2026 sera).** "La cosa interessante di questi video è che la gente aspetta che la palla venga presa, per esempio dai pistoni o dalle forbici. Se fai una lancetta che gira, le palle verranno prese sempre." Quindi:
- L'attrezzo **colpisce a intervalli e può mancare** (si chiude, cade, scatta). Mai attrezzi che spazzano tutto il cerchio e prendono per forza la pallina: l'orologio del 30/12 aveva questo difetto, non usarlo come modello.
- Con una pallina sola: 3-6 secondi di attesa con almeno 2-4 colpi mancati per poco prima della prima presa. Il movimento c'è dal primo istante, è la presa che tarda.
- La tensione non finisce dopo il primo taglio: per tutta la prima metà una pallina grossa o speciale continua a scamparla, e si vede bene.
- Sempre naturale: niente scatti o inseguimenti finti. Si simulano molte partite e si sceglie quella con le mancate più belle. Questo supera il vecchio limite "P1 al massimo 1 video su 4": ora l'attesa c'è in tutti i C, cambia il modo.
- **Prova prima del render:** se si può dire in anticipo quando verrà presa, il video è da rifare.

**Le palline cambiano a ogni video:** biglie di vetro con la spirale, gelatina, bolle di sapone, metallo cromato, marmo, caramelle, perle, ghiaccio, legno, gomma. Mai lo stesso materiale in due C di fila. Devono essere sempre più belle e curiose.

**I finali si alternano** (mai lo stesso due volte di fila): (a) tutte si fondono in una; (b) il cerchio è così pieno che **l'attrezzo non ce la fa più**: i pistoni spingono, tremano e si bloccano; (c) il cerchio cede e tutto esce; (d) l'attrezzo si rompe o si piega; (g) scoppia tutto a onda e ne resta una sola; (e) resta una sola pallina intera, quella che non è mai stata presa; (f) una fuga all'ultimo secondo. Se ne possono inventare altri.

**R, i soft (giovedì e venerdì).** Qualcosa che cade o si appoggia su qualcosa di morbido, o un oggetto morbido che cade su uno duro: come la ciambella sulla piramide di marmo, la sfera sulla gelatina e l'**hamburger** (Diego il 30/12 lo cita come esempio che gli piace: non è più tra i bocciati, ma va fatto in una versione nostra, con un'idea diversa da quelli già visti in giro). Sempre lenti, soggetto grande, da 0 a 100%.

**R2, le "facce" (Diego, 30/12/2026).** "Prima era una faccia, poi 2 facce, poi 3 facce, fino a non so quante che la coperta era completamente molla." Un telo o una sfoglia cade sempre sullo stesso oggetto; ogni volta è diviso in più facce: 1 (una tavola rigida che sbatte e scivola), 2 (si piega come un libro), 8, 32, 256, 4.096, 65.536 (seta). Al posto della percentuale si vede il numero di facce, e deve essere **quello vero della maglia simulata**.
- Serve un motore nuovo, `kit/facce`: simulazione di stoffa (particelle con vincoli di distanza e piega, attrito, contatto con sé stessa) e lo stesso rendering di `sfera_gelatina`. Con poche facce le pieghe avvengono SOLO sugli spigoli e la superficie resta sfaccettata; sfumature morbide solo alla fine.
- Ogni caduta 3-4 s, 6-7 cadute, l'ultima più lenta e lunga. Suono coerente: legno, poi cartone, poi stoffa, poi seta.
- Come sta andando su YouTube (visto il 30/12): moltissimi "1 face vs 16k faces" uguali, quasi tutti tra 1.000 e 24.000 visualizzazioni, uno a 852.000. Già visti e da NON rifare: palla sotto un telo, cono di metallo, omino a letto con la coperta, gatto con la seta, personaggi di giochi o marchi. Il nostro deve avere un materiale o una scena che nessuno ha.
- Idee nostre, in ordine: (1) **fetta di formaggio sull'hamburger**, da lastra rigida a filante: unisce hamburger e facce; (2) impasto della pizza che cade su un pugno di legno; (3) tovaglia su una tavola apparecchiata, i bicchieri si rovesciano solo con le prime; (4) frittella sul bordo di una tazza; (5) goccia d'acqua che rotola: 8 facce sbatte, 100.000 scorre; (6) paracadute, con 1 faccia precipita e con molte plana; (7) sfoglia d'oro su una noce. Inventarne sempre di nuove.
- Uscita: giovedì e venerdì insieme agli altri soft, **al massimo una "facce" a settimana**. La prima il 07/01.

**Cerchio: cosa NON fare e idee nuove (30/12).** Diego ha mandato esempi: seghe a V che si chiudono, becco meccanico che morde, cerchio con 30.000 palline. Sono ispirazione, non modelli da copiare. La versione "it bites, they multiply" (bocche, becchi, mascelle, ingranaggi, squali, dinosauri) su YouTube è **già satura**: decine di copie uscite nell'ultima settimana, quasi tutte tra 1.000 e 2.000 visualizzazioni. Quindi niente bocche e niente morsi.
- Attrezzi che non si vedono in giro: **tagliauova** a fili (una pallina in dieci fette), **cerniera lampo** che attraversa il cerchio, **diaframma di una macchina fotografica** che si chiude, **stampini da biscotti** (da ogni pallina una stella e un cuore), rotella della pizza, porta girevole di vetro, filo che taglia il formaggio, timbro, pendolo.
- Tutti questi attrezzi vanno fatti **a colpi**, con tempo e spazio per mancare: il tagliauova si chiude e si riapre, il diaframma scatta e la pallina può scappare dai bordi, la cerniera corre e si ferma, il timbro cade in punti diversi. Elica e porta girevole prendono sempre: usarle solo se si fermano e ripartono.
- Domande diverse, non solo "si riempie?": chi si rompe prima, l'attrezzo o le palline? Quale pallina resta intera? Quanti giri dell'orologio prima che si blocchi?
- La nostra firma: materiali veri (gelatina, vetro, ottone, legno), luce da fotografia e fondo curato. Gli altri usano quasi tutti fondo nero e cerchio bianco sottile: noi no.

**Diego propone spunti, non copioni** (30/12: "non seguire sempre i consigli che ti do, inventane di nuovi"): almeno metà dei video della settimana deve nascere da un'idea nuova di Biglia dentro le due famiglie. Mai copiare un video esistente.

**Seguire quello che funziona:** ogni lunedì confronta gli ultimi 7 giorni (visualizzazioni e visione media su TikTok e Instagram). L'attrezzo migliore torna nella settimana dopo con 2 varianti; un attrezzo sotto 300 visualizzazioni su TikTok dopo 48 ore per due volte si mette da parte. Il calendario lo cambia solo Diego: se i numeri dicono altro, proponiglielo.

**Conferme da fuori (30/12):** su TikTok @nexusboxlab (simulazioni con pressa idraulica) fa in media 3,1 milioni a video (dato virlo.ai); su YouTube "Multiplying balls inside a…" 1,56 milioni con un canale di sole simulazioni (dato vidIQ pubblico). Ispirarsi al metodo, mai copiare.

**Si fanno solo due famiglie:**
- **R - Rilassanti a densità diverse** (motori `soft_ciambella`, mpm): lo stesso oggetto da 0 a 100% di morbidezza, duro, gomma, gelatina, crema, liquido; miele, slime, cera, sabbia cinetica tagliata, pressa o rulli lenti su materiali morbidi. Cambiano ogni volta oggetto, base, materiale, colori e gesto.
- **C - Il cerchio che divide** (motori `cerchio_mancate`, `cerchio_forbici`): una pallina in un cerchio e un attrezzo che la divide in due, poi quattro, fino a riempire tutto. Ogni volta un attrezzo diverso: forbici, pistoni, ghigliottina, elica, seghe sul bordo, spilli, martello, pinze, lama a molla. I vecchi "Pistoni e seghe" restano scartati per la resa piatta: i pistoni ora si rifanno, ma con la qualità delle tre forbici.

**Stop, non farne altri:** gare di biglie (`gara`), biglia musicale sulle barre (`musica`), pioggia di biglie che forma un disegno (`disegno`), e ogni video con palline che cadono lungo un muro o una pista. Fermi anche `ciotola`, `incastri` e domino, finché Diego non dice altro.

**I numeri che lo confermano (29/12):** tre forbici 5.561 visualizzazioni su TikTok e 1.446 su Instagram; ciambella soft 1.656 su Instagram; gara di biglie 229 e 129.

**Ritmo:** vedi il calendario qui sopra. La regola dei 6 giorni vale per il singolo attrezzo o oggetto, non per la famiglia (le forbici ogni 3). Partenze e finali sempre diversi, ritmo lento e soggetto grande come scritto sotto.

**Post da sistemare (aggiornato il 30/12):**
1. Fatto il 30/12: "Guess the picture" sostituito dai **pistoni** (IG e TT 30/12 20:00); incastri rifatti lenti (31/12 01:00).
2. Fatto il 02/01: gara 01 del 03/01 20:00 sostituita dalle **forbici nuove** (`cerchio_caramelle`).
   Il 30/12 la sfera su gelatina è stata spostata dal 02/01 01:00 al **01/01 20:00** (venerdì = R): sabato 02/01 servono 2 video C, 01:00 e 20:00.
3. Palla d'oro del 05/01 01:00: martedì è giorno C. Rifalla lenta e portala a **giovedì 07/01**; al suo posto un C, spostandola solo quando il C è pronto.
4. Restano: Capodanno 31/12 20:00, sabbia 01/01 01:00.
5. Si sostituisce con `edit_post` solo quando il video nuovo è pronto e controllato.

**YouTube (29/12):** Buffer gratuito ha sospeso gli Short automatici (status.buffer.com). Non creare Short su Buffer. Finché Diego non collega il nuovo servizio, mandagli ogni giorno il file con titolo e descrizione. Su YouTube vanno solo video R e C: non usare più Ode to Joy, Guess the picture e le gare. Il 30/12 i 4 post YouTube di quel tipo (gare 30/12 e 05/01, Ode to Joy 01/01, Guess the picture 02/01) sono stati messi **in bozza** su Buffer, non cancellati.

## Regole di Diego
- **Instagram e TikTok: 2 video al giorno. YouTube: 1 al giorno.**
- **Ogni giorno video diversi** (la vecchia regola di alternare i tipi è superata dal calendario del 30/12): mai lo stesso meccanismo con solo un colore cambiato.
- Tipi che gli piacciono (aggiornato il 29/12): **cerchio che divide** e **rilassanti a densità diverse**. Le gare di biglie non si fanno più.
- **Non troppo statici**: qualcosa di nuovo deve succedere ogni 2-3 secondi.
- Realistici, naturali, alta qualità. Bocciati: la cascata di lame ("poco realistico, troppo schematico"). Il laser da solo gli era sembrato "poco soddisfacente", poi l'ha rivalutato: serve contatto, peso, crescendo, esplosione.
- **Niente musica e niente voce**: solo suoni che nascono dagli oggetti (legno, vetro, tagli, note intonate). Scritte corte **in inglese**.
- Temi universali: niente su Diego, la sua famiglia o luoghi suoi. Niente personaggi o marchi famosi.
- Solo codice: mai generatori a pagamento (ElevenLabs, vidIQ, Higgsfield, Kling).
- Niente promesse false nei testi (se dici "2,000" devono essere 2.000).

## Rotazione dei trend (27/12/2026; dal 29/12 si pesca SOLO dalle famiglie R e C della nuova linea)
"Ogni giorno 2 video e **ogni video un trend diverso**. Su YouTube un giorno un trend, un giorno un altro. Canale **molto dinamico**: deve attirare chi cerca questi video all'infinito."

Regole pratiche:
- I 2 video di un giorno seguono il calendario del 30/12 (C+C o R+R), sempre con attrezzo o oggetto diversi.
- YouTube: ogni giorno un trend diverso da quello del giorno prima; scegli tra i video già usciti o in uscita su IG/TikTok quello più forte non ancora messo su YouTube.
- **Loop**: l'ultimo fotogramma si riattacca al primo senza stacco ogni volta che si può (gare escluse), così si riguarda senza accorgersene.
- **Primo secondo**: il movimento è già partito e si capisce la domanda (chi vince? cosa succede a 100? regge?). Niente introduzioni ferme, tranne la scelta della biglia.
- Il finale deve ripagare: esplosione, ultimo pezzo che va a posto, svuotamento, vincitore.
- Una volta a settimana (il lunedì) fai 1-2 WebSearch sui trend satisfying del momento e aggiorna questa tabella: aggiungi i nuovi, togli quelli che rendono poco secondo le metriche.

### Partenze e finali: sempre diversi (Diego, 28/12/2026, vale per TUTTI i video, anche i rilassanti)
"L'importante è che all'inizio attiri", "cerca di variare i finali… sempre in loop", "varia al massimo", "fluidità tale che sembrano creati da umani con una mente loro". Prima di costruire un video scegli **una partenza e un finale non usati negli ultimi 5 video** (colonna Note del registro) e scrivili nel registro.

**Partenze (primi 1-6 secondi):**
- P1 *Mancata per un pelo*: nei primi 4-6 s lame, pistoni o pinze sbagliano di poco. **Deve essere naturale** (Diego, 28/12: la prima versione era "troppo forzata"): gli attrezzi vanno per conto loro col proprio ritmo, non inseguono la palla e non scattano apposta; **niente** rallentatore, zoom, scintille, contatore delle mancate o scritte che lo spiegano. Si simulano centinaia di migliaia di partite e si tiene quella in cui succede da sé. Al massimo 1 video su 4.
- P2 *Subito il momento più bello*: si parte dalla scena più spettacolare (oro che cola, taglio, crollo).
- P3 *Riesce al primo colpo*: incastro o taglio perfetto già nel primo secondo, poi sempre più difficile.
- P4 *Scelta*: quale vince? quale regge? Rosso, blu o verde.
- P5 *Indovina*: cosa sta venendo fuori?
- P6 *Sta per cadere*: qualcosa in bilico sull'orlo che dondola e non cade… poi sì.
- P7 *Un pezzo fuori posto*: tutto ordinato tranne uno, che dà fastidio finché non va a posto.
- P8 *Quasi*: si riempie fino al 99% e si ferma, manca l'ultimo.
- P9 *Rilassante a sorpresa*: un gesto lento e molto vicino, con un suono pieno, già in movimento.

**Finali in loop** (la pallina rossa che si avvicina alla camera è **vietata**: era in tutti i video del cerchio):
- F1 il tempo si riavvolge e tutto rientra nell'oggetto iniziale · F2 i pezzi piovono e ricompongono la scena di partenza · F3 il fondo si apre, tutto scola via e ne resta uno · F4 la camera entra in un pezzo e dentro c'è la scena iniziale · F5 una lama o una mano di sabbia pulisce lo schermo · F6 i pezzi si fondono in uno solo · F7 il finale è il contrario dell'inizio (da liquido a solido) · F8 il ciclo non finisce mai: il gesto si riattacca a se stesso · F9 passa un'ombra o un'onda di luce e dietro si ricomincia.

**Mai forzare la mano** (Diego, 28/12): lo spettatore non deve accorgersi che la scena è stata pilotata. Niente effetti che sottolineano il momento, le cose devono succedere e basta.

### Ritmo più lento e qualità su TikTok (Diego, 29/12/2026: vale sopra ogni altra indicazione di ritmo e durata)
Sulla ciambella nel marmo: "li deve fare un po' più lentamente, perché sembra che ogni volta fa un taglio troppo veloce". E: "far aumentare la qualità su TikTok".
- **Ogni azione si vede intera**: arrivo, contatto, reazione, assestamento, poi almeno mezzo secondo di quiete prima della successiva. Mai tagliare un movimento a metà.
- **Niente stacchi**: tra una prova e l'altra dissolvenza morbida di 0,35-0,45 s (24 fotogrammi). `rimonta_soft.py` (che toglieva le pause) **non si usa più**.
- **Tempi minimi**: 0-100% soft 3,3-6 s per ogni prova (22-24 s in tutto, valori già in `kit/soft_ciambella/film.py`); incastri almeno 1,1 s a pezzo, senza accelerare alla fine; tagli e fughe crescono piano, senza correre. Durata normale 16-26 s.
- Lento non vuol dire fermo: il movimento parte comunque nel primo secondo. Più lenti i gesti, non più lunghe le attese.
- **Soggetto grande**: l'oggetto principale occupa almeno il 40-45% della larghezza. Nelle gare le biglie sono circa il 5% e sul telefono quasi non si vedono: inquadratura più stretta che segue le biglie, biglie più grandi, pista più corta.
- **Prova telefono** prima di pubblicare: guarda i fotogrammi a 360 px di larghezza. Se non si capisce subito cosa succede, stringi l'inquadratura o togli elementi.
- **Export**: x264 `-preset medium -crf 12`, 1080x1920, 60 fps, bt709.
- Riferimento interno: le tre forbici (5.561 visualizzazioni in 12 ore) hanno un'idea sola, soggetto grande e una domanda che resta aperta fino alla fine.

**Ritmo umano:** niente gesti a orologeria. Le cose accelerano, esitano, sbagliano, si riposano; un rallentatore solo quando conta; suoni con piccole differenze di volume e altezza; la camera respira appena. Taglia ogni secondo in cui non succede niente: meglio 16-26 s pieni che 30 con pause (vedi "Ritmo più lento").

| # | Trend | Energia | Motore | Idee per variare |
|---|---|---|---|---|
| 1 | Taglia e raddoppia, poi esplode (**il più forte: 27.047 visualizzazioni TikTok**) | energico | `cerchio_forbici`, `cerchio_mancate`, `cerchio_pistoni` (`cerchio_laser` solo come base di codice) | ghigliottina, elica, seghe sul bordo, spilli e bolle, frutta |
| 2 | **[FERMO]** Gara di 3 biglie "pick your marble" | energico | `gara` | piste sempre nuove, spirali, altalene, acqua, notte con lanterne |
| 3 | 0-100% soft e **facce** (da 1 a 65.536) | calmo | `soft_ciambella`, `sfera_gelatina`, `facce` (da costruire) | oggetto che cade su un blocco di gelatina (fatto con sfera d'acciaio), stella, anello, cuore; basi diverse |
| 4 | **[FERMO]** Biglie in un luogo naturale | calmo | `ciotola` | ruscello con sassi, sabbia, pietra, candela |
| 5 | **[FERMO]** Pallina musicale: ogni rimbalzo suona la nota giusta | energico | `musica` | melodie di pubblico dominio (Per Elisa, Canone, Alla turca, Carillon), barre di vetro o ghiaccio, lastre che si rompono, due biglie in duetto |
| 6 | Fuga dai cerchi: una pallina rompe un anello alla volta | energico | `anelli` | fatto con 12 anelli di perline di vetro; variare: anelli esagonali o a spirale, ghiaccio, metallo, due palline in fuga, stanza buia con perline accese |
| 7 | Sabbia cinetica tagliata a fette | calmo | da costruire (da `soft_ciambella`, mpm) | strati arcobaleno, lama, filo, stampo che si stacca |
| 8 | Fusione: palline uguali si uniscono e crescono | energico | da costruire (da `cerchio_*`) | gocce di mercurio, pianeti di vetro, bolle |
| 9 | Pressa o rulli contro oggetti morbidi | energico | da costruire (mpm) | cubo di gelatina, sfera di gomma, rulli lenti |
| 10 | **[FERMO]** Riempimento perfetto: tante palline formano un disegno ("Guess the picture") | calmo | `disegno` | gatto, luna, tramonto, onda, fiore, farfalla; mai loghi o personaggi |
| 11 | Pioggia e acqua: foglie che si piegano e si svuotano | calmo | da costruire (da `gara`/`ciotola`) | bambù a bilanciere, ciotole a cascata |
| 12 | **[FERMO]** Domino ed effetto a catena | energico | da costruire (da `gara`) | tessere di legno, spirale, finale a sorpresa |
| 13 | Scia di colore: una pallina dipinge lo spazio | calmo | `sabbia` | fatto con sfera d'acciaio su sabbia nera e arcobaleno sotto; variare: altro disegno (stella, onde, labirinto, farfalla), sabbia chiara (`DARK=0`), due sfere, pendolo che versa sabbia |
| 14 | "Regge o no?": pesi sempre maggiori su un ponte o una rete | energico | da costruire (mpm) | rete elastica, vetro, ponte di legno |
| 15 | Ferrofluido magnetico: liquido nero che fa le punte e balla (nuovo, 28/12) | energico | da costruire | punte che seguono il ritmo, calamita che gira, gocce che si uniscono; molto cercato e poca concorrenza |
| 16 | Tornio: argilla o legno che prendono forma, sapone tagliato (nuovo, 28/12) | calmo | da costruire (da `sabbia`, campo di altezze) | vaso che cresce, trucioli di sapone colorato, strati che si scoprono |
| 17 | Galassia di lustrini: gocce di glitter che girano in un liquido scuro (nuovo, 29/12) | calmo | `galassia` | altri colori e ciotole (vetro, conchiglia), latte e caffe, inchiostro e marmo, neve in una sfera, vortice al contrario |
| 18 | **[FERMO]** Incastri al primo colpo: ogni pezzo entra subito con uno scatto (nuovo, 29/12; segnato fortissimo in `/areas/trend-video.md`) | energico | `incastri` | legno, vetro, ghiaccio; chiavi e serrature, bulloni, mosaico, lettere, scatola a strati |

**Ricerca del 28/12/2026 (lunedì):** la "fuga dagli anelli" (ball escape / "can it escape N rings") è ancora il filone di simulazioni più presente su TikTok e Shorts, spesso con una nota di melodia per ogni rimbalzo; la sabbia cinetica resta fortissima sugli Shorts; ferrofluido e sabbia nel vetro hanno richiesta alta e poca concorrenza. Prossimi motori consigliati: 7 (sabbia tagliata), 15 (ferrofluido), 11 (acqua), 12 (domino).

Quasi ogni giorno costruisci **un motore nuovo** (o una variante vera) e salvalo in `kit/` con il suo `run.sh`: così la varietà cresce. Se un motore nuovo non viene bene in tempo, usa un trend già pronto e riprova il giorno dopo: meglio un trend collaudato che un video brutto.

## Canali (connettore **Buffer**, organizzazione `6b1ecdb0165f42d624e61491`, Europe/Rome) — NON Buffer_Daily_Why
- Instagram **softisfaction** `6b1ed01fce80d47a499f6ef3` → `metadata.instagram = {type:"reel", shouldShareToFeed:true}`
- TikTok **softisfaction** `6b1ed04ece80d47a499f76e0` → nessun metadata
- YouTube **Softisfaction | Relaxing Videos** `6b1ed14ece80d47a499f9992` → `metadata.youtube = {type:"short", title, categoryId:"24", privacy:"public", madeForKids:false}`
- Massimo 10 post programmati per canale. **YouTube: 1 Short ogni 24 ore scorrevoli**: ogni uscita almeno 24 ore e qualche minuto dopo la precedente.

## Orari (scelti il 27/12/2026: devono andare bene per l'Italia E per l'America)
| | Ora italiana | New York | Los Angeles | Perché |
|---|---|---|---|---|
| IG + TikTok, 1° video | **20:00** | 14:00 | 11:00 | sera in Italia, primo pomeriggio negli USA |
| IG + TikTok, 2° video | **01:00** (notte dopo) | 19:00 | 16:00 | sera americana; in Italia lo trovano al mattino |
| YouTube Shorts | **22:00** circa | 16:00 | 13:00 | fascia forte degli Shorts negli USA, divano in Italia |

- Tieni questi orari **regolari**. YouTube va spostato di **3 minuti in avanti ogni giorno** (22:00, 22:03, 22:06…) per rispettare le 24 ore scorrevoli; se un giorno salta, riparti da 22:00.
- **YouTube, scelta delegata a Claude da Diego (28/12: "vedi tu quando… sempre orari top").** Due fasce buone: **18:30** (12:30 a New York, prima di cena in Italia) e **22:00** (16:00 a New York). Regola: dal 29 al 31/12 18:30-18:36, dal 01/01 di nuovo 22:12 e poi +3 minuti. Per le feste usa la fascia delle 18:30: il video deve girare prima dell'evento. Dopo 10-14 giorni confronta le views delle due fasce e tieni quella che rende di più.
- Il giorno del canale va dalle 20:00 all'01:00 della notte dopo: quei due video devono essere di trend diversi.
- Quando negli USA cambia l'ora legale (14/3/2027) e in Italia no (fino al 28/3/2027), tieni ferma l'ora di New York.
- Ogni lunedì confronta le visualizzazioni per orario con `list_posts` (`sent`, `includeMetrics`). Con almeno 10 video usciti per fascia, sposta quella più debole di un'ora e scrivilo qui.
- **SCARTATI, non ripubblicare mai** (27/12/2026, Diego: "scartalo completamente"): "Pistoni e seghe" (piatto, sembrava un cartone) e "Laser" (copia delle forbici). Lo standard minimo è la resa fotorealistica di `gara`, `musica`, `disegno` e `ciotola`: se un video nuovo esce più piatto di quelli, non va pubblicato.
- Dati del vecchio profilo (dicembre 2026, storie horror, pochi video): su Instagram e TikTok i video usciti tra le 18 e le 21 hanno fatto in genere più di quelli usciti tra le 14 e le 16. TikTok da Buffer qui funziona (115-595 visualizzazioni).

## Cosa fare a ogni esecuzione
1. Leggi questo file. `list_posts` (scheduled, sending, error, sent) sui tre canali: trova i buchi dei **prossimi 3 giorni** e l'ultimo tipo uscito su ogni canale. Se è già tutto pieno, non creare niente.
2. Crea fino a **2 video nuovi** di **due trend diversi** secondo la rotazione qui sopra. Parti dal kit ma **cambia davvero**: pista, materiali, oggetto, meccanismo, colori, luce. Guarda il registro per non ripeterti.
3. Prima del render completo guarda 3-4 fotogrammi. Dopo, controlla: 1080x1920, 60 fps, 11-28 s, audio tra -18 e -13 LUFS con picco sotto -0,5 dB, nessun oggetto che esce, si incastra o attraversa altro, scritte leggibili, niente nei 120 px in alto e nei 300 px in basso che sia importante.
4. Carica i file su Buffer (vedi sotto) e programma. Video da tenere sotto 60 MB.
5. Leggi anche la sezione "Softisfaction" di `/areas/trend-video.md` in memoria (la scrive la ricerca del lunedì): i trend segnati forti hanno la precedenza nella scelta del prossimo motore.
6. Aggiorna il registro qui sotto, commit e push su `main` (solo codice e testo, **mai i video**).
7. Messaggio breve a Diego: cosa esce, quando, eventuali problemi.

### Caricare i video senza riempire il repo
I video vanno su un ramo a parte che viene riscritto ogni volta, così l'archivio non cresce:
```
rm -rf /tmp/media && mkdir /tmp/media && cd /tmp/media && git init -q -b softisfaction-media && cp <video>.mp4 . && git add . && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "video del giorno"
git push -f https://github.com/diegomarinelli04-rgb/coda-video softisfaction-media
```
Poi `upload_asset` con `url = https://raw.githubusercontent.com/diegomarinelli04-rgb/coda-video/softisfaction-media/<video>.mp4` e `list_assets` finché è `ready`. Buffer si copia il file: dopo, il ramo si può riscrivere. (Non forzare mai push su `main`.) Diego non vuole le finestre di conferma: usa questa via, non `upload_client_file`.

### Testi
Una frase-gancio corta in inglese + 1 emoji, poi `#satisfying #oddlysatisfying #relaxing #asmr #simulation` (gare: `#marblerace` al posto di `#simulation`; YouTube aggiunge `#shorts`). Copertina: `assets.video.metadata.thumbnailOffset` in millisecondi, su un momento pieno. Titolo YouTube = la frase-gancio.

## Il kit (Python + C, 2 CPU, niente GPU; tutto provato da zero il 27/12/2026)
Copia la cartella in `/tmp` e lavora lì. Servono numpy, scipy, opencv, pillow, scikit-image, ffmpeg.

- **`kit/gara/`** (tipo C) — il più comodo per avere varietà. `python3 make.py <numero|mano> uscita.mp4 '<json>'` fa tutto (~5 min): crea la pista dal numero, prova centinaia di gare, sceglie la più combattuta, cuoce luce e ombre, renderizza, fa i suoni. Json: `n` gare da provare, `still:1` solo fotogrammi in `t.jpg` (fallo sempre prima), `gx`,`gy` spostano le ombre delle foglie, `cfg`: `wood` 0 noce / 1 chiaro / 2 rossiccio, `wall` due colori del muro (interi 0xRRGGBB), `sun` direzione della luce, `eye`/`tgt`/`wid` inquadratura. Piste già viste che funzionano: 20, 22, 21, 26, 28, 33 (evita 29). Per piste davvero nuove scrivi una funzione come `course()` in `race.py` con `ramp`, `tunnel`, `pegs`, `box`, `stop`, `gate`; idee: scivolo a spirale, altalena, imbuto a ciotola, mulino, bivio con due tunnel, cascata d'acqua a lato. Non promettere mai un vincitore: è la fisica a decidere.
- **`kit/cerchio_forbici/`, `kit/cerchio_laser/`** (tipo A) — `bash ../cerchio.sh` elenca i semi con la durata, `bash ../cerchio.sh SEME uscita.mp4` fa il video. `sim.c` = fisica e tagli, `render.c` = disegno, `lib.py` = scritte ed esplosione, `audio.py` = suoni. Per un video nuovo **cambia il meccanismo**: ghigliottina, elica, denti di sega sul bordo, martello, spilli che bucano bolle, bacchetta che gira, cerchio che si stringe, palline che cambiano forma (cubi, gocce, frutta tagliata).
- **`kit/cerchio_mancate/`** (trend 1, partenza P1, finale F1) — `bash run.sh` elenca le partite buone (seme, mancate, primo taglio, durata), `bash run.sh SEME uscita.mp4` fa il video. Tre forbici con ritmo proprio e irregolare; si cercano 300.000 partite e si sceglie quella in cui la palla sfugge 3-5 volte da sola. Poi 2.000 palline, esplosione e tempo che torna indietro. Vale per ogni altro attrezzo: cercare la partita, mai pilotarla.
- **`kit/cerchio_orologio/`** (famiglia C, 30/12) — `RS=32 bash run.sh 32 uscita.mp4` (~4 min), `bash run.sh cerca 1 40` per altri semi. Orologio smaltato visto da davanti, le due lancette sono lame: dodici giri veri da mezzogiorno a mezzanotte, ogni pallina toccata dal filo si divide. A mezzanotte rintocco e fusione in una pallina, loop esatto. Il numero finale è vero: si cerca il seme che dà quello voluto (2.027 per Capodanno), mai scriverlo a mano. **Difetto segnalato da Diego: la lancetta prende sempre, manca l'attesa.** Riusare solo quadrante, luce e taglio, non il meccanismo.
- **`kit/cerchio_pistoni/`** (famiglia C, 30/12) — `bash run.sh` prova 45 partite e stampa le migliori, `bash run.sh SEME uscita.mp4` fa il video (~5 min). Resa dall'alto fotorealistica: palline di gelatina lucida, 4 pistoni cromati con ganascia concava, anello d'ottone, intonaco. Le ganasce intrappolano le palline e le dividono; quando il cerchio è pieno i pistoni non riescono più a chiudersi (`NJ` = quante palline prima del blocco); poi tutto si fonde in una pallina sola e il video si riaggancia senza stacco. **`render.c` è la base giusta per gli altri attrezzi** (ghigliottina, elica, seghe, martello): cambia `jaw`/`rams` e la parte `ram` di `sim.c`, colori dei muri in `init`.
- **`kit/cerchio_base/`** (31/12) — pezzi in comune per i cerchi nuovi: `rb.h` (rumore, luce da studio, legno, tavole smussate, ombre, uscita) e `suoni.py` (`setup`, `add`, `plop`, `vetro`, `modes`, `master`). Un cerchio nuovo parte da qui.
- **`kit/cerchio_ghigliottina/`** (famiglia C, 31/12) — `bash run.sh 204 uscita.mp4` (~7 min), `A=1 B=30 bash run.sh` cerca altre partite (~15 s a seme). Tre lame pesanti in un telaio di noce cadono nelle loro scanalature, ognuna col suo ritmo; biglie di vetro con la spirale vera dentro (rifrazione, luce raccolta sul legno). **La biglia d'oro non viene mai presa**: se succede la ricerca torna indietro di 1-3 s e ritira a sorte il ritmo delle lame, quindi resta tutto naturale. Finale: la camera entra nella biglia d'oro e dentro c'e' la scena iniziale (loop). Nel risultato guardare "oro sfiorato" e "corsie" (quante volte l'oro cambia zona: almeno 6, se no sembra parcheggiato). Riusabile con altri attrezzi che cadono: timbro, pressa, martello (cambiare `ass`/`blade` in `render.c` e `hwf`/`lame` in `sim.c`).
- **`kit/cerchio_tagliauova/`** (famiglia C, 31/12) — `bash run.sh 3024 uscita.mp4` (~5 min), `bash run.sh` cerca. Due tagliauova rossi a fili si chiudono in prospettiva su un piatto smaltato; la pallina di metallo liquido presa sotto diventa 6-8 fette insieme e ogni fetta si richiude in goccia. **Il volume e' conservato davvero**: il numero finale (309) e' reale, le gocce smettono di dividersi quando passano tra due fili. Poi si toccano e tornano una sola, nello stesso punto dell'inizio (loop esatto). Cambiare: `GAP` (spazio tra i fili), `R0`, colori `TI`, materiale in `drop`, piastrelle in `init`.
- **`kit/cerchio_spilli/`** (famiglia C, 02/01) — `bash run.sh 396614 uscita.mp4` (~2 min di render), `bash run.sh` cerca (~2 min). Bolle di sapone in un telaio da ricamo: cinque aghi, ognuno col suo ritmo, arretrano un attimo e infilzano; la bolla toccata scoppia in due. Colori da interferenza vera della pellicola, e quando sono fitte le bolle hanno **pareti dritte come la schiuma** (distanza di potenza in `render.c`). Finale: tutti gli aghi insieme, scoppio a onda, ne resta una che si rigonfia (loop). Cambiare: `geo.h` (direzione e distanza degli aghi), tessuto e ricamo in `init`.
- **`kit/cerchio_caramelle/`** (famiglia C, **forbici nuove**, 02/01) — `bash run.sh 146015 uscita.mp4` (~2,5 min), `bash run.sh` cerca. Quattro forbici avvitate a una lastra di marmo tengono teso un **elastico vero** (240 nodi: cede, rimbalza, si gonfia); dentro caramelle a girandola. Piena, l'elastico si spezza e tutto schizza via; ne arriva una nuova e cade un elastico nuovo (loop senza trucchi). Le forbici **riposano chiuse, si aprono piano e poi scattano**: e' questo che da' l'attesa e lascia passare la caramella (tenute aperte facevano da muro e la pallina restava in una zona). Le colonne "giri" dicono quante volte la caramella cambia zona.
- **Attenzione nei motori in C:** con `-ffast-math` `powf(1-x, ...)` puo' ricevere un numero appena negativo e dare NaN (la pallina sparisce): scrivere sempre `powf(fmaxf(0,1-x), ...)`.
- **`kit/sfera_gelatina/`** (famiglia R, 30/12) — `bash run.sh uscita.mp4` (~20 min di simulazioni + ~65 di render, in sottofondo). Un oggetto rigido cade su un blocco di gelatina **trasparente con rifrazione vera** a 0/25/50/75/100%. `sims.sh` = materiali, `pre.py` = misure del blocco e raggio della sfera, `film.py` = colori, tempi, rallentatore, `r9.c` = luce, marmo, fondale. La superficie segue la simulazione (niente grana). Al 100% il cubo si scioglie e cola oltre il bordo: fermarsi entro il fotogramma ~280 della simulazione, dopo la colata si sfrangia. Provato: crema densa che si richiude sopra la sfera non viene, resta sempre scoperta.
- **`kit/rimonta_soft.py`** — **NON USARE PIÙ (29/12: tagli troppo veloci).** Rimontava i video 0-100% già fatti cambiando ordine e tagliando le pause, con dissolvenze pulite e loop.
- **`kit/musica/`** (trend 5) — `bash run.sh uscita.mp4` (~3 min). Una biglia suona una melodia rimbalzando su barre di ceramica che si colorano. `song.py`: note, tempo, file di barre, traiettoria; lanciato da solo stampa i punti in cui la palla attraversa qualcosa (devono restare sopra -0,02). `film.py`: muro, colori, scritte. Prima del render guarda qualche fotogramma con `film.frame(i)` dopo `python3 bake.py 25`.
- **`kit/disegno/`** (trend 10) — `bash run.sh uscita.mp4` (~12 min: lancialo in sottofondo). 530 biglie cadono a pioggia e formano un disegno dal basso. La caduta si simula prima, poi ogni biglia prende il colore del punto in cui finirà. In `film.py` cambia la forma (`pol` = contorno) e i colori (`C_`, tavolozza in `r.c` TINT/SW1/SW2, 7 colori); `scegli.py` trova la caduta più pulita; `scena.py` vasca, pioli, numero di biglie. Cancella `out.bin` per una caduta nuova.
- **`kit/ciotola/`** (tipo B) — `bash run.sh` cerca i semi buoni, `bash run.sh SEME uscita.mp4`. Biglie di vetro in una ciotola di legno, luce tra le foglie. Varianti: pietra, sabbia, acqua, candela di sera, pioggia su foglie.
- **`kit/soft_ciambella/`** (tipo B) — `bash run.sh` (anteprima `ts.jpg`), `bash run.sh uscita.mp4`. Oggetto lucido che cade a 0/25/50/75/100% di morbidezza. Cambia oggetto, forma della base (`pre.py`), materiali (`r8.c`).

- **`kit/anelli/`** (trend 6) — `bash run.sh uscita.mp4` (~3 min di ricerca + ~22 di render, in sottofondo). Pallina d'oro dentro 12 anelli di perline di vetro che girano: quando trova il varco l'anello si scioglie e le perline riempiono la vaschetta di legno. `scena.py` prova 120.000 partite e tiene quella con le fughe più regolari e con l'ultima verso l'alto (così la pallina atterra sopra le perline e si vede). Ogni urto suona la nota dopo di una melodia di pubblico dominio (`audio.py`, `TH`). `g.npz` si copia da `disegno`.
- **`kit/anelli_conto/`** (trend 6, ricorrenze) — come `anelli`, ma ogni anello rotto cambia il numero al neon acceso sul muro (`neon` in `film.py`: qualunque scritta) e alla fine partono i fuochi (`fuochi`). `bash run.sh uscita.mp4` (~15 min, in sottofondo). Da riusare per conti alla rovescia e feste.
- **`kit/sabbia/`** (trend 13) — `bash run.sh uscita.mp4` (~11 min). Campo di altezze vero: la sfera scava, la sabbia frana e si mescola, sotto c'è lo strato colorato, alla fine un rastrello cancella tutto e il video ricomincia **senza stacco** (anche l'audio). In `film.py`: percorso (`r`, `x`, `y`), colori (`PAL`), sabbia nera o chiara (`DARK`), tempi, luce (`sun`: a disegno finito fa il giro e le ombre si muovono). Anteprima: `python3 still.py t.jpg 0.4 11 22 25`.

- **`kit/galassia/`** (trend 17) — `bash run.sh uscita.mp4` (~13 min). Fluido vero (vorticita su griglia) con 3 milioni di granelli di mica e lustrini esagonali. Gocce, tempi, posizioni e colori in `DR` e `PAL` (`film.py`). La camera entra in un lustrino e dentro c'e di nuovo la ciotola: il film e' un anello e `ruota.py` sceglie da che fotogramma farlo partire (parti sempre dalla galassia gia formata: e' il gancio). Anteprima: `python3 still.py t.jpg 0 3 8 12`.
- **`kit/incastri/`** (trend 18) — `bash run.sh uscita.mp4` (~35-55 min, in sottofondo). Dal 30/12 ritmo lento: 21,7 s, un pezzo ogni 1,15 s circa (`KV` = lentezza dell'avvicinamento), render ~75 min. Quindici sagome di metallo in una pietra coi fori: `shape` (disegno delle sagome), `COL`, `ANG`, `SQ` (chi arriva, quando, come: `drop`, `spin`, `slide`, `flip`, `sink`). Alla fine il piatto sotto si sfila, tutto cade e il video si riattacca. Anteprima: `python3 still.py t.jpg 0 2.1 5.4 10.4 12.5`.
- **Gara, partenza (29/12):** il cancelletto si apriva dopo 3,2 s fermi, proprio quando la gente andava via (visione media 3,1 s). Ora si apre a 0,35 s (`gate` nel json). Con `k` scegli una gara in cui chi vince resta davanti anche dopo l'arrivo. La gara 02 (YT 05/01) ha ancora la partenza lenta: rifarla prima, se c'e tempo.

## In magazzino (già pronti, da usare per riempire i buchi)
(vedi registro, righe "pronto")

## Registro
| Data uscita | Canali | Tipo o n. trend | Video | Note |
|---|---|---|---|---|
| **03/01 01:00** (YT 05/01 a mano) | IG, TT, poi YT | **C** aghi | Bolle di sapone contro cinque aghi da ricamo, da 1 a 203 e poi scoppio a onda (motore `cerchio_spilli`, seme 396614, 18,7 s, loop) | attesa 4,1 s con 7 colpi a vuoto, 4 per un pelo; finale nuovo (g): scoppia tutto a onda e ne resta una; lino crema, faggio, tela melanzana; asset `6b38a56aab26feef8bb5cb63`; "Don't pop the bubble… how long will it survive? 🫧" |
| **03/01 20:00** (YT 04/01 a mano) | IG, TT, poi YT | **C** forbici nuove | Quattro forbici turchesi e un elastico rosso: caramelle a girandola da 1 a 494, poi l'elastico si spezza (motore `cerchio_caramelle`, seme 146015, 17,1 s, loop) | attesa 4,4 s con 9 colpi a vuoto, 6 per un pelo; finale (c) il cerchio cede; carta a righe rosa, marmo bianco; asset `6b38a56c4d8747557a1d6ceb`; "Every snip makes two… how many before it snaps? 🍬✂️"; ha preso il posto della gara 01 |
| **02/01 01:00** (YT da mandare a Diego) | IG, TT, poi YT | **C** ghigliottina | Tre lame che cadono, biglie di vetro con spirale, la biglia d'oro sfiorata 22 volte e mai presa; da 2 a 153 (motore `cerchio_ghigliottina`, seme 204, 22,9 s, loop) | attesa 4,2 s con 8 mancate; finale nuovo (e)+F4: resta intera l'oro e la camera ci entra; muro verde petrolio, noce, betulla; asset `6b360274c0386f9d1330f5b0`; "Will it ever catch the gold one? 👀" |
| **02/01 20:00** (YT da mandare a Diego) | IG, TT, poi YT | **C** tagliauova | Metallo liquido affettato da due tagliauova a fili: 1 pallina, 309 gocce vere, poi di nuovo una (motore `cerchio_tagliauova`, seme 3024, 20,4 s, loop esatto) | attesa 3,8 s con 3 colpi a vuoto; finale (a) fusione a catena; piastrelle menta, smalto bianco, rosso; asset `6b360276c0386f9d1330f5b1`; "How many drops are hiding in one ball? 🫧" |
| 30/12 ~19:39, a mano da Diego | TT (IG e YT liberi) | **C** lancette | Orologio con le lancette affilate, da 1 a 2.027 palline a mezzanotte (motore `cerchio_orologio`, seme 32, RS 32, 21,5 s, loop) | chiesto da Diego in chat e consegnato a lui; "How many by midnight? 🕛"; NON riprogrammarlo su TikTok |
| 27/12 18:19 | IG, TT, YT | 4 | Biglie nella ciotola di legno | "Watch until the last marble drops" |
| 28/12 01:00 (YT 05/01 22:24) | IG, TT, YT | 2 | Gara 02: legno chiaro su muro salvia, scalini e bivio (vince VERDE) | P4; pista 22, asset `6b31513a31be2c2330812756` |
| 28/12 20:00 | IG, TT | 1 | Tre forbici che mancano la pallina 4 volte in modo naturale, poi 2.000 palline | P1, F1; asset `6b32a0106955cd125531b127`, seme 182587 |
| 28/12 18:25 | YT | 1 | Stessa idea, prima versione con rallentatore (giudicata troppo forzata) | https://www.youtube.com/shorts/bI3_OUfU47c; non riusare |
| 29/12 01:00 (YT 29/12 18:30) | IG, TT, YT | 3 | Ciambella oro rosa su marmo nero, montaggio veloce (11,6 s) | F8; asset `6b324eeb2c1cb6480d44c3de`; su YouTube versione lenta da 22,9 s, asset `6b3372e6ad5661ec9cd7769f` (confronta i risultati) |
| 29/12 20:00 (YT 01/01 22:12) | IG, TT, YT | 5 | Biglia che suona l'Inno alla gioia su 30 barre che diventano arcobaleno | asset `6b315592c2cd4dec1cd78cd4` |
| 05/01 01:00 (YT 04/01 22:21) | IG, TT, YT | 3 | Palla d'oro su marmo verde **al contrario**, da 100% liquida a 0% solida | P2, F7; asset `6b324eec2c1cb6480d44c3e1`; spostato dal 30/12 su nota del Boss (troppo vicino al soft del 29/12) |
| 30/12 20:00 (YT 30/12 a mano da Diego) | IG, TT, YT | **C** pistoni | 4 pistoni cromati schiacciano una pallina di gelatina rossa finché ce ne sono 230 e si bloccano, poi si fondono in una (motore `cerchio_pistoni`, seme 12, loop perfetto, 21,4 s) | P9, F6; asset `6b34aec7e91b07b2f62eca6b`; "How many before the pistons jam? 👀" |
| (tolto) | - | 10 | "Guess the picture": 530 biglie formano un cuore arcobaleno | fuori dalla nuova linea, non usare; asset `6b31596b31d7481c3e9765cb` |
| (tolta il 02/01) | - | 2 | Gara 01: noce e bambù, pioli, 3 tunnel (vince BLU), rifatta con partenza immediata, 17 s | P4; pista `mano`, seme 115 (`gate` 0.35, `k` 27); asset `6b336280720ff4eb2bf15c82`; spostata dal 31/12 su nota del Boss |
| 30/12 01:00 (YT da programmare, 06/01 22:27) | IG, TT, poi YT | 17 | Gocce di lustrini che diventano una galassia, la camera entra in un lustrino (motore `galassia`, loop perfetto, 13,5 s) | P2, F4; asset `6b335c9f366ceb3c11b4259d`; titolo YT "Look closer… every drop is a galaxy 🌌" |
| 31/12 01:00 (YT da programmare, 07/01 22:30) | IG, TT, poi YT | 18 | 15 forme di metallo che entrano al primo colpo, poi cade tutto (motore `incastri`, loop, **versione lenta da 21,7 s del 30/12**) | P3, F3; asset `6b34bb22c0386f9d132e93a5` (la veloce era `6b33627e6955cd125532ff36`); titolo YT "15 shapes. Everything fits, first try 🧩" |
| 31/12 20:00 (YT: file mandato a Diego il 31/12 mattina, da caricare a mano entro le 18:30) | IG, TT, YT | 6 | Capodanno: 10 anelli = conto alla rovescia 10→2027, fuochi (motore `anelli_conto`) | P8, F9; asset `6b327f9fad5661ec9cd5c28a` |
| **01/01 20:00** (era 02/01 01:00; YT da mandare a Diego, dal 31/12 in poi) | IG, TT, poi YT | **R** sfera su gelatina | 0-100% soft: sfera d'acciaio che cade su un cubo di gelatina trasparente (blu, turchese, verde, arancio, fragola); al 100% si scioglie e cola sul marmo bianco (motore `sfera_gelatina`, 22,3 s: tolti 0,6 s di immagine ferma dopo il primo rimbalzo) | P9, F7; asset `6b34ca5d87c7f094fe87f813`; "0% to 100% soft… wait for 100% 🍓" |
| **pronto**, non prima del 07/01 | da programmare su IG, TT, YT | 6 | Pallina d'oro che scappa da 12 anelli di perline di vetro (`anelli`) | asset `6b321000238beac1b2275863`; testo "Can it escape 12 rings of glass? 🔮" |
| 01/01 01:00 (YT 03/01 22:18) | IG, TT, YT | 13 | Sfera d'acciaio che scopre un arcobaleno sotto la sabbia nera (motore `sabbia`, loop perfetto) | F5; asset `6b321002615848b06c5e3c81` |

**Da rifare più lenti, richiesta di Diego del 29/12 (precedenza su tutto):**
1. **Incastri**: fatto il 30/12.
2. **Palla d'oro al contrario** (IG e TT 05/01 01:00, YT 04/01, asset `6b324eec2c1cb6480d44c3e1`): era passata da `rimonta_soft.py`. Rifalla intera dal motore, senza tagli, con i tempi nuovi, e sostituiscila nei 3 post.
3. **Gara 02** (YT 05/01): vecchia, partenza lenta e biglie piccole: rifare con inquadratura stretta o sostituire.

**Da fare alla prossima esecuzione (scritto il 02/01):**
- Liberi su IG e TT, in ordine: **04/01 01:00 (C)**, **04/01 20:00 (C)**, 05/01 20:00 (C), 06/01 01:00 e 20:00 (C). Il 05/01 01:00 c'e' ancora la palla d'oro (R, giorno sbagliato): quando c'e' il C che la sostituisce portarla, rifatta lenta, al 07/01 01:00.
- Prossimi C, tutti con l'attesa: **04/01 01:00 martello o pressa** (schiaccia; legno o gomma), **04/01 20:00 diaframma o cerniera lampo**; poi timbro, stampini, pendolo. Forbici di nuovo dal 06/01, aghi dal 09/01. Materiali da non usare: bolle e caramelle subito, vetro con spirale e metallo liquido fino al 09/01. Finali da usare: (b) l'attrezzo non ce la fa piu', (d) l'attrezzo si rompe, (f) fuga; (c), (e), (g) e (a) appena usciti. Basi pronte: `cerchio_base`, `cerchio_spilli` (telaio, schiuma), `cerchio_caramelle` (elastico), `cerchio_ghigliottina` (attrezzi che cadono).
- Prossimi R: **facce: fetta di formaggio sull'hamburger (07/01 20:00)**, palla d'oro lenta (07/01 01:00), sabbia cinetica tagliata e rulli su gelatina (08/01). Il motore `facce` e' nuovo: iniziarlo qualche giorno prima.
- YouTube a mano: consegnati a Diego i file fino al **05/01** (31/12 Capodanno, 01/01 sfera su gelatina, 02/01 biglia d'oro, 03/01 gocce, 04/01 forbici e caramelle, 05/01 bolle e aghi). Dal 06/01 servono altri. I file di Buffer non si scaricano da qui: mandare il video a Diego nello stesso giro in cui si rende. Il 02/01 su Buffer non risultavano ancora usciti Short dopo il 30/12.
- YouTube su Buffer: restano programmati sabbia 03/01 e palla d'oro 04/01 (andranno in errore, non riprovarli); in errore ciambella 29/12 e Capodanno 31/12.
- Lunedi 04/01: metriche complete, confronto attrezzi, 2 varianti del migliore, 1-2 WebSearch.

## Come stanno andando (aggiornato il lunedì)
- **02/01/2027** (lettura Buffer dell'1/1 sera) — TikTok: **tre forbici 82.369** (6,1 s), pistoni 5.935 (8,0 s), **orologio 488** (5,7 s, dopo 2 giorni: senza attesa non parte, come diceva Diego), Capodanno 339 (5,0 s), incastri 251 (4,6 s), sabbia 246 (9,4 s), sfera su gelatina 190 nelle prime 2 ore e mezza (6,1 s). Instagram: orologio 1.836 (10,4 s), ciambella 1.678, tre forbici 1.459 (11,1 s), sabbia 1.301 (8,7 s), incastri 1.260, Capodanno 1.223, pistoni 220 (11,5 s).
- **31/12/2026 mattina** — TikTok: **pistoni 5.580 visualizzazioni nelle prime 4 ore (lettura delle 00:25), visione media 8,1 s (la migliore finora)**; tre forbici salite a **44.480** (6,5 s); ciambella 368 (5,9 s), Inno alla gioia 237, gara 02 234, galassia 194 (2,6 s), incastri non ancora misurato. Instagram: ciambella 1.663 (7,8 s), tre forbici 1.455 (11,1 s), Inno 237, galassia 128. I due C sono gli unici sopra 5.000 su TikTok: la regola dell'attesa e la nuova linea reggono.
- **30/12/2026** — TikTok: **tre forbici 27.047 visualizzazioni** (6,6 s medi), ciambella 355 (6,0 s), gara 02 233 (3,2 s), Inno alla gioia 232 (1,9 s), ciotola 228 (5,4 s), galassia 78 dopo 20 minuti (2,3 s). Instagram: ciambella 1.656 (7,8 s), tre forbici 1.446 (11,1 s), ciotola 705 (9,8 s), gara 02 129 (5,0 s). Conferma la nuova linea: vincono il cerchio che divide e il soft.
- **29/12/2026** — TikTok: **le tre forbici (trend 1) 5.561 visualizzazioni in 12 ore**, visione media 7,8 s: il migliore finora. Ciotola 226 (5,5 s), gara 02 229 (3,1 s), ciambella 224 in 7 ore (5,2 s). Instagram: ciotola 694 (9,9 s), gara 02 128 (4,9 s). YouTube: 5 e 0. Indicazione: crescita continua e fuga funzionano, le partenze ferme no.
- **28/12/2026** — dati ancora pochi (2 video usciti). TikTok: biglie nella ciotola 224 visualizzazioni in 14 ore, visione media 5,4 s; gara 02 (01:00) 87 in 6 ore e mezza, visione media 3,1 s. Instagram e YouTube: Buffer non ha ancora le metriche. TikTok non è fermo a zero. Per ora la visione media è bassa: il primo secondo conta più di tutto.
