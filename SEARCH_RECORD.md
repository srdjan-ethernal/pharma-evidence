# Predlog evidencije pretrage i izbora korpusa

Status: **NACRT, NIJE ODOBREN NI POPUNJEN**. Verzija 0.4, 28.12.2026. Kopirati u odobreno privatno skladište; jedan zapis po izvršenoj pretrazi i zaseban zapis za svako ponavljanje. Ovaj javni obrazac ne dokazuje da je pretraga sprovedena. Dopunjuje [protokol pilota](PILOT_PROTOCOL.md) i [proveru pojedinačnih izvora](SOURCE_CHECKS.md).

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
| Verzija MeSH korišćena pri pripremi upita, datum provere i dokaz; nepoznato navesti izričito | |
| Upozorenja platforme, neuspeh ili nedostupan prevod; privatni dokaz | |
| Ukupan prijavljeni broj pogodaka | |
| Izvezeni broj redova i jedinstvenih identifikatora; format i obuhvat izvoza | |
| Privatna referenca sačuvane istorije, izvoza identifikatora i dokaza | |
| Pravilo uzorkovanja usvojeno pre anotacije; za podskup način izbora/seed ako postoji | |
| Duplikati, nepreuzeti, isključeni sa razlozima, zadržani i još nerešeni | |
| Veza identifikatora rezultata sa lokalnim document_id ili razlog zašto nije uvezen | |
| Prethodni ID pretrage, razlog ponavljanja i opis promena | |
| Svrha ponavljanja: novi zapisi, ponovna provera ranijeg skupa ili oba; odgovorna osoba | |
| Poslednje uspešno izvršavanje i poslednji pokušaj, zasebni ID-evi/statusi | |
| Izabrano polje/tag datuma; fiksne granice i obrazloženje; izvorna relativna formulacija ako postoji | |
| Dogovoreno preklapanje intervala, nepokriven period i plan nadoknade posle neuspeha | |
| Novi identifikatori, ponovo pronađeni identifikatori i promene ranijih zapisa, odvojene evidencije | |
| Stručni pregled prevoda/sintakse: proveravač, datum, uočene razlike i odluka | |
| Privatna evidencija unapred odabranih kontrolnih primera i ishoda provere upita | |

## PubMed: nameravani upit nije isto što i izvršeni prevod

