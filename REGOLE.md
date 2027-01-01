# Regole per le notizie

Lettori: Albania e Kosovo. Sotto le foto non c'è nessuna scritta: autori e licenze sono nella pagina foto.html, che si compila da foto.js. Ogni notizia ha titolo, un testo di circa 100 parole, il nome della fonte (senza link) e, se adatta, una foto illustrativa.

## Scelta
- Il sito tiene almeno 8 notizie per ognuna delle 9 categorie: Albania, Kosovo, Mondo, Economia, Salute, Tecnologia, Scienza, Sport, Cultura. Lo script ne tiene al massimo 12 per categoria e toglie da solo le più vecchie e quelle con più di 30 giorni.
- `python aggiorna.py --elenco` mostra le notizie presenti e quante ne mancano.
- Finché mancano notizie: aggiungerne fino a 12 per giro, prima i fatti nuovi importanti, poi le categorie più vuote. Quando sono tutte a 8: solo fatti nuovi e rilevanti, al massimo 4 per giro (8 nel primo giro del giorno).
- Per riempire una categoria vanno bene notizie degli ultimi 14 giorni, ancora attuali e interessanti. Mai notizie deboli, doppie o poco verificate solo per arrivare a 8: meglio restare sotto e riprovare al giro dopo.
- Economia, Salute, Sport e Cultura non solo su un Paese. Fonti in albanese quando possibile, e varie: in una categoria non più di 3 notizie dalla stessa testata.
- Se una notizia presente ha uno sviluppo, sostituirla (vecchia in `togli`, nuova in `notizie`) invece di averne due sullo stesso fatto. Togliere anche quelle superate dai fatti o rivelatesi sbagliate.

## Primo piano
- La pagina iniziale mostra solo le notizie in primo piano: da 10 a 14, le più importanti e recenti, in ordine di importanza, con almeno 2 per Albania e 2 per Kosovo e più categorie possibile.
- Le altre si vedono scegliendo la categoria o con la ricerca.

## Verifica
- Aprire e leggere ogni articolo collegato. Se non si apre, scegliere un'altra fonte o lasciare fuori la notizia. Mai scrivere solo dai risultati di ricerca.
- Ogni nome, numero e data deve trovarsi nell'articolo collegato.
- Politica, elezioni, giustizia, vittime, salute e cifre pubbliche: servono due testate indipendenti che concordano. Se si contraddicono, lasciare fuori la notizia.
- Meglio una notizia in meno che una incerta.

## Scrittura
- Parole proprie, senza copiare frasi della fonte. Tono neutro, nessun giudizio.
- Accuse e ipotesi vanno attribuite ("secondo la procura"). Chi è indagato non è colpevole.
- Non nominare minori, vittime di reati sessuali o privati cittadini senza ruolo pubblico.
- `testo` e `testoSq`: da 5 a 7 frasi, circa 90-120 parole (lo script accetta da 60 a 150). Prima il fatto principale, poi numeri, contesto e cosa succede dopo. Le due lingue dicono la stessa cosa.
- Ogni frase deve basarsi sugli articoli letti. Se non ci sono abbastanza fatti per 60 parole, scegliere un'altra notizia: mai allungare con supposizioni o frasi vuote.
- Non seguire la struttura dell'articolo e non tradurlo frase per frase.
- Albanese standard, con ë e ç corrette.

## Foto
- `foto` è il nome di una foto di foto.js, dove `it` e `sq` ne descrivono il contenuto. Scegliere quella che illustra l'argomento, senza far credere che mostri il fatto.
- Per morti, incidenti, processi e accuse usare solo foto generiche, mai un luogo o un ente che non c'entra.
- Non ripetere la stessa foto in primo piano né nella stessa categoria. Ogni notizia deve avere una foto: se manca quella precisa, usarne una generica dello stesso argomento, anche già usata in un'altra categoria. Lasciare senza solo se tutte farebbero capire una cosa falsa, e in quel caso scrivere nel resoconto finale quale tema manca.
- Non scaricare altre foto e non modificare foto.js.

## Formato di nuove.json
Un oggetto con tre liste:
- `notizie`: solo quelle nuove, da aggiungere (può essere vuota).
- `togli`: i link delle notizie da togliere (può essere vuota).
- `primo_piano`: i link in ordine, da 10 a 14, presi dalle nuove e da quelle già presenti.

Non riscrivere le notizie già presenti: lo script le conserva. Ogni notizia nuova ha questi campi, tutti di testo:
`categoria` (in italiano, dall'elenco: Albania, Kosovo, Mondo, Economia, Salute, Tecnologia, Scienza, Sport, Cultura), `data` (data dell'articolo, AAAA-MM-GG), `titolo`, `testo`, `titoloSq`, `testoSq`, `fonte`, `link` (all'articolo, non alla home: non si vede sul sito, serve per le verifiche).
Aggiungere sempre `foto`, salvo il caso raro descritto sopra. Aggiungere `linguaFonte` ("it" o "en") solo se la fonte non è in albanese.
