# 01 · Aura in inglese (omini stilizzati)

Video motivazionali "aura" in **inglese**: una storia di tutti i giorni che all'inizio non si capisce, un'umiliazione, il lavoro silenzioso e il ribaltamento finale. Riferimento di genere: motionhabitsclub, ma **senza copiarlo** (niente muro di mattoni con lampada, niente tubi di soldi, niente lance). Regole di stile dettagliate in `STILE.md`.

## Regole fisse
- Durata 20–40 s, verticale 1080×1920, 30 fps.
- **Senza musica**: solo effetti sonori fatti col codice. La musica la aggiunge Diego se la chiede.
- **Scritte al centro** dello schermo (fascia y 1100–1450), mai in fondo né sui bordi.
- Le frasi dei personaggi vanno in **fumetti** con un "pop" quando appaiono.
- Finale: frase potente su due righe, la seconda in rosso.
- Niente etichetta AI.

## Già fatti
| Video | Idea | Codice |
|---|---|---|
| FAST vs DEEP | uno costruisce veloce, l'altro scava le fondamenta → terremoto | `codice/fast_vs_deep` |
| The Chair Turns | il capo umilia lo stagista → 4 anni dopo il colloquio, la poltrona si gira | `codice/the_chair_turns` (pubblicato il 13/12 con canzone; YouTube il 14/12) |
| Every NO Became a Brick | 100 porte, 100 NO → ci costruisce un palazzo, ora bussano loro | `codice/every_no` |

## Idee da fare
- The Last Light: lo deridono perché di notte costruisce una lampada → blackout, l'unica luce è la sua.
- The Laughing Rain: le offese cadono come pioggia → lui le raccoglie e fa crescere un albero.
- 1% Better vs 1% Worse: due palline su un piano inclinato, dopo 365 giorni 1,01³⁶⁵ ≈ 37.
- Overthinker vs Doer · Talent vs Discipline (razzi) · Comfort zone (bolla) · One skill vs many (corda) · Spender vs Saver (vasche).

## Nota tecnica
I file Python si importano a vicenda: `the_chair_turns/video.py` contiene gli aiuti di base (testi, fumetti, omini) ed `every_no` li riusa. Rendering con cairocffi e ffmpeg. Gli effetti sonori sono generati con numpy (`sfx.py`).
