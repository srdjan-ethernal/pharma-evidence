# Predlog evidencije pretrage i izbora korpusa

Status: **NACRT, NIJE ODOBREN NI POPUNJEN**. Verzija 0.1, 25.12.2026. Kopirati u odobreno privatno skladište; jedan zapis po izvršenoj pretrazi i zaseban zapis za svako ponavljanje. Ovaj javni obrazac ne dokazuje da je pretraga sprovedena. Dopunjuje [protokol pilota](PILOT_PROTOCOL.md) i [proveru pojedinačnih izvora](SOURCE_CHECKS.md).

## Provereni nalazi i ograničenja

Provereno 25.12.2026: [NLM obuka](https://www.nlm.nih.gov/oet/ed/pubmed/mesh/mod02/01-100.html) opisuje automatsko mapiranje i CSV izvoz istorije sa originalnim upitom, prevodom, filterima, redosledom, brojem rezultata i vremenom. [PubMed User Guide](https://pubmed.ncbi.nlm.nih.gov/help/), ažuriran 30.09.2026, navodi da deo postavki nije u URL-u, da istorija ističe nakon osam sati neaktivnosti i da su standardni prikaz/izvozi rezultata ograničeni na 10.000 zapisa. To su svojstva PubMed-a, ne svih bibliografskih platformi. Sačuvana istorija ne garantuje iste buduće rezultate.

**Predlog projekta:** evidencija izbora korpusa mora ostati odvojena od anotacija. Bibliografsko podudaranje odabranih radova ne dokazuje potpunost pretrage. Broj pogodaka nije broj pacijenata, jedinstvenih studija ili podobnih dokumenata. Nema tvrdnje o sistematskom pregledu, regulatornom praćenju literature ili izmerenoj osetljivosti pretrage.

## Prazan obrazac za privatnu kopiju

Prazno znači nepopunjeno, nikada nula. Planirane vrednosti jasno razlikovati od stvarno zabeleženih. Upit i prevod čuvati kao puni tekst, bez skraćivanja.

| Stavka | Vrednost za popunjavanje |
| --- | --- |
| ID pretrage, verzija protokola, šifra izvršioca i proveravača | |
| Baza i platforma/interfejs; datum i vreme izvršenja sa vremenskom zonom | |
| Obuhvat: lekovi, period, jezici i tipovi publikacija; razlog ograničenja | |
| Tačno unet upit i kompletan izvršeni prevod/Search Details | |
| Filteri, izabrano polje datuma i granice intervala; sortiranje | |
| Upozorenja platforme, neuspeh ili nedostupan prevod; privatni dokaz | |
| Ukupan prijavljeni broj pogodaka | |
| Izvezeni broj redova i jedinstvenih identifikatora; format i obuhvat izvoza | |
| Privatna referenca sačuvane istorije, izvoza identifikatora i dokaza | |
| Pravilo uzorkovanja usvojeno pre anotacije; za podskup način izbora/seed ako postoji | |
| Duplikati, nepreuzeti, isključeni sa razlozima, zadržani i još nerešeni | |
| Veza identifikatora rezultata sa lokalnim document_id ili razlog zašto nije uvezen | |
| Prethodni ID pretrage, razlog ponavljanja i opis promena | |

## Kontrola pre predaje anotatorima

1. Sačuvati originalni upit i prevod, uključujući pune izraze na koje se odnose privremeni brojevi poput `#1`. Sam URL ili snimak broja pogodaka nije dovoljna projektna evidencija. Ako platforma nema prevod, zabeležiti to ograničenje.
2. Uporediti ukupan broj pogodaka sa obuhvatom stvarnog izvoza. Zabeležiti izabrane stranice/podskup, ograničenja, greške i nedostajuće identifikatore. Za veliki skup unapred dogovoriti dozvoljen način izvoza ili particionisanja, uz proveru preklapanja i praznina; ne nazivati ograničen izvoz celim korpusom.
3. Ako se uzima podskup, sačuvati okvir uzorkovanja i pravilo izbora. Prvih nekoliko rezultata po relevantnosti nije automatski reprezentativan uzorak. Duplikate radova razlikovati od povezanih studija/slučajeva; ručna stručna provera ostaje potrebna.
4. Zadržati vezu od rezultata do uvezenog dokumenta ili razloga isključenja/nedostupnosti. Sačuvati i neuspehe. Ponovljenu pretragu evidentirati kao novi pokušaj, bez prepisivanja prethodnog izvoza.
5. Privatni dokaz, identifikatori, dozvole i materijal ostaju u odobrenom skladištu. Ne koristiti podatke pacijenata ili neobjavljene dokumente kao spoljašnje upite. Ovaj obrazac nije registar prava obrade, import format niti tehnička blokada aplikacije.

Strategija, baze, uzorak i odgovorna lica tek treba da budu dogovoreni sa departmanom. U ovoj iteraciji nisu izvršeni pretraga pilot-korpusa, preuzimanje radova, anotacija ili model evaluacija. Postojeći CLI proverava dostavljeni snimak; ne može potvrditi potpunost prethodne pretrage ili izabranog uzorka.
