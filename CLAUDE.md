# Capodanno 28: regole del progetto

Sito di go per due, regalo di compleanno. Online su https://andreottiviii-progetti.github.io/capodanno-28/ (GitHub Pages, repository pubblico `andreottiviii-progetti/capodanno-28`). Il vecchio indirizzo `andreottiviii.github.io/capodanno-28/` rimanda qui passando da davidecaniatti.com.

- **Niente API di Claude**: il maestro usa solo spiegazioni locali (lezioni, lessico, risolutore).
- **Progressi online col token**: repository privato `AndreottiVIII/capodanno-28-progressi`, un file per giocatore. Chiave GitHub limitata a quel repo, senza scadenza, in `token-progressi.txt` (escluso da git), cifrata in `js/chiave.js` con la password (`tools/chiave.ps1`). La password non va mai scritta in file né in chat. Claude non genera chiavi.
- **Commit senza firma di Claude**: il repository è pubblico, quindi niente righe Co-Authored-By.
- **Prima di pubblicare**: cambia `VERSION` in `sw.js`; nessun file sopra 2 MB; collaudo con `tools/collaudo.js` (vedi README).
- **Problemi e lezioni**: ogni posizione nuova si verifica con il risolutore prima di pubblicarla.
- Decisioni e passi in `JOURNAL.md`, in coda.
