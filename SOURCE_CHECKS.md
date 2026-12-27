# Evidencija provere bibliografskog izvora

Predlog ručnog postupka, verzija 0.3, 27.12.2026. Nije odobren institucionalni postupak. Dopunjuje [PILOT_PROTOCOL.md](PILOT_PROTOCOL.md); ne uvodi automatsko proveravanje radova u aplikaciji.

## Novi nalazi iz primarnih izvora

[Crossref Crossmark](https://www.crossref.org/documentation/crossmark/) prenosi status i veze ka izmenama; Crossref navodi da samo prisustvo Crossmark-a nije garancija. [NLM](https://www.nlm.nih.gov/bsd/policy/errata.html) opisuje PubMed veze između originalnih radova, ispravki, povlačenja i izraza zabrinutosti. [Crossref dokumentacija](https://www.crossref.org/documentation/retrieve-metadata/) navodi da metapodaci prvenstveno zavise od depozita, da uključuju Retraction Watch podatke i da se zahtevi beleže čak i pri anonimnom API pristupu. Izvori provereni 25.12.2026.

Praktična odluka ovog projekta: beležiti **ko je proverio koji servis, kada i za koju verziju izvora**, umesto jednog polja „proveren rad”. Odsustvo veze u jednom servisu nije dokaz da ispravka ili povlačenje ne postoji. DOI ne potvrđuje podudaranje preuzetog teksta, dozvolu za korišćenje ili naučni kvalitet.

## Datoteke i granice

- [templates/source-check-register.csv](templates/source-check-register.csv) sadrži samo zaglavlje, bez stvarnih zapisa. Napraviti privatnu radnu kopiju u odobrenom skladištu; ne popunjavati javni fajl.
- [examples/source-check-register.synthetic.csv](examples/source-check-register.synthetic.csv) prikazuje dve izmišljene evidencije za jedan izmišljeni dokument. Nema stvarnih DOI/PMID brojeva ili stvarno sprovedenih bibliografskih provera. `example.invalid` je namerno neupotrebljiva adresa, a `fictional-provider` ne označava stvarni servis.

CSV je radni list, ne ulaz u postojeći CLI, aplikacionu bazu ili backup import. Aplikacija ne proverava polja/status niti ih povezuje sa odobravanjem zapisa. Ovaj dodatak ne blokira postojeće dugme za odobrenje, ne zamrzava korpus i ne dokazuje izvršenu proveru. Privatni bibliografski registar iz protokola i dalje zasebno čuva prava obrade, dostupnost sažetka/punog teksta, jezik, grupisanje i način izdvajanja teksta.

## Predloženi postupak

1. Odrediti dokument i sačuvanu verziju izvora koja se procenjuje. Ako DOI/PMID postoji, uporediti naslov, autore, publikaciju i godinu sa dostupnim zapisom i sačuvanim materijalom. Ako ne odgovaraju, zabeležiti `mismatch`; ne zamenjivati identifikator nagađanjem. `matched` znači bibliografsko podudaranje, ne potvrdu sadržaja.
2. Na stranici izdavača proveriti obaveštenja i dostupni Crossmark. Ako je rad indeksiran u PubMed-u, pregledati povezane ispravke/povlačenja i druge relevantne veze. Dostupni Crossref metapodaci mogu dopuniti proveru. Ne pretpostavljati da svaki rad ima Crossmark ili PubMed zapis. Za svaki provereni servis dodati zaseban red. Ne koristiti privatni tekst pacijenta, napomene ocenjivača ili neobjavljeni naslov kao spoljašnji upit; dozvoljene identifikatore i spoljašnje servise prethodno odrediti projektnom politikom.
3. Sačuvati datum/vreme UTC, servis, bibliografsko podudaranje i privatnu referencu dokaza (npr. bezbedno sačuvano obaveštenje ili metapodatke u meri dozvoljenoj licencom). Ne čuvati pristupne tokene, cookies ili potpisane linkove. URL bez sačuvanog sadržaja može se kasnije promeniti. Sam ovaj CSV nije neizmenjiv dokaz.
4. Ako postoji obaveštenje, pregledati ga pre odluke: ispravka može zahvatiti samo deo teksta; izraz zabrinutosti nije isto što i povlačenje. Zabeležiti vrstu i identifikator obaveštenja. Predlog je `hold` do stručne procene uticaja; ne brisati izvor ili stare procene automatski. `hold` je odluka u radnom listu, nije blokada koju softver sprovodi.
5. Ako je izvor nedostupan ili identitet nejasan, ostaviti odluku `pending`/`hold` uz razlog. Nikada ne prevesti grešku servisa u „nema izmene”. Pri ponovnoj proveri dodati novi red sa `supersedes_record_id`, ne prepisivati prethodni pokušaj. Novom izdanju teksta dati novu lokalnu verziju i dokumentovati uticaj na anotacije/manifest.
6. Pre zamrzavanja korpusa, a zatim pre završnog izveštaja, ponoviti dogovorene provere. To je predlog tačaka kontrole; učestalost i odgovorno lice mora odrediti tim. Sačuvati i nerešene/isključene zapise u privatnom pregledu toka korpusa kako se izborom samo završenih provera ne prikrije nedostupnost izvora.

## Rečnik kolona i predložene vrednosti

Sva polja su ručno uneta i nepotvrđena dok ih odgovorno lice ne pregleda. Prazno polje nije negativan nalaz.

| Kolona | Značenje / predlog vrednosti |
| --- | --- |
| `record_id` | Jedinstveni lokalni ID jednog pokušaja provere. |
| `document_id`, `source_version` | ID dokumenta i nepromenljiva lokalna oznaka konkretnog teksta/izdanja. |
| `synthetic` | `true` za izmišljeni zapis, `false` samo za stvarni odobreni materijal. |
| `doi`, `pmid` | Postojeći identifikatori, inače prazno; ne stvarati lažne vrednosti. |
| `provider` | Provereni servis/stranica; ako nije provereno, planirani servis jasno označiti u razlogu. |
| `checked_at_utc` | ISO 8601 UTC sa `Z`, ili prazno kada `not_checked`. |
| `check_status` | `not_checked`, `checked_no_update_found`, `update_found`, `unavailable`, `inconclusive`. `checked_no_update_found` se odnosi samo na taj servis i trenutak, nije globalna potvrda. |
| `identity_status` | `not_checked`, `matched`, `mismatch`, `inconclusive`. |
| `notice_type` | `correction`, `retraction`, `expression_of_concern`, `other`, ili prazno. |
| `notice_identifier` | Identifikator/bezbedna javna adresa obaveštenja ako postoji. |
| `evidence_ref` | Privatna referenca sačuvanog dokaza; bez podataka pacijenata u nazivu. |
| `decision` | `pending`, `hold`, `eligible_for_annotation`, `exclude`; poslednje dve zahtevaju obrazloženje i dogovorenu stručnu odluku. Nije kategorija P/S/N/U niti potvrda prijavljivosti. |
| `reason` | Kratko obrazloženje nalaza, pokrivenosti, ograničenja i uticaja obaveštenja; bez prepisivanja punog rada. |
| `reviewer_code`, `protocol_version` | Privatna šifra odgovornog lica i primenjena verzija pravila; šifra nije anonimizacija. |
| `supersedes_record_id` | Prethodni pokušaj za isti servis/verziju, ako ovaj red predstavlja ponovnu proveru. |

## Kontrola pre korišćenja u pilotu

### Crossref: verzija servisa, smer veze i pokrivenost

Detalji provereni 26.12.2026: [Crossref obaveštenje od 29.05.2026.](https://community.crossref.org/t/deprecating-retraction-watch-annotations-in-the-labs-api/15884) navodi da stare anotacije ostaju u Labs API-ju, ali se nove Crossmark/Retraction Watch izmene više ne šalju tom endpoint-u. Za proveru DOI-ja upućuje na produkcioni REST API; preuzimanje CSV-a je zaseban put. Uspešan odgovor starog servisa zato ne dokazuje ažurnost provere.

[Aktuelna dokumentacija](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) razlikuje `updated-by` na originalnom radu od `update-to` na zapisu obaveštenja. Polje `source` razlikuje `publisher` i `retraction-watch`. Navodi i slabiju obuhvatnost ispravki/izraza zabrinutosti nego povlačenja. To nisu garancije potpune pokrivenosti ili potvrde sadržaja.

**Predlog postupka:** u postojećem `provider`/`reason` zabeležiti interfejs/endpoint, smer veze, izvor tvrdnje i granice pokrivenosti; `checked_at_utc` ostaje vreme stvarnog pokušaja. Datum obaveštenja nije vreme naše provere. Zastareo kanal označiti `inconclusive` uz razlog i ponoviti proveru odobrenim putem; ne prepisivati stari red. Odsustvo ispravke ili izraza zabrinutosti ne pretvarati u potvrdu pouzdanosti. Obaveštenje pročitati pre procene uticaja na citirani deo.

Ovo je dopuna ručnog nacrta, bez novih CSV kolona, mrežnih poziva ili migracije podataka. Nije izvršen DOI upit, preuzet skup metapodataka niti utvrđen status stvarnog rada. Tim tek treba da odobri servise i pravila provere.

### PubMed: inspect both records when related links disagree

Newly examined on 27 December 2026: [NLM's citation-editing documentation](https://www.ncbi.nlm.nih.gov/pubmed/management/help/editing-single/) says that adding a related-citation association creates its reciprocal link, but removing it does not automatically remove the reciprocal association. This describes provider maintenance, not evidence that a particular publication's link is wrong or that a notice has been rescinded.

The [NLM bulletin dated 13 June 2024](https://www.nlm.nih.gov/pubs/techbull/mj24/mj24_pubmed_related_citations.html) describes four link types in search summaries and directs readers to the abstract page for all available related citations. A search-result summary alone is therefore insufficient for this proposed check.

Project proposal: open the original record and the linked notice record; retain each identifier, relation label/direction, check time and permitted private evidence in the existing `reason`/`evidence_ref` fields. Read the notice itself. If the records disagree, a target is unavailable or an earlier link disappears, record `inconclusive` with the precise observation and keep the decision `pending`/`hold` until expert review. Do not infer reinstatement, fabricate a missing link or silently replace the earlier register row. A bibliographic identity can remain `matched` while status is unresolved. Concordant links do not establish complete coverage or reliable content.

This adds no CSV fields or automated calls. No actual PMID, notice status or provider discrepancy was investigated; the pilot team must approve the procedure before use.

### Obaveštenje tipa ispravke može zahvatiti povučeni deo

Dodatni nalaz proveren 26.12.2026: NLM-ova [aktuelna politika, Errata](https://www.nlm.nih.gov/bsd/policy/errata.html) uključuje delimična povlačenja u ispravke. [Bilten od 29.09.2016.](https://www.nlm.nih.gov/pubs/techbull/so16/so16_partial_retractions_pol_change.html) opisuje da se od oktobra 2016. za njih koriste veze ka ispravci umesto posebnih oznaka povlačenja. Ovo je ranija politika ponovo proverena danas, nije nova promena NLM-a.

Praktičan predlog: ne proveravati samo oznaku povučenog rada. Pročitati svako relevantno obaveštenje i utvrditi da li zahvata baš citirani pasus/tabelu. `correction` u registru opisuje vrstu obaveštenja; ne znači „bez uticaja”, niti automatsko isključenje celog rada. Ako je pouzdanost korišćenog dela sporna, predlog je `hold` uz konkretan razlog, verziju i dokaz do stručne odluke. Primer C05 u [sintetičkoj vežbi](CITATION_CALIBRATION.md) razrađuje ovu razliku bez stvarne publikacije ili sprovedene provere.

### Doslednost brojčanih tvrdnji

Pre korišćenja rezultata spoljne studije, uporediti internet sažetak, sažetke na različitim jezicima i odgovarajuću tabelu/metod u dostupnom punom tekstu. Zabeležiti tačnu stranicu, konfiguraciju, skup podataka, imenilac i verziju izvora. Razlika u metrikama nije automatski ispravka, povlačenje ili dokaz pogrešnog istraživanja. Ako nije razjašnjena, predlog je `check_status=inconclusive`, `decision=hold`, uz opis konkretne razlike i privatni dokaz; bibliografski identitet može i dalje biti `matched`. Ne birati povoljniju vrednost niti praviti novu tvrdnju o tačnosti iz neusaglašenog izvora. Ova preporuka ne uvodi automatski validator.

Primer pronađen pri istraživanju 25.12.2026: rad Horilyk i Levytska, [DOI 10.14739/2409-2932.2026.3.366907](https://pharmed.zsmu.edu.ua/article/view/366907), objavljen 13.11.2026. [PDF](https://pharmed.zsmu.edu.ua/article/download/366907/361878/884586), štampana strana 305, ima engleski recall za prvi skup 0,987, a ukrajinski sažetak navodi 0,974; tabela 2 na strani 308 takođe navodi 0,974. Razlika je proverena u tekstu i vizuelno na prvoj strani PDF-a. Nije utvrđeno koja vrednost treba da bude merodavna; nije kontaktiran izdavač niti sprovedena potpuna provera statusa tog rada. Ovo je primer neusaglašenosti, ne tvrdnja o povlačenju ili uzroku razlike. Studija se odnosi na binarnu klasifikaciju drugim modelom; njene brojke ne predstavljaju rezultate MedGemma, P/S/N/U klasifikacije ili izdvajanja šest polja u Pharma Evidence.

Tim treba da usvoji vrednosti i pravila ovog radnog lista, odredi dozvoljene servise, čuvanje dokaza, pristup, rešavanje neusaglašenih nalaza i uticaj svake izmene na uključivanje izvora. Nijedan stvarni rad nije prošao celokupan predloženi postupak provere statusa; gore je zabeležena samo ciljana provera doslednosti brojčanih tvrdnji. Nisu dodati mrežni pozivi, preuzimanje punih radova, prava pristupa servisima ili novi rezultati modela. Stvarni browser scenariji B01–B14 ostaju otvoreni u [AUTH_UAT.md](AUTH_UAT.md).
