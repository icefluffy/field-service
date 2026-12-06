# Handleiding magazijn: materiaal voor werkorders

[Terug naar de inhoud](README.md)

Deze handleiding is voor de magazijnier. Ze legt stap voor stap uit hoe hij materiaal voor een werkorder klaarzet, levert en terugneemt. Dispatchers en buitendienstmanagers kunnen ze lezen om het proces erachter te begrijpen: wie wat doet, welke status wat betekent en hoe het materiaal op de factuur komt.

Bron: de code in icefluffy/field-service en icefluffy/stock-logistics-request (branch 18.0, stand 6 december 2026) en een volledige proefrun op een testdatabase met een magazijngebruiker, in het Nederlands. Wat alleen in de RSN-database is ingesteld (magazijnen, routes, stappen bij het leveren, de echte gebruikers) is niet nagekeken en kan afwijken; zie [Wat RSN zelf moet nakijken](#wat-rsn-zelf-moet-nakijken).

## Het proces in één oogopslag

1. **Technieker** voegt op de werkorder materiaal toe (op de telefoon in het blok Voorraad: product en hoeveelheid). Er ontstaat een **voorraadaanvraag** (SR/xxxxx) in status **Concept**. Alle lijnen van dezelfde werkorder komen samen in één **voorraadaanvraagorder** (SRO/xxxxx).
2. **Technieker** drukt op **Indienen** als zijn lijst compleet is (op de telefoon onder de materiaallijst). Status: **Ingediend**. Vergeet hij het, dan kan de dispatcher of magazijnier ook indienen. Voegt hij daarna nog een product toe, dan komt dat in een nieuwe aanvraag in Concept en drukt hij opnieuw Indienen.
3. **Magazijnier** drukt op **Bevestigen**. Status: **Bezig**. Odoo maakt nu een levering (WH/OUT/xxxxx) aan, gekoppeld aan de werkorder.
4. **Magazijnier** neemt het materiaal uit het rek, controleert de hoeveelheid (en eventueel het serienummer) en drukt in de levering op **Bevestigen**. De levering is **Voltooid**, de voorraadaanvraag gaat naar **Klaar**.
5. **Automatisch**: op de werkorder verschijnt op het tabblad Boekhouding, onder Kosten onderaannemers, een lijn per product met **Materiaal** aangevinkt, de geleverde hoeveelheid en de kostprijs van het product.
6. **Boekhouding** factureert de werkorder. De materiaallijnen komen mee op de factuur.
7. **Retour**: wat niet gebruikt is, komt terug via **Retour** op de levering. Na bevestigen van de retour daalt de hoeveelheid op de materiaallijn van de werkorder.

| Stap | Wie | Waar | Knop | Resultaat |
|---|---|---|---|---|
| Materiaal aanvragen | Technieker (of dispatcher) | Werkorder, blok/tabblad Voorraad | lijn toevoegen | aanvraag Concept |
| Indienen | Technieker (of dispatcher of magazijnier) | Werkorder, blok/tabblad Voorraad, of de aanvraag zelf | Indienen | Ingediend |
| Goedkeuren | Magazijnier | Voorraadaanvraag | Bevestigen | Bezig + levering WH/OUT |
| Leveren | Magazijnier | Levering WH/OUT | Bevestigen | Voltooid; aanvraag Klaar; materiaallijn op werkorder |
| Terugnemen | Magazijnier | Voltooide levering | Retour, daarna Bevestigen | ontvangst WH/IN; materiaallijn verlaagd |
| Factureren | Boekhouding | Werkorder | (facturatie) | materiaal op de factuur |

## Statussen

### Voorraadaanvraag (SR/...)

| Status | Betekenis | Wat nu |
|---|---|---|
| Concept | aangemaakt door de technieker, lijst nog niet klaar | Indienen (technieker, of dispatcher of magazijnier) |
| Ingediend | doorgestuurd naar het magazijn | magazijnier drukt Bevestigen |
| Bezig | goedgekeurd, levering is aangemaakt | levering klaarzetten en bevestigen |
| Klaar | volledig geleverd | niets meer; eventueel retour |
| Geannuleerd | niet meer nodig | eventueel Terug naar concept |

In de aanvraag zie je ook Aantal bezig (in levering), Aantal klaar (geleverd) en Aantal geannuleerd.

### Levering (WH/OUT/...) en ontvangst (WH/IN/...)

| Status | Betekenis |
|---|---|
| In afwachting | er is (nog) niet genoeg voorraad om te reserveren |
| Beschikbaar | voorraad is gereserveerd, klaar om te leveren |
| Voltooid | geleverd (of bij een retour: ontvangen) |

### Op de werkorder: Status aanvraag

Op het tabblad Voorraad van de werkorder staat een statusbalk **Status aanvraag** die de aanvragen van die werkorder samenvat: Concept, Ingediend, Bezig, Klaar of Geannuleerd. Zo ziet de dispatcher zonder het magazijn te bellen hoe ver het materiaal is.

## Dagelijkse werking voor de magazijnier

### Waar vind ik de aanvragen

- App **Voorraadaanvragen** > Bewerkingen > **Voorraadaanvragen**: één lijn per product, met de werkorder (kolom Buitendienstwerkorder), de hoeveelheid en de status.
- Let op de standaardfilter: de lijst toont bij openen alleen **Concept of Bezig**. Aanvragen in **Ingediend** zie je pas als je die filter weghaalt (kruisje) of Ingediend toevoegt via het filtermenu. Tip: haal de filter weg en kies Groeperen op Status, of bewaar een eigen favoriet "Te behandelen" met Concept, Ingediend en Bezig.
- Voorraad > Bewerkingen > **Voorraadaanvraagorders**: de SRO's, één per werkorder, met alle producten samen.
- Voorraad > Bewerkingen > Verplaatsingen > **Leveringen** en **Ontvangsten**: de leveringen en retours zelf.
- Dispatchers vinden dezelfde aanvragen ook via Buitendienst > Operaties > Voorraadaanvragen.

### Een aanvraag behandelen

1. Open de aanvraag (SR/...) of de aanvraagorder (SRO/...).
2. Staat ze in **Concept**? Normaal dient de technieker zelf in als zijn lijst klaar is. Is het dringend, druk dan zelf op **Indienen** (zie [Wie dient in](#wie-dient-in-technieker-dispatcher-of-magazijnier)).
3. Staat ze in **Ingediend**? Druk op **Bevestigen**. Bovenaan verschijnt de knop **Leveringen** met het aantal leveringen.
4. Druk niet op de knop **Klaar** bovenaan de aanvraag. Die zet de aanvraag op Klaar zonder levering: er gaat dan geen voorraad af en er komt geen materiaallijn op de werkorder. Gebruik altijd de levering.

### Leveren

1. Klik op **Leveringen** in de aanvraag (of open de levering via Voorraad > Bewerkingen > Verplaatsingen > Leveringen). Je herkent ze aan Brondocument SRO/xxxxx; de werkorder staat er ook aan gekoppeld.
2. Controleer op het tabblad Bewerkingen per product **Gevraagd** en **Hoeveelheid**. Pas Hoeveelheid aan als je minder meegeeft.
3. Voor producten met serie- of lotnummer: vul het nummer in. Het komt mee op de materiaallijn van de werkorder.
4. Druk op **Bevestigen**. De levering is **Voltooid**.
5. Optioneel: **Afdrukken** voor een pakbon.

Staat de levering op **In afwachting**, dan is er niet genoeg voorraad. Druk op **Controleer beschikbaarheid** na een ontvangst, of lever wat er is: zet Hoeveelheid lager en druk Bevestigen. Odoo vraagt dan **Backorder aanmaken** (de rest komt later in een nieuwe levering) of **Geen backorder** (de rest vervalt). De aanvraag blijft Bezig tot alles geleverd is.

### Retour van ongebruikt materiaal

1. Open de **voltooide** levering van die werkorder.
2. Druk op **Retour**, vul per product de hoeveelheid in die terugkomt en bevestig het venster.
3. Odoo maakt een ontvangst WH/IN/xxxxx, gekoppeld aan dezelfde werkorder. Open ze en druk op **Bevestigen**.
4. De voorraad gaat terug omhoog en de materiaallijn op de werkorder daalt mee. In de proef: 2 remblokken geleverd, 1 retour, materiaallijn ging van 2 naar 1.

Doe retours **vóór** de werkorder gefactureerd wordt. Op een gefactureerde werkorder worden de materiaallijnen niet meer aangepast; dan moet de boekhouding een creditnota maken.

## Voor dispatchers en managers

### Wat je op de werkorder ziet en doet

Op het tabblad **Voorraad** van de werkorder (op de computer):

- de lijst van aangevraagde producten met hoeveelheid en status;
- de knoppen **Indienen** (alleen in Concept), **Annuleren** (Concept, Ingediend, Bezig) en **Terug naar concept** (alleen na annuleren);
- de statusbalk **Status aanvraag**;
- bovenaan de knoppen **Leveringen** en **Retouren** met het aantal.

Op het tabblad **Boekhouding** staan onder Kosten onderaannemers de materiaallijnen (Materiaal aangevinkt). Ze worden bijgewerkt:

- telkens het magazijn een levering of retour bevestigt;
- bij **Voltooien** van de werkorder;
- met de knop **Geleverde materialen overnemen** (zolang de werkorder niet gefactureerd is).

De prijs is de **kostprijs** van het product op het moment van overnemen. Wil RSN een verkoopprijs of opslag factureren, dan moet dat op de factuur of in de productprijs geregeld worden; deze modules doen dat niet.

### Waarom komt er niets aan in het magazijn

| Wat je ziet | Oorzaak | Oplossing |
|---|---|---|
| Aanvraag blijft Concept | de technieker heeft niet op Indienen gedrukt, of voegde later nog een product toe (nieuwe aanvraag) | technieker drukt Indienen; dringend: dispatcher of magazijnier drukt Indienen |
| Magazijnier krijgt geen to-do of melding | veld Magazijniers op het magazijn is leeg, of module Meldingen voor voorraadaanvragen niet geïnstalleerd | Magazijniers invullen (Voorraad > Configuratie > Magazijnen) |
| Melding komt alleen per e-mail, niet in Odoo | voorkeur Notificatie staat op Per e-mail | Mijn profiel > Voorkeuren > Notificatie: In Odoo |
| Magazijnier ziet de aanvraag niet in de lijst | standaardfilter Concept of Bezig verbergt Ingediend | filter weghalen of Ingediend toevoegen |
| Magazijnier ziet alleen zijn eigen aanvragen | hij heeft alleen Gebruiker voorraadaanvragen | groep **Beheerder voorraadaanvragen** geven |
| Fout "geen toegang tot Field Service Location" bij Bevestigen | magazijnier heeft geen buitendienstrechten | groep **Buitendienst / Gebruiker (alleen eigen documenten)** geven |
| Levering blijft In afwachting | te weinig voorraad | ontvangen, Controleer beschikbaarheid, of gedeeltelijk leveren met backorder |
| Geen materiaallijn op de werkorder | aanvraag op Klaar gezet zonder levering, of werkorder al gefactureerd | altijd via de levering bevestigen; Geleverde materialen overnemen |

### Wie dient in: technieker, dispatcher of magazijnier

Normaal dient de **technieker** zelf in: hij voegt zijn materiaal toe en drukt op **Indienen** als zijn lijst compleet is (op de telefoon staat de knop onder de materiaallijst, met de **Status aanvraag**). Het magazijn ziet elke toegevoegde lijn al meteen (zie Meldingen) en weet bij Ingediend dat de lijst af is.

Dispatcher en magazijnier kunnen ook indienen, bijvoorbeeld als de technieker het vergat of als het dringend is. Beide kan, ook door elkaar. Indienen kan op de werkorder (tabblad Voorraad) en op de aanvraag zelf; wie het eerst doet, zet de aanvraag op Ingediend en bij de ander verdwijnt de knop.

- **Dispatcher controleert eerst**: hij kijkt de aanvraag na (product, hoeveelheid), past aan of annuleert, en drukt Indienen. Het magazijn bevestigt daarna.
- **Magazijnier pakt zelf op**: is het dringend of is de dispatcher er niet, dan drukt de magazijnier Indienen en meteen Bevestigen.

Afspraak die RSN kan maken: wat Ingediend is, levert het magazijn meteen; wat na een afgesproken tijd nog in Concept staat, pakt het magazijn zelf op.

### Meldingen: hoe weet je dat er iets klaar moet

Met de module [Meldingen voor voorraadaanvragen](modules/fieldservice_stock_request_notify.md) gaat er een melding uit **telkens als er materiaal wordt toegevoegd** op een werkorder: één product, één melding. Bij Indienen komt er geen nieuwe melding.

| Wie | Wat hij krijgt |
|---|---|
| Magazijniers van dat magazijn | bericht in het kanaal **Magazijn**, to-do **Materiaal klaarzetten: FO...** en een e-mail |
| Coördinator van het dossier | melding en e-mail |
| Coördinator van de klantorder | melding en e-mail |
| Dispatcher | bericht in het kanaal Magazijn, als hij lid is van het kanaal |
| Technieker | bericht (standaard per e-mail) als de levering bevestigd is, zoals voorheen |

De magazijnier werkt vanuit zijn **to-do's** (klokje rechtsboven) of het kanaal Magazijn: klikken opent de aanvraag. De to-do sluit vanzelf als de aanvraag Klaar of Geannuleerd is. Na elke bevestigde levering of retour staat er een notitie op de werkorder.

Wie de meldingen ook in Odoo wil zien (inbox, pushmelding op de telefoon), zet in **Mijn profiel > Voorkeuren** de **Notificatie** op **In Odoo** en staat op de telefoon **Meldingen inschakelen** toe. De e-mail komt in beide gevallen.

Instellen: per magazijn de **Magazijniers** invullen (Voorraad > Configuratie > Magazijnen); zie de [module](modules/fieldservice_stock_request_notify.md).

## Rechten

| Rol | Groepen voor dit proces |
|---|---|
| Magazijnier | Voorraad / Gebruiker; Voorraadaanvraag / **Beheerder voorraadaanvragen**; Buitendienst / **Gebruiker (alleen eigen documenten)** |
| Technieker | Voorraad / Gebruiker; Voorraadaanvraag / Gebruiker voorraadaanvragen; Buitendienst / Gebruiker (alleen eigen documenten) |
| Dispatcher | Buitendienst / Dispatcher (voorraadaanvragen op de werkorder beheren); Voorraad / Gebruiker om leveringen te openen |
| Boekhouding | Boekhouding / Facturatie; Buitendienst / Gebruiker |

Waarom de magazijnier deze drie nodig heeft (nagekeken in de proef):

- **Voorraad / Gebruiker** alleen geeft enkel leesrecht op voorraadaanvragen.
- **Gebruiker voorraadaanvragen** ziet alleen aanvragen die hij zelf heeft aangemaakt, dus niet die van de techniekers. Daarom **Beheerder voorraadaanvragen**.
- Zonder **Buitendienst / Gebruiker (alleen eigen documenten)** mislukt Bevestigen met een toegangsfout op de buitendienstlocatie.

De groepen stel je in via Instellingen > Gebruikers & bedrijven > Gebruikers > gebruiker > tabblad Toegangsrechten. Zie ook [Rollen en rechten](rollen-en-rechten.md).

## Wat RSN zelf moet nakijken

Dit hangt af van de instellingen in de RSN-database en is in de proef niet nagekeken:

- **Leveringsstappen van het magazijn**: de proef gebruikte leveren in 1 stap (rechtstreeks uit WH/Voorraad). Staat het RSN-magazijn op 2 of 3 stappen (picken, inpakken, leveren), dan maakt Bevestigen meerdere opdrachten na elkaar, elk met een eigen knop Bevestigen.
- **Bestemming van de levering**: de levering gaat naar de Voorraadlocatie van de buitendienstlocatie van de werkorder (standaard Partners/Klanten). Wil RSN materiaal eerst naar een werkplaats- of voertuiglocatie brengen, dan moet die Voorraadlocatie op de buitendienstlocatie anders staan.
- **Voertuigen**: als de leveringssoort is ingesteld als laden in of lossen uit een voertuig (module Voorraad in voertuigen), moet de werkorder een voertuig hebben; anders weigert Odoo de levering.
- **Kostprijs** van de producten: staat die op 0, dan komt het materiaal met prijs 0 op de factuur.
- **Meeteenheden**: gebruikers zonder de groep Meeteenheden kregen bij het toevoegen van een aanvraaglijn de fout dat de eenheid verplicht is, ook op de telefoon. Vanaf versie 18.0.1.0.5 van Voorraadaanvragen op werkorders neemt Odoo dan de eenheid van het product; na de update is de groep niet meer nodig.
- **Magazijniers per magazijn**: zonder dit veld krijgt niemand een to-do of melding. Kijk ook na of de uitgaande mailserver werkt, anders komen de e-mails niet aan.

## Zie ook

- [Voorraadaanvragen op werkorders](modules/fieldservice_stock_request.md)
- [Meldingen voor voorraadaanvragen](modules/fieldservice_stock_request_notify.md)
- [Voorraad op werkorders](modules/fieldservice_stock.md)
- [Geleverde materialen naar boekhouding](modules/fieldservice_stock_account.md)
- [Mobiele werkorders (telefoon/tablet)](modules/fieldservice_locomotive_mobile.md)
- [Workflows](workflows.md)
