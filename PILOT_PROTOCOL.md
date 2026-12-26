# Predlog protokola anotacije — Pharma Evidence

Status: **NACRT ZA RAZMATRANJE, NIJE ODOBREN**. Verzija nacrta 0.5; datum 26.12.2026. Namenjen razgovoru sa departmanom za farmakologiju Medicinskog fakulteta u Novom Sadu. Ne predstavlja dogovor, učešće ili podršku fakulteta. Nema priloženih stvarnih publikacija ili podataka pacijenata.

## 1. Odluka koju pilot treba da podrži

Predlog: prvo proveriti da li dva stručna ocenjivača mogu dosledno koristiti kategorije literature i dokumentovati razloge, uz nezavisno usaglašavanje trećeg ocenjivača. Zatim proceniti praktičnost toka rada. Ovo nije ispitivanje terapije, regulatorna prijava niti dokaz tačnosti MedGemma modela.

Predložena jedinica anotacije je **jedan sačuvani dokument sa tačno određenim dostupnim tekstom**, a ne jedan pacijent ili jedan ICSR. Jedan dokument može opisivati više pacijenata. Broj dokumenata sa kategorijom P ne prikazivati kao broj slučajeva. Model nije povezan ni korišćen za izradu ovog nacrta.

## 2. Provereni izvori i granice njihove primene