Detalji iz [NLM vodiča, Phrase searching i Wildcards](https://pubmed.ncbi.nlm.nih.gov/help/), provereni 26.12.2026: wildcard isključuje automatsko mapiranje termina (ATM) i uključivanje užih MeSH pojmova. Ako fraza pod navodnicima nije u indeksu fraza, PubMed ignoriše navodnike, primenjuje ATM i prikazuje upozorenje. To su dokumentovana pravila PubMed-a, ne svih baza, niti nova izmena NLM-a.

**Predlog provere pre izbora korpusa:** drugo odgovorno lice poredi nameravane pojmove sa celim izvršenim Search Details prevodom i upozorenjima. Zabeležiti da li su sinonimi, dogovorene varijante naziva leka, fraze, polja i Booleove zagrade obuhvaćeni kako je planirano. Ne pretpostavljati da dodavanje `*` samo proširuje isti skup ili da navodnici garantuju izvršenu pretragu tačne fraze. Izmenu dokumentovati novim pokušajem i obrazložiti; ne prepisivati prethodni rezultat.

U privatnoj kopiji ponoviti red za svaki unapred odabrani, dozvoljeni kontrolni primer:

| Lokalni ID/odobreni identifikator | Zašto se očekuje u obuhvatu; poreklo izbora | Pronađen / nije pronađen / nije provereno | Objašnjenje, dokaz i odluka proveravača |
| --- | --- | --- | --- |
| | | | |

Nepronađen primer zahteva ispitivanje: može nedostajati zapis ili indeksiranje, biti van dogovorenog obuhvata ili ukazati na problem upita. Ne zaključivati automatski da je upit pogrešan, niti menjati obuhvat samo radi pronalaska svih primera. Nalaz i razloge zadržati i kada upit ostaje isti. Kontrolni primeri korišćeni za razvoj upita nisu automatski nezavisne reference za model. Njihova uspešna pretraga nije procena ukupne osetljivosti ili reprezentativnosti korpusa.

Ovaj deo je nepopunjen predlog ljudske provere; nema izvršenih upita, stvarnih identifikatora, izmerenog obuhvata, automatskog popravljača sintakse ili promene CLI-ja.

## Ponovljene PubMed pretrage: datum rada nije datum zapisa

Novi detalji iz [PubMed User Guide](https://pubmed.ncbi.nlm.nih.gov/help/), provereni 26.12.2026: `[dp]` označava datum objavljivanja; `[crdt]` prvo stvaranje zapisa. NLM navodi da je `[crdt]` često obuhvatniji za redovnu proveru novih zapisa zbog kašnjenja dostave. `[edat]` služi obradi/sortiranju i za radove dodate više od godinu dana posle objavljivanja može biti vraćen na datum objavljivanja, uz izuzetke. Tagovi nisu međusobno zamenljivi.

**Predlog projekta, nije usvojena strategija praćenja:** za svako ponavljanje razdvojiti naučni period obuhvata od intervala otkrivanja novih zapisa. Sačuvati izvršeni upit, tačan tag i fiksne granice, čak i kada je korišćen relativni prozor. Datum lokalnog importa nije nijedan od navedenih PubMed datuma. Ne menjati naučni obuhvat samo da bi se povećao broj pogodaka.

Kod neuspeha pretrage/izvoza zabeležiti pokušaj i sačuvati poslednje uspešno pokriće; ne pomerati ga na datum neuspeha. Tim treba unapred da odredi preklapanje, kontrolu granica i nadoknadu praznina, bez univerzalnog broja dana u ovom nacrtu. Ponovo pronađene identifikatore usaglasiti sa ranijim izvozom, a izmenjene ranije zapise pregledati zasebno. Prozor novih zapisa sam po sebi ne dokazuje obuhvat naknadnih izmena; kontrola statusa izvora iz [SOURCE_CHECKS.md](SOURCE_CHECKS.md) ostaje zasebna.

### Izmišljene situacije za proveru postupka

Ovo su hipotetički datumi i ishodi, bez stvarnih PMID oznaka, rezultata ili izvršenih upita.

| Situacija | Predlog kontrole |
| --- | --- |
| Rad objavljen 2024. dobija prvi zapis 25.12.2026. | Decembarski interval samo po `[dp]` ne predstavlja proveru svih decembarskih novododatih zapisa. Zabeležiti odvojeno objavljivanje i stvaranje zapisa; odsustvo pogotka nije dokaz nepostojanja rada. |
| Poslednji uspešan izvoz je 18.12.2026; pokušaj 25.12.2026. je neuspešan; sledeći pokušaj je 26.12.2026. | Ne proglasiti period do 25.12. pokrivenim. Nadoknaditi dogovoreni interval od poslednjeg uspešnog pokrića, uz usaglašavanje preklapanja i stvarnog izvoza. |
| Poznati zapis se naknadno izmeni i ponovo zadovolji upit | Ne nazvati ga novim radom/pacijentom samo zato što je u novom izvozu. Sačuvati razliku, verziju dokaza i odluku; proveriti uticaj na korpus/anotacije. |

Ovaj obrazac ne izvršava upite, ne bira tag automatski, ne zakazuje praćenje i ne potvrđuje osetljivost ili regulatornu usklađenost. Pre stvarne upotrebe stručni tim treba da proveri strategiju na dozvoljenim poznatim primerima i odobri pravila pokrića i izmena.

## PubMed: godišnja promena MeSH

Provereno 28.12.2026: [NLM obaveštenje, ažurirano 21.12.2026](https://www.nlm.nih.gov/pubs/techbull/nd26/nd26_mesh_amp.html) najavljuje prelazak MEDLINE zapisa na MeSH 2027 za sedmicu od 08.02.2027. To je plan, ne potvrda izvršenja; verzija MeSH Browser-a i indeksiranja zapisa mogu se razlikovati.

**Predlog:** uz izvršeni prevod sačuvati poznatu verziju rečnika i dokaz. Pre ponavljanja proveriti aktuelno NLM obaveštenje; promene termina, filtera i rezultata evidentirati novim pokušajem, bez prepisivanja ranijeg izvoza. Ne menjati obuhvat automatski niti odsustvo MeSH oznaka tumačiti kao negativan bezbednosni nalaz. Postupak nije izvršen ili validiran na pilot-korpusu.

## Kontrola pre predaje anotatorima

1. Sačuvati originalni upit i prevod, uključujući pune izraze na koje se odnose privremeni brojevi poput `#1`. Sam URL ili snimak broja pogodaka nije dovoljna projektna evidencija. Ako platforma nema prevod, zabeležiti to ograničenje.
2. Uporediti ukupan broj pogodaka sa obuhvatom stvarnog izvoza. Zabeležiti izabrane stranice/podskup, ograničenja, greške i nedostajuće identifikatore. Za veliki skup unapred dogovoriti dozvoljen način izvoza ili particionisanja, uz proveru preklapanja i praznina; ne nazivati ograničen izvoz celim korpusom.
3. Ako se uzima podskup, sačuvati okvir uzorkovanja i pravilo izbora. Prvih nekoliko rezultata po relevantnosti nije automatski reprezentativan uzorak. Duplikate radova razlikovati od povezanih studija/slučajeva; ručna stručna provera ostaje potrebna.
4. Zadržati vezu od rezultata do uvezenog dokumenta ili razloga isključenja/nedostupnosti. Sačuvati i neuspehe. Ponovljenu pretragu evidentirati kao novi pokušaj, bez prepisivanja prethodnog izvoza.
5. Privatni dokaz, identifikatori, dozvole i materijal ostaju u odobrenom skladištu. Ne koristiti podatke pacijenata ili neobjavljene dokumente kao spoljašnje upite. Ovaj obrazac nije registar prava obrade, import format niti tehnička blokada aplikacije.

Strategija, baze, uzorak i odgovorna lica tek treba da budu dogovoreni sa departmanom. U ovoj iteraciji nisu izvršeni pretraga pilot-korpusa, preuzimanje radova, anotacija ili model evaluacija. Postojeći CLI proverava dostavljeni snimak; ne može potvrditi potpunost prethodne pretrage ili izabranog uzorka.
