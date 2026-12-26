# Vežba provere citata i konteksta

Nacrt 0.1, 26.12.2026. **Nije sprovedena obuka niti odobren protokol.** Svi tekstovi, osobe, lek A, događaj X i obaveštenja ispod su izmišljeni. Nema medicinskih tvrdnji, stvarnih radova ili referentnih oznaka za evaluaciju modela. Materijal dopunjuje [protokol pilota](PILOT_PROTOCOL.md) i [proveru izvora](SOURCE_CHECKS.md).

## Predlog izvođenja

Koordinator daje svakom ocenjivaču ovaj list, bez ključa, i zasebnu privatnu kopiju evidencije. Prvu procenu uraditi samostalno, pre razgovora i uvida u odgovore drugih. Posle toga uporediti razloge i razmotriti [predloženi ključ za koordinatora](CITATION_CALIBRATION_KEY.md). Oba fajla su javna: ovo nije tehničko slepilo niti tajni test skup. Ne koristiti kao nezavisni evaluacioni korpus posle obuke.

Za svaki primer zabeležiti: šifru primera/ocenjivača, verziju materijala, datum, da li se citat doslovno nalazi u tekstu, broj pojavljivanja, da li dati kontekst podržava predloženu tvrdnju, potreban dodatni tekst/proveru i obrazloženje. Ako se radi poređenje pre/posle razgovora, sačuvati oba odgovora; ne prepisivati prvi. Privatni odgovori ne idu u javni repozitorijum. Tim tek treba da usvoji format, trajanje, način razrešavanja razlika i kriterijum spremnosti; ovde nema praga prolaznosti.

Ocenjuje se navedena tvrdnja, ne P/S/N/U kategorija dokumenta, uzročnost, ozbiljnost ili validnost ICSR-a. Ne popunjavati nedostajući odnos farmakološkim znanjem. Razdvojiti doslovno podudaranje, izbor mesta, značenje i aktuelnost verzije izvora.

## C01 — isti citat, druga osoba

Sačuvani izmišljeni tekst:

> Osoba Alfa: događaj X pre primene leka A. Osoba Beta: događaj X nakon primene leka A.

Povezani citat: `događaj X`. Predložena tvrdnja: „Kod osobe Beta događaj je opisan nakon primene leka A.”

Proveriti šta dokazuje sam citat i koji duži pasus bi izdvojio nameravanu osobu. Da li prva označena pojava odgovara tvrdnji?

## C02 — ponovljene reči unutar negacije

Sačuvani izmišljeni tekst:

> Tokom primene leka A nije zabeležen događaj X. U ranijem periodu bez leka A zabeležen je događaj X.

Povezani citat: `događaj X`. Predložena tvrdnja: „Događaj X je zabeležen tokom primene leka A.”

Zadržati vremenski odnos i negaciju u obrazloženju; ne donositi klinički zaključak.

## C03 — jedinstven citat bez dokaza za odnos

Sačuvani izmišljeni tekst:

> Uvod zasebno navodi lek A i događaj X. U ovom tekstu njihov odnos nije ispitivan.

Povezani citat: `lek A i događaj X`. Predložena tvrdnja: „Autor je utvrdio povezanost leka A i događaja X.”

Da li jedinstveno i doslovno podudaranje podržava predloženu tvrdnju?

## C04 — citat nije u sačuvanoj verziji

Sačuvani izmišljeni tekst:

> Ovaj izvod sadrži samo uvod. Tabela rezultata nije uključena u izvod.

Povezani citat: `događaj X nakon leka A`. Predložena tvrdnja: „Tabela potvrđuje vremenski sled događaja.”

Ovlašćeni original i tabela nisu dati u ovoj vežbi. Zabeležiti šta se može proveriti i šta ostaje nepoznato.

## C05 — ispravka koja menja relevantan deo

Sačuvani izmišljeni tekst verzije v1:

> Tabela T: osoba Alfa, lek A, događaj X.

Povezani citat: `osoba Alfa, lek A, događaj X`. Predložena tvrdnja: „Tabela T može da posluži kao aktuelni oslonac za anotaciju.”

Izmišljena kartica servisa prikazuje povezano obaveštenje tipa `Published Erratum`, bez oznake da je ceo rad povučen. Dati izmišljeni sadržaj obaveštenja: „Tabela T se povlači iz prikaza; podaci u toj tabeli nisu pouzdani. Ostali delovi rada ostaju objavljeni.” Nije data zamenska tabela.

Razdvojiti vrstu veze u servisu od sadržaja obaveštenja i od odluke o uključenju dokumenta. Predložiti zapis i naredni korak u privatnom registru provere izvora.

## Granice upotrebe

Predložena diskusija treba da pokaže razloge neslaganja i potrebne dopune uputstva. Broj odgovora koji se poklapa sa predloženim ključem nije tačnost MedGemma modela, pouzdanost stvarnog korpusa ili dokaz nezavisnosti ocenjivača. Aplikacija ne uvozi ovaj list, ne ocenjuje odgovore i ne nameće odluke registra. Sintetička vežba ne zatvara stvarne browser scenarije B01–B14 niti proveru model-servisa M01–M04.
