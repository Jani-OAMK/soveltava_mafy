## Soveltava matematiikka ja fysiikka ohjelmoinnissa IN00CT09-3010
## Projekti

# Tehtävässä kuvataan Pokemon GO -pelissä kulkemani routen reittiä, jonka Lähtöpiste on Toivalankujalla oleva Poke Stop ja päätepiste on Oulunsalon hautausmaan portilla.
# Varmuuden vuoksi kuljin vielä toisen pätkän. Molemmilla matkoilla kävelin, hölkkäsin ja juoksin.
# Käytin myös toista ilmaista appia Sensor Loggeria datan keräämiseen.
# Phypox täytyy olla puhelimessa aktiivinen ja päällimmäinen sovellus. Kulkemisen aikana puhelin oli takkini rintataskussa. Ensimmäinen yritykseni jäi edellisenä päivänä jäi lyhyeksi, kun puhelimen näyttö oli taskussa sammunut ja datan kerääminen pysähtynyt tähän hetkeen.
# Sensor Loggerin pitäisi kerätä dataa taustalla ja toimia myös näyttö suljettuna.
# data_archive-kansiosta löytyy koskematon data ja Data-kansiossa on trimmattu, jossa on poistettu mm satelliittien hakuaika ja pysähdysaika kulkemisten välissä.

## Tehtävänanto:
Tausta
Matkapuhelimen sensoreilla voidaan tutkia käyttäjän liikettä monin eri tavoin. Kiihtyvyyssensori ja gyroskooppi mittaavat liiketilaa, GPS taas kertoo sijainnin. 
Monet yksinkertaiset hyvinvointisovellukset käyttävät kiihtyvyyden havaintoja, koska sensorin virrankulutus on maltillista ja sen käyttöön ei vaadita erillistä suostumusta. Pelkästään kiihtyvyyshavaintojen perusteella on kuitenkin vaikeaa mitata tarkasti matkaa tai arvioida energiankulutusta. 

Projektina suoritetaan samanaikaisesti mitattujen GPS- ja kiihtyvyyshavaintojen analyysi ja tuotetaan siitä laadukas visualisointi.  Työn tuloksena syntyy eräänlainen urheilusovelluksen prototyyppi, jonka avulla voi esimerkiksi analysoida mitattua liikettä harjoittelun ajalta. 

Mittaukset
Kävele ulkona vähintään usean minuutin ajan ja mittaa samalla kiihtyvyyttä ja sijaintia Phyphox-sovelluksella. Pidä puhelin koko ajan samassa asennossa, mielellään melko lähellä ylävartaloa. 

Kävele ensin hitaasti, sitten nopeasti ja lopuksi vielä nopeammin (voit juosta).

Sinun tulee tässä mitata kahta suuretta samanaikaisesti:

- Valitse Phyhoxista plus-symboli oikeasta alanurkasta
- Valitse "Add simple experiment"
- Valitse sensorit "Linear Acceleration" ja "Location"
- Paina ok, käynnistä mittaus aukeavassa "My experiment" -ikkunassa kun olet valmis aloittamaan mittauksen. 

Mittauksen alussa kannattaa vilkuilla Location-välilehteä. GPS-signaalin löytymisessä kestää aikansa. Voit myös pysyä ensin paikallasi ja lähteä liikkumaan vasta, kun GPS-signaali näyttää löytyneen. Voit sitten myöhemmin poistaa molemmista datoista alkupätkän, jonka aikana et liikkunut. 

Mittaus toimii kuten ennenkin, mutta tuottaa nyt kaksi csv-tiedosto (Accelerometer.csv ja Location.csv).

Jos olet estynyt liikkumaan ulkotilassa, ole yhteydessä opettajaan. 

Analyysi ja visualisointi
Tutki, missä kiihtyvyyden komponentissa kävelyliike havaitaan parhaiten, valitse se analyysiin kiihtyvyyden osalta.

Määrittele havainnoista kurssilla oppimasi perusteella seuraavat asiat ja esitä ne numeroina visualisoinnissasi:
- Askelmäärä laskettuna suodatetusta kiihtyvyysdatasta
- Askelmäärä laskettuna kiihtyvyysdatasta Fourier-analyysin perusteella
- Keskinopeus (GPS-datasta)
- Kuljettu matka (GPS-datasta)
- Askelpituus (lasketun askelmäärän ja matkan perusteella)

Esitä ainakin seuraavat kuvaajat:
- Suodatettu kiihtyvyysdata, jota käytit askelmäärän määrittelemiseen.
- Analyysiin valitun kiihtyvyysdatan komponentin tehospektritiheys
- Reittisi kartalla

 
Tehtävän palautus
Kirjoita koodi Python-skriptinä ja visualisoi käyttäen Streamlit-kirjastoa.

Tehtävä palautetaan Gitissä.

Jos sinulle sopii palauttaa tehtävä ja data julkiseen repoon: Palauta linkki julkiseen Github-repoon, jossa on skripti ja datatiedostot (varmista, että skripti toimii komennolla streamlit run <url> ja repo on julkinen!). Tällöin siis datatiedoston polun pitää osoittaa Gittiin (https://raw.githubusercontent.com/....)

Jos et halua käyttää julkista repoa, palauta linkki yksityiseen ja liitä opettaja (ilpovirt) kollaboraattoriksi. Suora streamlit run <url> ei tällöin toimi opettajalla, joten opettaja kloonaa repon. Varmista, että skriptin voi ajaa kloonatusta reposta ilman hakemistopolkujen muokkauksia tms. 

En arvioi tehtävää, jos siinä on käytetty paikallisia hakemistopolkuja tai jokin muu syy estää sen suoran ajamisen. 
En myöskään arvioi tehtävää, jos siinä on käytetty sellaisia kirjastoja, joihin ei ole tällä kurssilla tutustuttu. 

Streamlit-ohjevideo
https://unioulu-my.sharepoint.com/:v:/g/personal/ilpovirt_oamk_fi/EdXWSbXbEQpKocFORvbN3W4BEx1SEMLODOTudlKXfBrl9Q?e=TWmhY4
Esimerkkikoodia gitissä
https://github.com/ilpovirt/streamlit_map

Valmis tehtävä voisi näyttää esimerkiksi tältä, mutta visualisointia voi kehittää paremmaksi myös oman mielensä mukaisesti!
https://moodle.oulu.fi/pluginfile.php/3921299/mod_assign/intro/Liikunta.png

Arviointi
Maksimipistemäärä 1p


Mittaus ja lukuarvot:
Havainnot on tehty oikein ja ne näyttävät loogisilta 0.5p
Askelmäärä kahdella tavalla (0.5p + 0.5p)
Keskinopeus 0.5p
Matka 0.5p
Askelpituus 0.5p

Seuraavat pisteet kuvaajista ja grafiikasta:
Suodatetun kiihtyvyysdatan kuvaajat 1p
Tehospektrin kuvaajat 1p
Karttakuva 1p

Yleinen selkeys ja esityksen loogisuus antavat 1p

## Käynnistys 
Ajetaan terminaalissa: streamlit run projekti.py
ladattava versio ajetaan py -3 -m streamlit run projekti.py

Streamlit voidaan ajaa myös GitHubin raw-osoitteesta (blob-osoite palauttaa HTML-sivun).
# py -3 -m streamlit run https://raw.githubusercontent.com/Jani-OAMK/soveltava_mafy/refs/heads/main/Projekti/projekti.py