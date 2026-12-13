# 02 · Motivazione urlata (italiano)

Una voce che **urla** a chi guarda di alzarsi e muoversi ("Che cazzo ci fai seduto su quella sedia? Alzati!"). Un omino fa ogni ordine (si alza, butta il telefono, esce, cammina, corre, si allena) e le parole compaiono **giganti al centro, una alla volta, a tempo con la voce**.

## Regole fisse
- Durata 15–25 s, verticale 1080×1920.
- **Voce**: ElevenLabs, modello `eleven_v4`, voce *MarcoTrox* (`W71zT1VwIFFx3mMGH2uZ`), con tag `[shouting]`, `[angry]`, `[intense]` e finale `[calm, deep]`. Una sola generazione (`generations_count: 1`). Il file si scarica da elevenlabsusercontent.com, già consentito.
- **Tempi parola per parola** presi dai timestamp di ElevenLabs (`creative_get_flow_run_status` → `words`).
- **Stile grafico**: colori pieni da poster che cambiano a ogni frase (arancio, blu, fucsia, verde, giallo, rosso), raggi sullo sfondo, omino nero spesso, parole in Anton bianco con bordo nero (le più forti in giallo con scossa dello schermo).
- Audio: voce + effetti (colpi sulle urla, passi, telefono che si rompe…), niente musica salvo richiesta.
- Finale calmo e potente (es. "Tra un anno… ringrazierai te stesso").
- Le parolacce spingono meno sui social: se serve si fa una versione con il "bip".

## Già fatti
- **Alzati dalla sedia**: poltrona → in piedi → telefono rotto → scarpe → esce → 10.000 passi → corre/suda/bilanciere → alba sulla collina. Codice in `codice/alzati_dalla_sedia` (contiene anche `stick()`, l'omino a snodi riusato dalle altre categorie).

## Idee da fare
- "Spegni quel telefono e apri un libro."
- "Sono le 7. Il letto non ti paga le bollette."
- "Smettila di dire domani."
- "Ti lamenti del fisico? Vai in palestra."
- "Nessuno verrà a salvarti."
