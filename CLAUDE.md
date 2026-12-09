# Weiqi (nome di lavoro: Capodanno 28): regole del progetto

Sito di go per due, regalo di compleanno. Dal 9/12/2026 si chiama **Weiqi** ed è online su https://davidecaniatti.com/weiqi/ (GitHub Pages, repository pubblico `AndreottiVIII/weiqi`; la cartella locale resta `capodanno-28`). Aperto a tutti senza codice; la password serve solo ai due giocatori per i progressi online. **Mai indicizzato**: `noindex` in ogni pagina HTML, fuori dalla sitemap di davidecaniatti.com, nessun link dal sito. Il vecchio indirizzo `andreottiviii-progetti.github.io/capodanno-28/` rimanda qui.

- **Niente API di Claude**: il maestro usa solo spiegazioni locali (lezioni, lessico, risolutore).
- **Progressi online col token**: repository privato `AndreottiVIII/capodanno-28-progressi`, un file per giocatore. Chiave GitHub limitata a quel repo, senza scadenza, in `token-progressi.txt` (escluso da git), cifrata in `js/chiave.js` con la password (`tools/chiave.ps1`). La password non va mai scritta in file né in chat. Claude non genera chiavi.
- **Commit senza firma di Claude**: il repository è pubblico, quindi niente righe Co-Authored-By.
- **Prima di pubblicare**: cambia `VERSION` in `sw.js`; nessun file sopra 2 MB; collaudo con `tools/collaudo.js` (vedi README).
- **Problemi e lezioni**: ogni posizione nuova si verifica con il risolutore prima di pubblicarla.
- Decisioni e passi in `JOURNAL.md`, in coda.