- [ICH E2D(R1), konačna verzija](https://ich.org/wp-content/uploads/2026/10/ICH_E2DR1_Step4_FinalGuideline_2025_0819.pdf), usvojena 15.09.2025: odeljci 2.2 i 4.2 razlikuju kriterijume ICSR-a i procenu literature; samo pominjanje leka i događaja ne utvrđuje sumnju na povezanost. Odeljak 4.2 razmatra i duplikate/dopunske publikacije.
- [EMA, aktuelna GVP stranica](https://www.ema.europa.eu/en/human-regulatory-overview/post-authorisation/pharmacovigilance-post-authorisation/good-pharmacovigilance-practices-gvp), proverena 25.12.2026: navodi planirana usklađivanja GVP-a i upućuje na ICH-E2D(R1) i njegovu EU strategiju primene u prelaznom periodu.

To su međunarodni/EU izvori za stručni kontekst. Ovaj nacrt ne utvrđuje važeće obaveze fakulteta ili nosioca dozvole u Srbiji. Pravila u nastavku su **predlog istraživačkog tima**, nisu ICH/EMA kategorije niti prevod smernice. Posebne situacije iz E2D(R1) zahtevaju zasebnu stručnu procenu; aplikacija ne implementira sve kriterijume i izuzetke regulatornog prijavljivanja. Ako se tokom istraživanja pojavi stvarna bezbednosna informacija, postupiti po unapred usvojenom institucionalnom postupku van ove platforme.

## 3. Predložene kategorije i redosled odlučivanja

Ocenjivati samo dostupni, sačuvani tekst. Pre početka tim mora usvojiti obuhvat lekova, događaja, jezika i tipova publikacija. Nakon provere obuhvata, slediti redosled u tabeli. **U nije sinonim za negativan nalaz.**

| Redosled | Kategorija u aplikaciji | Predlog operativnog pravila |
| --- | --- | --- |
| 1 | U — Potrebna procena | Obuhvat ili dostupni tekst ne dozvoljava odluku; izdvajanje teksta je neispravno, jezik nije pouzdano razumljiv ili je ključni kontekst nedostupan. Zabeležiti konkretnu prepreku. |
| 2 | P — Pojedinačni slučaj | U obuhvatu postoji opis najmanje jednog pojedinačnog pacijenta sa izloženošću leku i događajem relevantnim za stručni bezbednosni pregled; autorova sumnja ili nejasan odnos moraju biti opisani u razlogu. Sama lista lekova/događaja bez opisa pacijenta ne zadovoljava ovo pravilo. |
| 3 | S — Bezbednosna informacija | Relevantna bezbednosna informacija bez dovoljno osnova za P: npr. agregatni rezultati, pregled ili negativan nalaz o povezanosti. Ako autor izričito odbacuje povezanost, ne označiti P samo zbog zajedničkog pominjanja leka i događaja. |
| 4 | N — Nije relevantno | Dostupni tekst pouzdano pokazuje da dokument nema relevantan sadržaj u unapred dogovorenom obuhvatu. Navesti razlog isključenja. |

Ako dokument ima i pojedinačni opis i agregatne nalaze, predlog je P uz opis mešovitog sadržaja u razlogu. Ako se ocenjivač dvoumi između P i S zbog nedostupnih podataka, predlog je U sa razlogom, a ne nagađanje. Pravila za trudnoću, greške u primeni, predoziranje i druge posebne situacije moraju biti posebno dogovorena; do tada takve nejasne zapise označiti U i eskalirati stručnjaku. Konačna referentna P/S/N oznaka nije potvrda uzročnosti, validnosti ICSR-a, ozbiljnosti događaja ili regulatorne prijavljivosti.

## 4. Sintetički primeri za kalibraciju

Svi primeri ispod su izmišljeni i predstavljaju predložene odluke, ne medicinske tvrdnje.

| Situacija u dostupnom tekstu | Predlog | Razlog |
| --- | --- | --- |
| Opisan je jedan pacijent, izloženost izmišljenom leku i događaj; autor navodi sumnju na odnos | P | Pojedinačni narativ za pregled; ICSR odluka ostaje zasebna. |
| Studija prikazuje zbirne učestalosti događaja, bez pojedinačnih narativa | S | Agregatna bezbednosna informacija; ne stvarati pacijente iz zbirnih brojeva. |
| Naslov deluje relevantno, ali sažetak ne sadrži podatke potrebne za razlikovanje P/S | U | Nedostupan puni tekst; naslov ne zamenjuje dokaz. |
| Autor obrazlaže odsustvo povezanosti leka i događaja | S, ako je u obuhvatu | Relevantan negativan nalaz; ne pretvarati ga u sumnju. |
| Dokument je o laboratorijskoj tehnici bez sadržaja u dogovorenom obuhvatu | N | Jasno obrazloženo isključenje. |
| Isti pacijent opisan u drugoj publikaciji sa novim detaljima | Proceniti kategoriju, ručno povezati grupu | Novi dokument nije automatski novi pacijent; ne brisati ga bez traga. |

Tim treba da doda sopstvene dozvoljene primere pre prihvatanja pravila. Sintetički primeri ne dokazuju reprezentativnost korpusa.

### Ishod, intenzitet i ozbiljnost nisu ista anotacija

Terminološki izvori, provereni 26.12.2026: [ICH E2A, odeljak II.B](https://database.ich.org/sites/default/files/E2A_Guideline.pdf) razlikuje intenzitet (`severity`) od ozbiljnosti (`seriousness`). [ICH E2D(R1), odeljak 2.1.3](https://ich.org/wp-content/uploads/2026/10/ICH_E2DR1_Step4_FinalGuideline_2025_0819.pdf) razmatra stvarnu ugroženost života u vreme događaja i medicinski važne događaje koji ne moraju uključivati hospitalizaciju. Izvor: ICH, © ICH; ovo je sažetak za obuku koji su sastavili autori nacrta, nije službeni prevod niti ICH odobren postupak. E2A se odnosi na razvojnu fazu leka; E2D(R1) daje postregistracioni kontekst. Ovde se ne određuju obaveze prijavljivanja u Srbiji.

**Predlog za anotatore:** u `outcome` sačuvati opis ishoda potkrepljen izvorom; odvojeno u privatnoj belešci zadržati autorov opis intenziteta, vremenski tok i činjenice koje zahtevaju stručni pregled. Ne pretvarati reč „težak” u automatsku oznaku ozbiljnosti, niti kasniji oporavak u dokaz da raniji događaj nije bio ozbiljan. Nepostojanje navoda nije negativan nalaz. Ako je kontekst nedostupan, zabeležiti ograničenje bez dopunjavanja teksta znanjem ili pretpostavkom.

Sledeći odlomci su potpuno izmišljeni i služe razgovoru o potkrepljenosti tvrdnje, bez konačne kliničke odluke:

| Izmišljeni odlomak | Šta razdvojiti u kalibraciji |
| --- | --- |
| „Događaj X bio je veoma intenzivan. Drugi podaci nisu dati.” | Opis intenziteta postoji; kriterijumi ozbiljnosti i ishod nisu opisani. Ne dopisivati ih. |
| „Osoba Alfa bila je životno ugrožena tokom događaja X; kasnije se oporavila.” | Sačuvati i raniji navod i kasniji ishod, sa njihovim vremenom. Oporavak ne briše prethodni tekst. |
| „Nije bilo hospitalizacije. Za druge medicinski važne okolnosti potreban je dodatni izvod.” | Zabeležiti raspoloživi navod i nedostajući kontekst; sama odsutna hospitalizacija ne rešava stručnu procenu. |

Aplikacija ima šest slobodnih polja sa citatima, bez strukturisanih kriterijuma ozbiljnosti. P/S/N/U i glavno odobrenje dokumenta ne predstavljaju takvu procenu. Predloženi podskup „ozbiljni relevantni primeri” na stranici Kvalitet tek zahteva nezavisno dogovorena pravila i stručne reference; ne izvodi se automatski iz `outcome`, izraza u tekstu ili kategorije P. Ova dopuna ne menja kategorije, pragove, podatke ili runtime i ne sprovodi regulatornu trijažu.

### Dodatna kalibracija: pomen nije isto što i odnos

[Henry i saradnici, n2c2, DOI 10.1093/jamia/ocz166](https://pubmed.ncbi.nlm.nih.gov/31584655/), rad iz 2020, sažetak proveren 26.12.2026, razdvaja izdvajanje pojmova, klasifikaciju odnosa i ceo tok obrade. Navodi posebne teškoće za događaje i razloge primene leka, uključujući potrebu za širim kontekstom. To nije MedGemma evaluacija niti dokaz za naše kategorije.

**Ponovljeni citati u radnom prostoru:** klik na citat označava prvu pojavu i prikazuje broj tačnih pojavljivanja u sačuvanom tekstu (uključujući preklapanja). Dugmad „Prethodna pojava / Sledeća pojava” omogućavaju pregled ostalih mesta, uz redni broj u statusu. Izbor je privremen i ne čuva se u anotaciji; ponovno otvaranje/povezivanje citata počinje od prve pojave. Ako ih ima više, proveriti ceo izvor, osobu i okolni kontekst; po potrebi povezati duži, dovoljno određen pasus. Oznaka prve pojave nije potvrda nameravanog mesta ili odnosa lek–događaj. Aplikacija čuva tekst citata, bez izbora konkretnog pojavljivanja. Ovo je pomoć pri pregledu, bez nove kriterijumske kategorije ili promene protokola odobravanja.

**Predlog za obuku ocenjivača:** prvo utvrditi ko, koji lek i koji događaj se pominju; zatim zasebno pročitati šta autor tvrdi o njihovom odnosu, vremenu i negaciji. Proveravati citat sa dovoljnim okolnim kontekstom. Ne dopunjavati odnos farmakološkim znanjem koje nije u tekstu. Sledeći primeri su potpuno izmišljeni, sa izmišljenim oznakama lekova i događaja; nisu medicinske tvrdnje, referentni podaci niti dodatne aplikacione kategorije.

| Izmišljeni tekst | Predlog kontrole tumačenja |
| --- | --- |
| „Lek A uveden je radi događaja X, koji je postojao pre terapije.” | Tekst opisuje razlog primene; samo prisustvo A i X ne opravdava označavanje X kao reakcije na A. |
| „Autor sumnja da je događaj X povezan sa lekom A. Lek B je uveden radi ublažavanja X.” | Razlikovati autorovu sumnju za A–X od razloga primene B–X; ne preneti odnos sa A na B. Sumnja nije dokazana uzročnost. |
| „Osoba 1 prima lek A. Događaj X opisan je kod osobe 2.” | Ne stvarati vezu A–X spajanjem različitih osoba. |
| „Nije uočena pojava X tokom primene A; ranije je X zabeležen pre primene A.” | Sačuvati negaciju i vremenski kontekst; kratak citat samo sa nazivima nije dovoljan za tumačenje odnosa. |

Ovi kratki primeri ne određuju sami P/S/N/U odluku celog dokumenta. U kalibracionom razgovoru zabeležiti izvorni odlomak, osobu, lek, događaj, autorovu tvrdnju o odnosu i razlog neslaganja. Ako je odnos nejasan, zabeležiti nejasnoću umesto izmišljanja veze. Za više osoba/lekova koristiti zasebne redove u privatnom radnom listu; aplikacija trenutno ima po jedno radno polje svake vrste i ne predstavlja potpun graf odnosa ili ICSR bazu.

Pre bilo kakvog budućeg field-level ocenjivanja tim mora nezavisno usvojiti granice odlomaka i pravila povezivanja. Ovi primeri ne stvaraju nezavisne field/span reference, ne dodaju automatsku proveru odnosa i ne menjaju postojeći kategorički pilot.

Dodatni [list za kalibraciju citata](CITATION_CALIBRATION.md) ima pet izmišljenih primera i zaseban predloženi ključ za koordinatora. Samostalne odgovore sačuvati pre diskusije; primeri su javni, namenjeni obuci, bez usvojenog praga prolaznosti i bez statusa nezavisnih referentnih oznaka. Vežba još nije sprovedena.

## 5. Korpus i poreklo izvora

Za trag od bibliografske pretrage do odabranog korpusa koristiti predlog [SEARCH_RECORD.md](SEARCH_RECORD.md): puni upit i prevod platforme, vreme, filteri, obuhvat izvoza, pravilo uzorkovanja i veza sa lokalnim dokumentima/razlozima isključenja. To je nepopunjen ručni obrazac za privatnu kopiju; strategija nije odobrena niti je sprovedena pretraga pilot-korpusa. Provera pojedinačnih odabranih radova ne potvrđuje potpunost pretrage.

Za evidenciju pojedinačnih pokušaja bibliografske/statusne provere pogledati [SOURCE_CHECKS.md](SOURCE_CHECKS.md) i prazan CSV predložak. To je zaseban ručni radni list, ne novi aplikacioni mehanizam niti zamena za registar prava obrade.

Koordinator vodi **privatni** registar van javnog repozitorijuma. Za svaki dokument beleži: lokalni ID, bibliografski identifikator/DOI kada postoji, datum pristupa, dozvolu za obradu, izvor i tip dostupnog teksta (sažetak/puni tekst), jezik, verziju/izdanje, način izdvajanja teksta, poznate ispravke ili povlačenje publikacije i ručno dodeljenu grupu povezanih publikacija/slučajeva. Ako nešto nije provereno, upisati „neprovereno”, bez zaključka da promena ne postoji. Preuzimanje, licencu i bibliografski identitet ne potvrđuje samo postojanje DOI-a.

Registar je predloženi ručni postupak; aplikacija nema sva ova posebna polja ni automatsku proveru povlačenja. Ne unositi nepotrebne identifikatore pacijenata. Objavljen članak nije automatska dozvola za redistribuciju. Sadržaj stvarnog korpusa, razlozi procena i dokaz pristupa ostaju u odobrenom privatnom skladištu.

Predlog odvajanja: kalibracioni skup ostaje development; validation služi dogovorenim proverama; test se ne koristi za menjanje pravila/prompta. Povezane publikacije i opisi istog slučaja idu u istu particiju, po ručnoj stručnoj proveri. Postojeći CLI otkriva neke veze preko DOI-a/teksta, ali ne sve. Broj zapisa i način uzorkovanja ostaju otvorene odluke — nema tvrdnje da je mali probni skup dovoljan za naučne zaključke.

## 6. Nezavisna procena i usaglašavanje

### Preduslov: vernost izdvojenog PDF teksta

Provereno 25.12.2026: [dokumentacija pypdf 6.21.0](https://pypdf.readthedocs.io/en/6.21.0/user/extract-text.html) opisuje teškoće sa tabelama, razmacima i rasporedom teksta; slike ne pretvara u tekst, a postojeći OCR sloj može sadržati greške. Ova verzija dokumentacije je u dozvoljenom projektnom opsegu zavisnosti, ali nije dokaz da je baš ona instalirana. Citat pronađen u izdvojenom tekstu ne potvrđuje njegovo podudaranje sa prikazanim PDF-om.

**Predlog ručne kontrole pre A/B procena:** koordinator poredi prikaz dozvoljenog originala sa tačno sačuvanim tekstom. U privatnom registru beleži lokalni ID/verziju teksta, referencu originala, alat/verziju ako je poznata, proveravača, datum, pregledane stranice i nalaz `prihvatljiv`, `potrebna_dorada` ili `neprovereno`. To su predloženi statusi registra, nisu nova aplikaciona polja.

| Provera | Šta zabeležiti |
| --- | --- |
| Obuhvat dokumenta | Očekivane i pregledane stranice, početak/kraj teksta, prilozi i praznine; prazna stranica nije sama po sebi greška. |
| Redosled čitanja | Da li su spojene kolone, zaglavlja, fusnote ili odvojeni opisi pacijenata. |
| Značenje i simboli | Posebno negacija, lek, doza, jedinica, decimalni znak, vreme i ishod; ne popravljati nagađanjem. |
| Tabele, slike i OCR sloj | Da li je relevantan sadržaj izostavljen ili pogrešno pridružen; vizuelni tekst ne mora postojati u izdvojenom sloju. |
| Ograničenje pregleda | Tačne stranice/odeljci koji nisu provereni, problem i dogovorena sledeća radnja; uzorak stranica nije potpuna potvrda. |

Ako nedostaje kontekst potreban za odluku, zadržati U/otvorenu procenu i privatno obrazloženje. Ne nazivati zapis negativnim ili kompletnim zbog uspešnog importa. Izvorni tekst aplikacije je nepromenljiv: za naknadno proverenu ispravku pripremiti zaseban novi dokument po kontrolisanom postupku, privatno povezati verzije i sprovesti novu procenu; sačuvati prethodni zapis i proveriti uticaj na particije i manifest. Ne pretvarati ispravljeni tekst u navodno originalno izdvajanje.

Ovo nije automatska blokada importa/odobravanja, OCR ili potvrda kvaliteta. Postojeće tehničke provere dužine, veličine i broja strana ne utvrđuju potpunost sadržaja. Nije obavljena provera stvarnog PDF korpusa niti utvrđen prag prihvatljivosti sa departmanom.

### Nezavisna procena

1. Koordinator pripremi izvore i zatvori verziju pravila; A/B ne vide rezultate modela. Svaka uloga koristi svoj nalog i odgovarajući odvojeni browser profil. Koordinator ima pristup svim podacima i ne smatra se slepim ocenjivačem.
2. A i B samostalno pročitaju isti sačuvani tekst i predaju kategoriju, razlog i potvrdu. U razlogu navedu kratki relevantni odlomak ili lokaciju u tekstu, razlog odluke i ograničenje. Ne zamenjivati izvornu formulaciju pretpostavljenim odnosom lek–događaj.
3. Dok obe procene nisu predate, ne razmenjivati odluke. Aplikacija nakon obe predaje prikazuje par; organizaciona nezavisnost nije dokaziva samo različitim nalozima.
4. Treći ocenjivač pregleda izvor i oba razloga, pa dokumentuje konačnu P/S/N odluku čak i kada se A/B slažu. Navede da li je razlika posledica obuhvata, nedostupnog teksta, pravila ili stručnog tumačenja.
5. Ako opravdana P/S/N odluka nije moguća, **ne izmišljati konačnu oznaku**. Ostaviti adjudikaciju nedovršenu i upisati problem u privatni registar. Aplikacija ne podržava konačno U; takav zapis ne može u zamrznuti referentni korpus. Prikazati broj i razloge nerešenih zapisa pre izdvajanja evaluacionog podskupa.
6. Novi puni tekst, promena pravila ili ispravka izvora zahtevaju dokumentovanu novu verziju protokola/korpusa i po potrebi novi krug procena. Stari krug ne prepravljati radi lepšeg slaganja. Koristiti kontrolisani postupak za novo izdanje izvora; aplikacija ne uređuje automatski objavljene verzije publikacija.

Pravilo minimalne dužine razloga u aplikaciji je tehnička kontrola; ono ne dokazuje kvalitet obrazloženja. Kvalitet proverava imenovani stručnjak na dogovorenom uzorku. Glavno odobravanje dokumenta i pilot adjudikacija su odvojene radnje.

## 7. Izveštaj i pragovi

Prvo prikazati tok svih odabranih zapisa: pribavljeni, tehnički neuspešni, procenjeni A/B, U, neusaglašeni, adjudicirani i izdvojeni u zamrznuti podskup. Za svako isključenje sačuvati razlog. Zasebno prikazati sažetke i pune tekstove, jezike i sintetičke zapise.

Postojeći izveštaj daje opisno slaganje A/B i matricu, a offline alati kontrolisano zamrzavanje, uparivanje i opisne brojeve. To nije tačnost modela. Dogovorene particije, mapiranje kategorija i minimalnu pokrivenost upisati u politiku **pre pregleda modelskih rezultata**; nema preporučenog univerzalnog procenta u ovom nacrtu. Vreme rada, poteškoće i kvalitet citata mogu se ručno beležiti kao pokazatelji praktičnosti, uz unapred definisano merenje. Field-level F1 i regulatorna procena nisu implementirani.

### 7.1 Evidencija promena i odstupanja — predlog za privatnu kopiju

[DECIDE-AI, Vasey i saradnici, 2022, tabela 2, stavka 11](https://doi.org/10.1038/s41591-022-01772-9) preporučuje izveštavanje o vremenu, razlogu i uočenom uticaju izmena AI sistema/platforme. Tekst je proveren 26.12.2026. u [izdavačkoj verziji iz institucionalnog repozitorijuma](https://pure.amsterdamumc.nl/ws/files/139852420/Reporting-guideline-for-the-early-stage-clinical-evaluation-of-decision-support-systems-driven-by-artificial-intelligenc.pdf). Smernica je namenjena ranoj evaluaciji u stvarnoj kliničkoj primeni; ovaj literaturni pilot nema taj status. Sledeći postupak je predlog projekta po analogiji, nije potvrda usklađenosti niti preuzeti zahtev smernice.

Pre početka privatnog pilota sačuvati odabrani commit aplikacije, verziju pravila, korpusa i plana analize, okruženje i obuku korisnika. Eventualna model faza zahteva i zasebno odabranu konfiguraciju. Ne oslanjati se samo na naziv „v0.6” ili javni `main`, koji se može menjati. Predlog je da radna instalacija pilota koristi zabeleženu verziju; javna demo objava ne treba sama da zameni tu instalaciju.

Za svaku planiranu izmenu ili otkriveno odstupanje napraviti zaseban zapis u odobrenoj **privatnoj** evidenciji. Prazna tabela ispod je obrazac, ne evidencija izvršenog događaja. Predlog razlikovanja: izmena menja budući plan/sistem; odstupanje beleži šta se dogodilo mimo dogovorenog plana. Konačne definicije i odgovorna lica mora usvojiti tim.

| Stavka privatnog zapisa | Vrednost za popunjavanje |
| --- | --- |
| ID, datum/vreme otkrivanja, odluke i početka primene; šifra odgovornog lica/proveravača | |
| Vrsta: planirana izmena, neplanirana izmena ili odstupanje; opis i razlog | |
| Prethodna i nova verzija protokola, commita, izvora/korpusa i plana analize; neprimenljivo označiti | |
| Da li su u trenutku odluke već viđene A/B odluke, adjudikacija ili modeli/rezultati; ko ih je video, privatno | |
| Pogođeni lokalni ID-evi/verzije, krugovi, period rada i broj zapisa; ograničenje poznatog obuhvata | |
| Uočeni uticaj, odvojeno od pretpostavljenog; šta ostaje neprovereno | |
| Odluka o nastavku/pauzi, ponovnoj obuci/proceni, izdvajanju po verzijama i eventualnom novom zamrzavanju | |
| Potreban pregled/odobrenje po institucionalnom postupku, stvarni status i privatna referenca dokaza; sledeća radnja | |

Sačuvati prethodne odgovore, izvoz i manifest; ne prepisivati ih radi uklanjanja odstupanja. Zabeležiti i odluku da izmena nije potrebna. Za ispravku postojećeg zapisa dodati povezanu dopunu sa razlogom. Izveštaj treba da pokaže koje su verzije i periodi korišćeni i šta je ostalo nerešeno; rezultate različitih uslova ne objedinjavati neprimetno. Ova evidencija sama ne opravdava naknadnu promenu plana posle uvida u rezultate.

Hipotetički primer: promena poređenja DOI-a promeni grupe pri proveri ranijeg manifesta. Zabeležiti stari/novi commit, pogođeni snimak, da li su rezultati već pregledani i odluku o stručnoj proveri grupa/particija. Ne proglasiti raniji rad nevažećim automatski niti prepisati manifest; koristiti [uputstvo kompatibilnosti](EVALUATION.md#doi-comparison-and-existing-manifests). Ovo nije zapis da se takav događaj desio u stvarnom pilotu.

Aplikaciona istorija čuva pojedine radnje i revizije, ali ne dokazuje odobrenje metodološke promene, nezavisnost ocenjivača ili izvršavanje ovog postupka. Git commit ne beleži sve promene obuke, uzorkovanja ili nedostupnosti izvora. Obrazac nije import format ni softverska blokada. Ne unositi tokene, lozinke, nepotrebne lične podatke ili izvorne tekstove u javne prijave problema; stvarne odluke i dokazi ostaju privatni.

## 8. Odluke pre prvog nesintetičkog unosa

Svaka stavka je trenutno **OTVORENA**, bez imenovanih članova ili pretpostavljenog odobrenja.

| Odluka | Potreban zapis u privatnoj odobrenoj kopiji |
| --- | --- |
| Odgovornost i obuhvat | Rukovodilac, A/B, adjudikator, koordinator; lekovi, period, jezici, tipovi dokumenata, posebne situacije. |
| Etička, pravna i bezbednosna procena | Odluka nadležnih službi o potrebnim odobrenjima, izvorima, pravima, minimizaciji, pristupu, čuvanju/brisanjima i postupanju sa stvarnim bezbednosnim informacijama. |
| Protokol i kalibracija | Prihvaćena verzija pravila, korpus kalibracije, izmene posle kalibracije, pravila nerešenih zapisa i ko ih proverava. |
| Korpus i analiza | Uzorkovanje i obrazložen broj zapisa, ručne grupe, particije, plan izveštaja, pokrivenost i pravila izmene plana. |
| Operativno prihvatanje | Evidencija B01–B14 iz [AUTH_UAT.md](AUTH_UAT.md), pristupi, izolacija, rezervna kopija/probno vraćanje i odgovorna osoba za incidente. |
| Eventualna model faza | Izabrana konfiguracija/deployment, dozvoljen prenos teksta, zadržavanje podataka i poseban plan validacije; ništa od ovoga nije potvrđeno ovim nacrtom. |

Predloženi redosled: usvojiti obuhvat → sintetička obuka/browser provera → odobriti privatni korpus i protokol → nezavisna anotacija → izveštaj o nerešenim zapisima i adjudikacija → zamrzavanje po [EVALUATION.md](EVALUATION.md) → eventualna zasebno odobrena model faza.

GitHub Pages ostaje javni sintetički demo. Lokalni `--auth` servis nije javno produkciono hostovanje. Odobrena kopija protokola, imena, potpisi i stvarni rezultati čuvaju se privatno, odvojeno od ovog javnog nacrta.
