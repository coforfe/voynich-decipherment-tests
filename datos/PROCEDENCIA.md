# Procedencia de los datos

Descargados el 2026-12-09 con `curl`. No sobrescribir: si se actualizan, guardar con otro nombre.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `raw/ZL3b-n.txt` | https://www.voynich.nu/data/ZL3b-n.txt | Transliteración completa Landini-Zandbergen (ZL), versión 3b de 13/05/2025, formato IVTFF 2.0, alfabeto EVA. Mantenida por René Zandbergen. | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `referencia/pg218_latin_caesar.txt` | https://www.gutenberg.org/cache/epub/218/pg218.txt | César, *De Bello Gallico* I-IV (latín) | `84ac8411841a4d8f5f4a49b6a2cd1f466917c6a5af72916d5e0b2b1ecb2f659c` |
| `referencia/pg23306_latin_descartes.txt` | https://www.gutenberg.org/cache/epub/23306/pg23306.txt | Descartes, *Meditationes de prima philosophia* (latín) | `d6fea49898f02970a21e45bf7eebe3527272cd30418adf628e2b850f7d7ff0ad` |
| `referencia/pg2000_es_quijote.txt` | https://www.gutenberg.org/cache/epub/2000/pg2000.txt | Cervantes, *Don Quijote* (español) | `8a3738c61aa507f2319fad526a886c2de74c17c7ba1d64726c53d3591fa62321` |
| `referencia/pg1342_en_austen.txt` | https://www.gutenberg.org/cache/epub/1342/pg1342.txt | Austen, *Pride and Prejudice* (inglés) | `3f6bb9d6f78e0293b56acd4714dd68cb7d6d1d293402031ce9d5a216bcaf9d75` |

La transliteración EVA no es una traducción: asigna letras latinas arbitrarias a cada glifo
del manuscrito (Beinecke MS 408, Universidad de Yale) para poder procesarlo por ordenador.

## Añadidos el 2026-12-10 (hipótesis del cifrado verboso)

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/pg45334_it_promessi_sposi.txt` | https://www.gutenberg.org/cache/epub/45334/pg45334.txt | Manzoni, *I promessi sposi* (italiano) | `4cdd962f1910a49091b945eff4233798b8c13f74b011cee75a8cccc7467d3612` |
| `referencia/pg5323_de_effi_briest.txt` | https://www.gutenberg.org/cache/epub/5323/pg5323.txt | Fontane, *Effi Briest* (alemán) | `fc2cc841038004b845426452f808e6537045604d66d2878c7007a8909e9240df` |

## Añadidos el 2026-12-10 (alemán medieval, a petición del usuario)

Descargados de https://www.gutenberg.org/ebooks/NNNNN.txt.utf-8 (redirige a la caché de Gutenberg).

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/pg47465_gmh_ackermann.txt` | https://www.gutenberg.org/ebooks/47465.txt.utf-8 | Johannes von Tepl, *Der Ackermann aus Böhmen* (hacia 1400, Bohemia; prosa en alto alemán temprano), edición de J. Knieschek (Praga, 1877), con aparato crítico y estudio del editor | `150d586112495814a6c09fdad2b645d6e552ff8cc158aa8cad7abe8db1129619` |
| `referencia/pg48888_gmh_nibelunge.txt` | https://www.gutenberg.org/ebooks/48888.txt.utf-8 | *Der Nibelunge liet* (hacia 1200, zona bávaro-austriaca; verso en alto alemán medio), edición de K. Simrock (Stuttgart, 1892), ortografía normalizada | `36da83bb4c2b022f73e82ad10e4a8256deaba150a709320892a3814fc11f3996` |

Solo se usa el texto medieval: `analisis/preparar_aleman_medieval.py` lo separa del aparato crítico,
el estudio y las notas del editor y lo escribe en `derivados/`.

## Añadidos el 2026-12-10 (lenguas romances medievales, a petición del usuario)

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/pg9053_oc_peire_raimon.txt` | https://www.gutenberg.org/ebooks/9053.txt.utf-8 | *Poésies du troubadour Peire Raimon de Toulouse* (activo h. 1190-1222; verso en occitano antiguo), edición y traducción francesa de J. Anglade (1920) | `7762e9bb6004e3c4083aac781c10c5052d7d7bae7fe6963027dd099959d3abb6` |
| `referencia/ia_oc_lommatzsch_liederbuch.txt` | https://archive.org/download/provenzalisches00lomm/provenzalisches00lomm_djvu.txt | E. Lommatzsch, *Provenzalisches Liederbuch* (Berlín, 1917): antología de trovadores (h. 1100-1290) con biografías en occitano y glosas en alemán. **Texto de OCR de Internet Archive** (ejemplar de la Universidad de Toronto), con errores de lectura | `d117579585a298523b48cf1c11c2ffc55e0f18b9664eaf2c07cadf771b18d41e` |
| `referencia/pg1012_it_dante_commedia.txt` | https://www.gutenberg.org/ebooks/1012.txt.utf-8 | Dante Alighieri, *La Divina Commedia* (h. 1306-1321; verso florentino) | `568035b4af7bda4f69f8ed5dea160f59bcf5b9371c7f2a62a97f94b826c0c1c6` |
| `referencia/pg21424_it_boccaccio_comento1.txt` | https://www.gutenberg.org/ebooks/21424.txt.utf-8 | G. Boccaccio, *Il Comento alla Divina Commedia e gli altri scritti intorno a Dante*, vol. 1 (h. 1351-1373; prosa florentina), edición de D. Guerri (Bari, Laterza, 1918) | `73e9f3de7bd6f0ccf5326e64815c9b1b7fdefede42751cc3d4547abeac5f73d5` |

Solo se usa el texto medieval: `analisis/preparar_romance_medieval.py` quita traducciones, glosas,
notas, títulos y citas latinas y lo escribe en `derivados/`. Gutenberg no tiene occitano medieval
completo (solo de los siglos XVII y XIX) y no se encontraron textos libres de catalán antiguo de
extensión suficiente.

## Añadidos el 2026-12-10 (hebreo medieval, a petición del usuario)

Exportación pública de la base de datos de Sefaria en Hugging Face (`Sefaria/database_export`, rama `main`), archivo
`merged.txt` en hebreo de cada obra. Licencias según la API de Sefaria (`/api/texts/versions/...`) consultada el
2026-12-10.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/sefaria_he_albo_ikkarim.txt` | https://huggingface.co/Sefaria/database_export/resolve/main/txt/Jewish%20Thought/Rishonim/Sefer%20HaIkkarim/Hebrew/merged.txt | Joseph Albo, *Sefer ha-Ikkarim* (1425, Castilla y Aragón; prosa filosófica escrita en hebreo), edición de I. Husik; versión «Sefer Ha-'ikkarim» de la Biblioteca Nacional de Israel. Licencia CC-BY | `32c5361232a12e4bf73e88b02cd64701014e78a39ce4050174967e63dfb4dca3` |
| `referencia/sefaria_he_ran_derashot.txt` | https://huggingface.co/Sefaria/database_export/resolve/main/txt/Jewish%20Thought/Rishonim/Derashot%20HaRan/Hebrew/merged.txt | Nissim de Gerona, *Derashot ha-Ran* (siglo XIV, Cataluña; sermones en hebreo), texto de Wikisource hebrea. Licencia «unknown» en Sefaria; Wikisource publica con CC-BY-SA (NO VERIFICADO para esta página concreta) | `13845b331411b8849a9222e888b9076a889d90a172f33b0175837c70bf2ec27f` |

`analisis/preparar_hebreo_medieval.py` quita la cabecera, las etiquetas HTML y las referencias del editor, y
translitera cada letra hebrea a una letra latina fija (א a, ב b, ג g, ד d, ה h, ו w, ז z, ח j, ט f, י y, כ/ך k,
ל l, מ/ם m, נ/ן n, ס s, ע o, פ/ף p, צ/ץ c, ק q, ר r, ש v, ת t) en `derivados/`.

## Añadidos el 2026-12-10 (árabe medieval, a petición del usuario)

Corpus OpenITI (Open Islamicate Texts Initiative), repositorios de GitHub por siglo de la hégira, rama `master`.
Licencia del corpus: CC BY-NC-SA 4.0 (registro de Zenodo 17767721, versión 2025.1.9, consultado el 2026-12-10).
Son versiones «limpias»: OpenITI quitó en 2023 las introducciones, notas e índices de los editores modernos.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/openiti_ar_ibnbattuta_rihla.txt` | https://raw.githubusercontent.com/OpenITI/0800AH/master/data/0779IbnBattuta/0779IbnBattuta.Rihla/0779IbnBattuta.Rihla.Shamela0011769-ara1.completed (repositorio `0800AH`, commit `5510794124fa` del 2026-11-13) | Ibn Battuta, *Rihla* (*Tuhfat al-nuzzar*, dictada en 1355 en Fez; prosa narrativa), edición de la Academia del Reino de Marruecos (Rabat, 1417 h.), vía al-Maktaba al-Shamila | `288bde2f7066f50cdf6d7bd111a5da93129de1f0e8a5db511407fe907596608e` |
| `referencia/openiti_ar_ibnbaytar_jami.txt` | https://raw.githubusercontent.com/OpenITI/0650AH/master/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1 (repositorio `0650AH`, commit `5bb0f1f2827d` del 2026-12-08) | Ibn al-Baytar (Málaga, m. 1248), *al-Jami' li-mufradat al-adwiya wa-l-aghdhiya* (h. 1240; diccionario de plantas medicinales, remedios y alimentos), edición de Dar al-Kutub al-'Ilmiyya (Beirut, 2001) | `7cd5618a5ee2c8a195fa552a46d46da333803671fe21227585981323ef371862` |

`analisis/preparar_arabe_medieval.py` quita la cabecera `#META#`, las marcas de OpenITI (páginas, hitos,
párrafos), los capítulos y títulos añadidos por los editores, las cifras y la puntuación, y translitera cada letra
árabe a una letra latina fija (ا آ أ إ ء ى a, و ؤ u, ي ئ i, ع o, ه ة e, ب b, ت ث t, ج j, ح h, خ w, د ذ d, ر r,
ز z, س s, ش c, ص y, ض ظ p, ط g, غ v, ف f, ق q, ك k, ل l, م m, ن n) en `derivados/`. Los textos no tienen
vocales breves escritas (cero harakat).

## Añadidos el 2026-12-10 (catalán medieval, a petición del usuario)

Viquitexts (Wikisource en catalán), descargado el 2026-12-10 con la API de MediaWiki. Las obras son de dominio
público; las transcripciones de Wikisource se publican con licencia CC BY-SA 4.0. Cada archivo une las páginas en
orden de lectura, con una línea `<!-- PAGINA: título | revid N -->` antes de cada una.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/viquitexts_ca_curial_guelfa.html` | https://ca.wikisource.org/wiki/Curial_y_Guelfa (páginas «Llibre I», «Llibre II» y «Llibre III», revisiones 136015-136017; HTML de `action=parse`) | *Curial e Güelfa* (anónimo, h. 1435-1462; novela caballeresca en prosa), edición de A. Rubió y Lluch (Barcelona, 1901). Sin las «Observacions preliminars» ni las «Notes i errates» | `bb427e3bc1a18f4a75e7ada27f32ac793836c8363416fd56ea0fd9a1ab6daaa8` |
| `referencia/viquitexts_ca_muntaner_cronica_pagines.txt` | https://ca.wikisource.org/wiki/Chronik_des_edlen_en_Ramon_Muntaner (wikitexto de las páginas 37-586 del facsímil «Pàgina:Chronik des edlen en Ramon Muntaner (1844).djvu/N», 550 páginas, revisión más reciente 177401) | Ramon Muntaner, *Crònica* (1325-1328; prosa histórica), edición de K. Lanz (Stuttgart, 1844): prólogo y capítulos I-CCXCVIII, sin la portada, el índice ni el prefacio en alemán | `5bb61e740fe17b7e22d61a90636acef677332c4b4bc911b5822a51b19440647d` |

La primera descarga de Muntaner por capítulos chocó con el límite de peticiones de Wikimedia; se usaron entonces
las páginas del facsímil en lotes de 50. `analisis/preparar_catalan_medieval.py` quita el marcado, las notas del
editor, las tablas, los rótulos de capítulo y las cifras, y escribe el texto en `derivados/` con la ortografía de
las ediciones (sin apóstrofos).

## Añadidos el 2026-12-10 (dialectos medievales del norte de Italia, a petición del usuario)

Texto de OCR (`_djvu.txt`) de Internet Archive, descargado el 2026-12-10. Ediciones de 1891-1901, de dominio
público (las dos primeras figuran como NOT_IN_COPYRIGHT o sin restricción en los metadatos del archivo).

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/ia_vec_ulrich_trattati.txt` | https://archive.org/download/trattatireligios00ulriuoft/trattatireligios00ulriuoft_djvu.txt | J. Ulrich (ed.), *Trattati religiosi e Libro de li exempli in antico dialetto veneziano* (Bolonia, Romagnoli dall'Acqua, 1891; ejemplar de la Universidad de Toronto): sermones y ejemplos en veneciano antiguo, del ms. Add. 22557 del Museo Británico (fines del s. XIII o principios del XIV) | `b8aeef89cb2e32d43b02a7c8c61cf447349e7584ff7d7535148c94ac6a778c63` |
| `referencia/ia_lmo_bonvesin_tre_scritture.txt` | https://archive.org/download/illibrodelletre00bonvgoog/illibrodelletre00bonvgoog_djvu.txt | Bonvesin da la Riva, *Il libro delle tre scritture* y *Il volgare delle vanità* (milanés antiguo, verso, h. 1270-1300), ed. V. De Bartholomaeis (Roma, Società Filologica Romana, 1901; escaneo de Google) | `7b2825f81d5d30a73180f197b1b7a9e3a4f6e5d2fca06fc704f8cd882ca0617c` |
| `referencia/ia_vec_novati_brendano.txt` | https://archive.org/download/LaNavigatioSanctiBrendaniNovati/La_Navigatio_Sancti_Brendani_Novati_djvu.txt | F. Novati (ed.), *La «Navigatio Sancti Brendani» in antico veneziano* (Bérgamo, 1892). **Descargado pero no usado**: el OCR lee la «ſ» larga como «f» y «st» como «ll»/«lt» de forma irregular | `879d032b91b75eaa3d16f3e99353772b0fa69d43edf544e011bde1c2b859fd9d` |

`analisis/preparar_norte_italia_medieval.py` toma solo el texto dialectal (sin introducción, erratas, notas,
glosario ni índice; sin la «Scrittura rossa» de Bonvesin, que lleva variantes a pie de página mezcladas con el
texto), quita números de página, verso y línea, une palabras partidas, restituye la «ç» que el OCR lee como «9» o
«^» y escribe el resultado en `derivados/`. El texto conserva errores de OCR.

## Añadidos el 2026-12-10 (arco alpino, a petición del usuario)

Texto de OCR (`_djvu.txt`) de Internet Archive, descargado el 2026-12-10 a las 15:07 UTC. Ediciones de 1871-1906, de
dominio público (la primera y la tercera, con la marca Public Domain Mark 1.0 en los metadatos del archivo).

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/ia_pms_romanische_studien4.txt` | https://archive.org/download/RomanischeStudienVol4A1879-80/Romanische_Studien_4_1879-80_djvu.txt | *Romanische Studien* 4 (1879-80; escaneo de Google subido por ARLIMA). Se usan solo las pp. 1-36: W. Foerster (ed.), «Galloitalische Predigten», los llamados *Sermoni subalpini* (22 sermones en piamontés antiguo, ms. D. VI. 10 de la Biblioteca Universitaria de Turín, fines del s. XII o principios del XIII) | `6e30bdb115167c731c315bf0b9acd2078570e6148661fe0d8ba36236949a3f6d` |
| `referencia/ia_gsw_justinger_berner_chronik.txt` | https://archive.org/download/diebernerchronik00just/diebernerchronik00just_djvu.txt | G. Studer (ed.), *Die Berner-Chronik des Conrad Justinger* (Berna, 1871; ejemplar de la Universidad Brigham Young): crónica de Berna en alemánico, empezada en 1420. Los apéndices latinos (*Cronica de Berno*) solo se usan como léxico latino | `5bd0a64991cfc752b8f2932cdb39dbdf6e45079461f1fab0cc0815f4184c4b13` |
| `referencia/ia_roh_chiampel_psalter.txt` | https://archive.org/download/DesEngadinischePsalterDesChiampel/Des_Engadinische_Psalter_Des_Chiampel_djvu.txt | J. Ulrich (ed.), *Der engadinische Psalter des Chiampel* (Dresde, 1906; escaneo de Google subido por ARLIMA): salmos y cantos en romanche de la Baja Engadina, Basilea, 1562. **No es medieval**: es de los textos romanches más antiguos de cierta extensión | `bd6a9ff4a5f5eeb1571dbedcacf72cd0d37d7710e90bfb42100391b3bc2bd31a` |

`analisis/preparar_alpino_medieval.py` toma solo el texto vernáculo, quita las notas de variantes de Justinger, los
títulos, íncipits latinos e indicaciones de melodía en alemán de Chiampel, y separa frase a frase las citas latinas
de los sermones y de la crónica (con léxicos latino y vernáculo). Escribe el resultado en `derivados/`. El texto
conserva errores de OCR; en los sermones, la «ſ» larga aparece siempre como «f».

## Añadidos el 2026-12-18 (turco anatolio antiguo, a petición del usuario)

Descargados el 2026-12-18 entre las 10:40 y las 10:43 UTC. Las páginas de Wikisource se pidieron una a una con
`https://tr.wikisource.org/w/index.php?title=<página>&action=render` (HTML del cuerpo de la página, sin el marco del
sitio) y se guardan juntas, en orden, cada una precedida de un comentario `<!-- PAGINA nn: <url> (action=render) -->`.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `referencia/ws_ota_dede_korkut_dresde.html` | https://tr.wikisource.org/wiki/Kitâb-ı_Dedem_Korkut_Alâ_Lisan-ı_Tâife-i_Oğuzân (índice) y sus 14 subpáginas | *Kitâb-ı Dedem Korkut alâ lisân-ı tâife-i Oğuzân*, transcripción del manuscrito de Dresde (copia del s. XVI de doce relatos oguces compuestos hacia el s. XV), hecha en Wikisource a partir del facsímil; la página la declara sin derechos propios (transcripción no científica de una obra de dominio público) | `898005cfc8e072cb2ca7cdfaad2266279b8ce9d0c8ad629b454b421c032964ea` |
| `referencia/ws_ota_ahmedi_iskendername_1_700.html` | https://tr.wikisource.org/wiki/İskendernâme y sus subpáginas 1-100 a 601-700 | Ahmedî, *İskendernâme* (h. 1390), dísticos 1-700 (lo único publicado en Wikisource) | `7ae71e09f250aa7429d5edf26b52e13cb7286670fdd28e27ef66281eddde1c67` |
| `referencia/ia_ota_timurtas_mevlid.txt` | https://archive.org/download/MevlidVeslet--n-Necet-S-leymanMelebi/Mevlid%2520%252F%2520S%25C3%25BCleyman%2520%25C3%2587elebi_djvu.txt | Süleyman Çelebi, *Vesîletü'n-necât* o *Mevlid* (1409), ed. Faruk K. Timurtaş, *Türk Klasikleri* 30 (Estambul, Millî Eğitim Bakanlığı, 1990; 1.ª ed. 1970). OCR de Internet Archive. Quien lo subió lo marca como Public Domain Mark 1.0, pero la edición es de 1970-1990 y **probablemente sigue protegida (NO VERIFICADO)**: se usa solo en local para contar letras y palabras, y no se redistribuye | `9a91bc533c2a5aaa9dd4ad3d0b50be76d8d2d8be7aea9da7cd31c66dc5169cd9` |

`analisis/preparar_turco_anatolio.py` toma de Dede Korkut solo los doce relatos (sin la página «Giriş», que lleva
notas árabes y persas de las guardas, ni la última), quita la cabecera de navegación y las marcas de página; del
*İskendernâme*, los dísticos sin su número; del *Mevlid*, solo los dísticos del «texto antiguo y original» (sin la
versión posterior que la edición añade, ni títulos, traducciones modernas de aleyas y hadices, notas o glosario).
Pasa a minúsculas con las reglas del turco y escribe la «ı» sin punto como «q», letra que el turco no usa. Escribe
`derivados/dede_korkut_texto.txt` (31.475 palabras) y `derivados/turco_verso_texto.txt` (16.245 palabras:
*İskendernâme* 8.836 y *Mevlid* 7.409). El *Mevlid* conserva errores de OCR.

## Añadidos el 2026-12-20 (pruebas 21-24, a petición del usuario)

Descargados el 2026-12-20 entre las 12:22 y las 12:39 (hora de Madrid). Las páginas de Wikisource en persa se pidieron
con la API (`https://fa.wikisource.org/w/api.php`, agente «voynich-research-script/1.0»): el *Golestán* como texto
visible de cada página (`action=parse`, se guarda el texto sin etiquetas HTML ni notas) y el *Diván* de Hafez como
wikitexto de las páginas del libro escaneado (`prop=revisions`, espacio «برگه», páginas 22-533 del PDF «حافظ قزوینی
غنی.pdf»), porque las páginas de cada poema solo enlazan a ellas. Cada página va precedida de una línea
`=== PÁGINA ... | revid nnn ===` con su título y su número de revisión.

| Archivo | Fuente | Contenido | SHA-256 |
|---|---|---|---|
| `raw/alternativas/IT2a-n.txt` | https://www.voynich.nu/data/IT2a-n.txt | Transliteración de Takahashi (1999) en EVA, formato IVTFF 2.0, versión 2a de 02/02/2023 modificada el 25/06/2025 (R. Zandbergen) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `raw/alternativas/GC2a-n.txt` | https://www.voynich.nu/data/GC2a-n.txt | Transliteración de Glen Claston en el alfabeto v101, IVTFF 2.0, versión 2a de 05/02/2023 modificada el 25/06/2025 | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `referencia/ws_fa_golestan_saadi.txt` | https://fa.wikisource.org/wiki/کلیات_سعدی/گلستان (prefacio «دیباچه» y capítulos «باب اول» a «باب هشتم») | Saadi, *Golestán* (1258), ed. M. A. Forughi | `707875540c412af1e8fe32fc3930fe7b5f952af965ecd153dd828578650bf56c` |
| `referencia/ws_fa_divan_hafez_paginas_poema.txt` | https://fa.wikisource.org/wiki/دیوان_حافظ (597 subpáginas, wikitexto) | Páginas de cada poema del *Diván*: solo cabecera y enlace a las páginas del libro escaneado; se usan para saber qué páginas del libro contienen poemas | `2cf718222787a07e792fb64856c91245a7e9365b050b20d67915f8f5bc8b22ff` |
| `referencia/ws_fa_divan_hafez.txt` | https://fa.wikisource.org/wiki/برگه:حافظ_قزوینی_غنی.pdf/22 a /533 (511 páginas, wikitexto) | Hafez, *Diván* (h. 1340-1390), ed. M. Qazvini y Q. Ghani (Teherán, 1941), transcrito en Wikisource | `87a2d159db0edcf00acc97e83ee3315f5cbf2847bc4deb1bfa9e0015fe9ec091` |
| `referencia/ia_chg_sayfi_saroyi_guliston.txt` | https://archive.org/download/GulistonBit-Turkiy-SayfiSaroyi/Sayfi%20Saroyi.%20Gulistoni%20bit-turkiy_djvu.txt | Sayf Sarayi, *Gulistan bit-Turki* (1391), ed. N. Davron (Taskent, 1989), en cirílico uzbeko; OCR de Internet Archive. La edición está abreviada y adapta la ortografía al uzbeko moderno | `ba0d8cdc66f697792e4770c907a1163ef2f58015f73729a80b7ac52578b628df` |
| `referencia/ia_chg_atayi_gazelleri.txt` | https://archive.org/download/AaatayYIriAtayAninGazelleri/Chaghatay%20Shairi%20Atayinin%20Qazelleri_djvu.txt | K. Eraslan, *Çağatay şâirî Atayî'nin gazelleri* (s. XV), transcripción turca con traducción y glosario; OCR de Internet Archive. Su texto da solo 1.469 palabras y no se usa en las medidas | `ab8ff2e960de70c44826404ef5bdbe96ad101cb9465df21e0ab80d52dfd6c0cf` |
| `raw/beinecke/manifest_2002046.json` | https://collections.library.yale.edu/manifests/2002046 | Manifiesto IIIF de la digitalización de Beinecke MS 408 («Cipher manuscript», Yale University Library) | `317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309` |
| `raw/beinecke/herbario_500/f*.jpg` | `https://collections.library.yale.edu/iiif/2/<id>/full/500,/0/default.jpg` (un id por página, del manifiesto) | 120 páginas del herbario ($I=H en ZL) a 500 px de ancho; faltan los paneles desplegables del f90 y del f95 y el f94v, que no tienen imagen propia en el manifiesto. Folio, URL y SHA-256 de cada imagen en `inventario.tsv` | `3c95fac1db9cbb5f1cb27c5c64b6dd1c77d720b2294e34776ca8506f1f58b599` (inventario) |

`analisis/preparar_persa_chagatai.py` quita de Saadi la barra de navegación; de Hafez toma solo los dísticos y
hemistiquios (plantillas `{{ب|...}}` y `{{م|...}}`) de las páginas 110-515 del libro; de Sayf Sarayi, el texto desde el
prólogo del autor hasta el final del *Gulistan*, sin el prefacio del editor, encabezados, notas, números de página ni
marcas de agua, y sin el poema *Suhayl y Guldursun* que la edición añade; de Atayî, los versos del apartado «METİN».
El persa se translitera con el esquema del árabe más ی→i, ک→k, ۀ→e, پ→b, چ→j, ژ→z y گ→k (como en los manuscritos que
no distinguían esas letras); el chagatai, con el alfabeto latino uzbeko (sin «x»). Escribe en `derivados/`:
`golestan_saadi_texto.txt` (36.308 palabras), `hafez_divan_texto.txt` (65.107), `sayfi_gulistan_texto.txt` (30.353)
y `atayi_gazeller_texto.txt` (1.469).

El generador de la prueba 24 no usa ningún archivo de Alex Bouchard: su repositorio no declara licencia, así que solo
se leyó su descripción (informe `fab_RAPPORT.md`) y el generador se reimplementó desde cero.

## Añadidos el 2026-12-20 (pruebas 25-30, a petición del usuario)

Descargados el 2026-12-20 con `git clone --depth 1` (hora de Madrid). Las pruebas 25, 26, 27 y 30 no usan datos nuevos.

| Carpeta | Fuente | Contenido y licencia | Versión |
|---|---|---|---|
| `raw/naibbe/repo/` (14:56) | https://github.com/greshko/naibbe-cipher | Código y datos del artículo de M. A. Greshko, «The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext», *Cryptologia* (2025), https://doi.org/10.1080/01611194.2025.2566408. Licencia MIT modificada: permite usar y modificar el código y los datos si se conserva el aviso de copyright y se cita el artículo. | commit `5145f526b52741a6dca14201147f687e62c7162e` (04/11/2026) |
| `raw/cremma/repo/` (15:02) | https://github.com/HTR-United/CREMMA-Medieval-LAT | CREMMA Medii Aevi: transcripción grafemática (con abreviaturas) de 18 manuscritos latinos de los siglos XII-XVI, en ALTO XML, línea a línea. Licencia CC BY 4.0 (`htr-united.yml`). | commit `292525969ad98380b398e6606a9c2a36d51913ae` (12/07/2024) |

Archivos usados del repositorio de Greshko (SHA-256):

| Archivo | Uso | SHA-256 |
|---|---|---|
| `references/naibbe_tables.csv` | Tablas del cifrado (414 entradas), sin cambios | `4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec` |
| `naibbe.py` | Leído para reimplementar el procedimiento; no se ejecuta | `3f5e353d2c50f4e6a6b81567ca31cee4f0537a490b6346d054d26661648a6003` |
| `figure_utils/entropy/data/naibbe_reference_ciphertexts.csv` | Tres de sus 20 textos cifrados de referencia (columnas 52_01-52_03) | `6d1b21bb6ccf4c422ced30e4559cc23dff25d301330a7c695614950739deae14` |
| `encrypted/nathist_output_ciphertext.txt` | Su cifrado de Plinio | `9cdf2de12f371ac7efdb2e78713f229ada508286c1717758184238a59cd64326` |
| `input/examples/nathist_book16.txt` | Plinio, *Historia natural*, libro 16 (texto llano) | `957909f4982f7ff723dfaaf456678f0a131b844a5c2a8130d8ec75a8740397db` |

Del repositorio CREMMA se usan los 121 archivos `data/*/*.xml` (sin las copias `*.chocomufin.xml`) y
`data-registry.csv` (`f59381511f38b3eef79a843f86a423d4c264fdf7357013a6fc6887c2e1fa443e`). Sus SHA-256 están en
`raw/cremma/inventario.tsv` (`7617289b3150fdc86d2d5c1d24b09c90b3aecb2ac184d9a972489f2f405772e0`). No se ha copiado ni
modificado ningún archivo de los dos repositorios.

## Usados el 2026-12-20 sin descargas nuevas (pruebas 31-43)

Las pruebas 31-43 no descargan nada. Usan los textos de las pruebas anteriores, las tablas de Greshko y CREMMA (arriba)
y las 120 imágenes del herbario de la prueba 23. Del repositorio de Naibbe se usan además los datos de:

| Carpeta | Contenido | Licencia y cita | Huella |
|---|---|---|---|
| `raw/naibbe/repo/figure_utils/gaskell_bowern_2022/data/gibberish_transcriptions/` | 38 transcripciones anónimas de texto sin sentido escrito a mano por voluntarios (prueba 35) | Licencia MIT modificada del repositorio, que obliga a citar: Gaskell, D. E. y Bowern, C. L. (2022). Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text. *CEUR Workshop Proceedings*, International Conference on the Voynich Manuscript 2022, Universidad de Malta. | SHA-256 de los 38 archivos concatenados en orden alfabético: `a5dc1ee27fb34f94b383aca4d18277cc4d83924f1622511c6e94fe1cf13ae6de` |

Las tablas de la prueba 42 (efemérides) y los registros latinos de la prueba 40 son sintéticos y se generan en el
propio script. No se ha copiado ni modificado ningún archivo de los repositorios.

## Añadidos el 2026-12-20 (pruebas 44-46, a petición del usuario)

Descargados el 2026-12-20 a las 16:49 (hora de Madrid) con `curl`, cada uno en su carpeta nueva. No se modifican.

| Archivo | Origen | Contenido y derechos | Bytes | SHA-256 |
|---|---|---|---|---|
| `raw/ars_notoria/turner_1657_djvu.txt` | https://archive.org/download/bim_early-english-books-1641-1700_ars-notoria-the-notory-_turner-robert_1657/bim_early-english-books-1641-1700_ars-notoria-the-notory-_turner-robert_1657_djvu.txt | OCR del Internet Archive de *Ars notoria: the notory art of Solomon*, trad. Robert Turner (Londres, 1657); obra de dominio público | 174.855 | `ce68145e5601bdad7aa78a8f59c9120acb1f2a44a192d7146ad5b2d76c8db135` |
| `raw/lingua_ignota/diealthochdeutsc03steiuoft_djvu.txt` | https://archive.org/download/diealthochdeutsc03steiuoft/diealthochdeutsc03steiuoft_djvu.txt | OCR del Internet Archive (ejemplar de la Universidad de Toronto) de E. Steinmeyer y E. Sievers, *Die althochdeutschen Glossen*, vol. III; las *Glossae Hildegardis* empiezan en la línea «GLOSSAE HILDEGARDIS»; obra del siglo XIX, de dominio público | 2.365.378 | `cc0556912c39a8be483d8c48a8a9c25397b6e8dcfb684b8f02f151b7130b4e08` |
| `raw/chino/pg23839.txt` | https://www.gutenberg.org/ebooks/23839.txt.utf-8 | *Lunyu* (論語), Project Gutenberg n.º 23839 (dominio público en EE. UU.; licencia de Project Gutenberg en el propio archivo) | 88.528 | `dd2385d1e6bc3a5cde6d4d5efdf16d1bab0bff40a0209a7dc9c4909b80bf3035` |
| `raw/pypinyin/pypinyin-0.56.0-py2.py3-none-any.whl` | https://files.pythonhosted.org/packages/56/b3/22faa9366922669d356cb01edf1daae4d7bc8cdbe9738c4e3c8d6eb6bc03/pypinyin-0.56.0-py2.py3-none-any.whl | Biblioteca pypinyin 0.56.0 (mozillazg), licencia MIT (`METADATA`). La huella coincide con la que publica PyPI. Se descomprimió en `raw/pypinyin/extraido/` sin instalarla; antes de usarla se revisó que solo importa la biblioteca estándar y solo lee sus diccionarios JSON (sin red, procesos ni `eval`) | 855.311 | `6b7d286e06e362ad8a099112e0b53ab0159fb9e6239940f50b27b2873eba24fa` |

Derivados (`datos/derivados/`): `ars_notoria_voces.txt` (392 voces extraídas del OCR) y `lingua_ignota_palabras.txt`
(812 palabras del glosario), escritos por `analisis/prueba_lenguas_inventadas.py`.

## Añadidos el 2026-12-20 (prueba 49 y vídeos, a petición del usuario)

Descargados el 2026-12-20 a las 17:44 (hora de Madrid) con `curl`, del mismo servidor IIIF de la Universidad de Yale
que las imágenes de la prueba 23 (Beinecke MS 408, manifiesto `raw/beinecke/manifest_2002046.json`), en dos carpetas
nuevas. No se modifican. El manifiesto declara acceso «Public», proveedor «Yale University Library» y esta advertencia de
derechos: el uso de la imagen puede estar sujeto a la ley de copyright de EE. UU. o a otras condiciones, y quien la usa
responde de ello. En los vídeos se citan como «Beinecke MS 408, Yale University Library».

| Archivos | Origen | Contenido | Bytes en total | SHA-256 del inventario |
|---|---|---|---|---|
| `raw/beinecke/herbario_2000/f*.jpg` | `https://collections.library.yale.edu/iiif/2/<id>/full/2000,/0/default.jpg`, con los mismos ids de `herbario_500/inventario.tsv` | Las mismas 120 páginas del herbario, a 2000 px de ancho (prueba 49). Folio, URL, bytes y SHA-256 de cada imagen en `inventario.tsv` | 144.826.699 | `d5cbc196b6db42064872a823821ca03c24c67b7b32aaa223f3cbe26c488d30b0` |
| `raw/beinecke/secciones_2000/f*.jpg` | La misma URL con los ids del manifiesto para 1r, 67r, 70v (dos paneles), 71r, 75r, 78r, 88r, 103r y 116v | Diez páginas de otras secciones a 2000 px, para ilustrar los vídeos | 11.054.874 | `de1918fe2b05d88d018c9b66cd475d4ca0e0bcc1057ef1b6049d38f05c20b508` |

## Usados el 2026-12-20 sin descargas nuevas (pruebas 50 y 51)

Las pruebas 50 (`analisis/prueba_alternancia_iniciales.py`) y 51 (`analisis/prueba_sustitutos_comunes.py`; esta además
el occitano, el catalán de Muntaner, los Nibelungos y el veneciano de las pruebas anteriores) usan la transliteración ZL3b, los textos de César y Dante de la
prueba 17 y los parámetros de `resultados/prueba_busqueda_comprobacion.csv`; no descargan nada.

## Usados el 2026-12-20 sin descargas nuevas (pruebas 52 a 59)

Las pruebas 52 a 54 (`analisis/prueba_iniciales_robustez.py`) usan la transliteración ZL3b y, en la 52, las de
Takahashi (IT2a) y Glen Claston (GC2a) ya descargadas para la prueba 21 (`datos/raw/alternativas/`), además de los textos en líneas
de las lenguas de la prueba 39. La prueba 55 (`analisis/prueba_tabla_todas_lineas.py`) usa César y Dante para calibrar y
Boccaccio, Curial e Güelfa, Justinger y Chiampel, ya en el proyecto, para comprobar; su predicción quedó registrada en
`resultados/prueba_tabla_todas_prediccion.json`. Las pruebas 56 a 58 (`analisis/prueba_margen_vertical.py`) usan ZL3b,
sus campos de página, párrafo y cuadernillo, y las lenguas en líneas. La prueba 59
(`analisis/prueba_barajado_sin_autopareja.py`) vuelve a medir el Voynich, las lenguas y los modelos de las pruebas 50,
51 y 55. Ninguna descarga nada.

## Usados el 2026-12-20 sin descargas nuevas (pruebas 60 y 61)

La prueba 60 (`analisis/prueba_reglas_combinadas.py`) usa ZL3b, las tablas registradas en
`resultados/prueba_sustitutos_prediccion.json`, César y Dante para calibrar y Ackermann, el milanés antiguo, el hebreo
de Albo y el árabe de Ibn al-Baytar, ya en el proyecto, para comprobar; su predicción quedó registrada en
`resultados/prueba_reglas_combinadas_prediccion.json`. La prueba 61 (`analisis/prueba_origen_tabla.py`) usa solo ZL3b.
Ninguna descarga nada.

## Usados el 2026-12-20 sin descargas nuevas (pruebas 62 a 69)

Las pruebas 62 a 69 no descargan nada. La 62 usa las transcripciones de CREMMA ya en `raw/cremma/repo/` (prueba 29); la
63, los textos en verso ya derivados en `derivados/` (Dante, Nibelungos, Lommatzsch, Peire Raimon, Hafez, turco en
verso y gacelas de Atayi); la 65, `resultados/prueba_tinta_palabras_detalle.csv` de la prueba 49 (sin volver a leer
imágenes); la 66 y la 68, solo ZL3b; la 67, las tablas registradas en `resultados/prueba_sustitutos_prediccion.json`,
César, Dante, el occitano y los Nibelungos para calibrar, y el piamontés antiguo, el hebreo de Nissim de Gerona, el
árabe de Ibn Battuta y el turco de *Dede Korkut* para comprobar; su predicción quedó registrada en
`resultados/prueba_ajuste_reglas_prediccion.json`. La 69 usa las 26 lenguas de referencia ya en el proyecto.

## Usados el 2026-12-20 sin descargas nuevas (pruebas 70 y 71)

Las pruebas 70 (`analisis/prueba_tabla_escriba2.py`) y 71 (`analisis/prueba_signos_embudo.py`) usan solo ZL3b, con sus
campos de escriba, sección, lengua de Currier, página y párrafo. Ninguna descarga nada.

## Usados el 2026-12-21 sin descargas nuevas (pruebas 72 a 79)

Las pruebas 72 a 79 no descargan nada.
- 72 (`analisis/prueba_tabla_estrellas.py`), 74 (`prueba_lineas_q.py`), 75 (`prueba_segunda_linea.py`) y
  76 (`prueba_deriva_tabla.py`) usan solo ZL3b. La predicción de la 72 quedó sellada en
  `resultados/prueba_tabla_estrellas_prediccion.json` (commit local `8b294ad`).
- 73 (`prueba_final_anterior.py`) usa ZL3b y las transcripciones de CREMMA ya en `raw/cremma/repo/` (prueba 29).
- 77 (`prueba_diccionario_estricto_todas.py`, con `prueba_alpino_diccionario_estricto.py` y `prueba_aciertos_longitud.py`)
  usa los textos de entrenamiento y prueba del descifrado verboso ya en el proyecto (pruebas 2 y 8-15).
- 78 (`prueba_generador_completo.py`) usa ZL3b, el candidato 1 de `resultados/prueba_busqueda_comprobacion.csv` (prueba 36),
  la tabla T3 registrada en `resultados/prueba_ajuste_reglas_prediccion.json` (prueba 67), César, Dante, el piamontés
  antiguo, el hebreo de Nissim de Gerona, el árabe de Ibn Battuta y el turco de *Dede Korkut*.
- 79 (`prueba_plantas_finas.py`) usa ZL3b y las imágenes del herbario ya descargadas a 500 px (prueba 23,
  `raw/beinecke/herbario_500/`) y a 2000 px (prueba 49, `raw/beinecke/herbario_2000/`).

## Añadidos el 2026-12-21 (prueba 80, a petición del usuario)

Descargados el 2026-12-21 a partir de las 08:27 (hora de Madrid) con `curl`, del mismo servidor IIIF de la Universidad
de Yale que las imágenes de las pruebas 23 y 49 (Beinecke MS 408, manifiesto `raw/beinecke/manifest_2002046.json`), en
una carpeta nueva. No se modifican. Mismas condiciones del manifiesto que en la prueba 49: acceso «Public», proveedor
«Yale University Library»; el uso de la imagen puede estar sujeto a la ley de copyright de EE. UU. o a otras
condiciones, y quien la usa responde de ello. Cuatro imágenes (4r, 14r, 27v, 34v) fallaron en el primer intento por
un error pasajero del servidor y se bajaron de nuevo; todas abren como JPEG. Las imágenes no van a git.

| Archivos | Origen | Contenido | Bytes en total | SHA-256 del inventario |
|---|---|---|---|---|
| `raw/beinecke/herbario_full/f*.jpg` | `https://collections.library.yale.edu/iiif/2/<id>/full/full/0/default.jpg`, con los mismos ids de `herbario_500/inventario.tsv` | Las mismas 120 páginas del herbario a resolución completa, de 2601 a 3010 px de ancho (prueba 80). Folio, URL, bytes, ancho, alto y SHA-256 de cada imagen en `inventario.tsv` | 284.770.685 | `771135dca29bd84b59f188ca52240b4538b6e0a10c1cf936d13509904726c783` |

## Usados el 2026-12-21 sin descargas nuevas (prueba 81)

La prueba 81 (`analisis/prueba_cierre_grupos.py`) usa solo la transliteración ZL3b. La 80 usa además las imágenes a
500 px de la prueba 23 (para elegir las mismas páginas) y los rasgos de la prueba 79
(`resultados/prueba_plantas_finas_rasgos.csv`).

## Usados el 2026-12-21 sin descargas nuevas (prueba 82, propuesta de Astra_6.3)

La prueba 82 (`analisis/prueba_pliegos.py` y `prueba_pliegos_adicional.py`) usa las imágenes a resolución completa de la
prueba 80 (109 páginas de los cuadernillos A a G) y las cabeceras de ZL3b (cuadernillo `$Q`, pliego `$B` y mano `$H`). La
propuesta es el archivo local `Codex_contribution/2026-12-21_09-14_tres_experimentos.md`. Se consultaron en línea, sin
guardar copia, Layfield y Davis (2026, Digital Medievalist 19, doi 10.4000/16k0a) y `https://www.voynich.nu/illustr.html`.

## Consultado el 2026-12-21 sin guardar copia (recuento de la farmacia, propuesta de Astra_6.3)

`analisis/recuento_farmacia.py` lleva transcritos los números de fragmento, las filas y las correspondencias con el
herbario que dan R. Zandbergen en `https://www.voynich.nu/q15/index.html` y `https://www.voynich.nu/q19/index.html`
(numeración de Th. Petersen) y J. Stolfi en `https://www.ic.unicamp.br/~stolfi/voynich/Notes/091/report/report_091.html`.
Son datos sueltos con su atribución, no el texto de las páginas. Leídas dos veces por separado (q15 y q19), con el
mismo resultado. No se descargaron imágenes.

## Corrección del 2026-12-21 sin descargas nuevas (prueba 49)

`analisis/prueba_tinta_palabras_emparejada.py` usa solo `resultados/prueba_tinta_palabras_detalle.csv`, de la prueba 49, sin
volver a leer las fotos. El fallo lo señaló el archivo local `Codex_contribution/2026-12-21_09-07_revision_voynich.md`.

## Usados o consultados el 2026-12-21 sin descargas de datos (pruebas 83 y 84, y antecedentes)

La prueba 83 usa ZL3b, los textos ya guardados de Boccaccio, Curial e Güelfa, Justinger, Chiampel, Saadi y Sayf Sarayi, y las
bandas de la 78. La 84 usa ZL3b y, en el análisis añadido, IT2a y GC2a (`raw/alternativas/`). No descargan nada.

Para los antecedentes del enlace de iniciales se consultaron en línea `https://www.voynich.ninja/thread-4343.html` (leída
directamente) y, con una herramienta automática, los hilos 4342, 5644, 5864 y 6139 del mismo foro,
`https://github.com/alxbouchard/voynich-research/issues/32`, dos entradas de P. Feaster en griffonagedotcom.wordpress.com
(18-08-2021 y 20-09-2021), arXiv 2608.17096 y 2610.34499, y Layfield y Davis (doi 10.4000/16k0a). No se pudo leer
`https://www.academia.edu/180128705`. No se guarda copia en el proyecto.

## Usados el 2026-12-21 sin descargas (pruebas 85, 86 y 87)

La 85 usa ZL3b y los textos ya guardados de las pruebas del generador. La 86 usa los ya guardados de César, Dante, el occitano y los
Nibelungos (ajuste) y los de Hafez, el turco en verso, el *Quijote*, Manzoni, Fontane y Austen (comprobación), con las bandas de la
78. La 87 usa las fotos del herbario a resolución completa de Beinecke, descargadas para la prueba 80
(`raw/beinecke/herbario_full/`), y los rasgos de color de la 82. No descargan nada.

## Usados el 2026-12-21 sin descargas (pruebas 88 y 89)

La 88 usa ZL3b, los 26 textos reales ya guardados y, en el análisis añadido, IT2a y GC2a (`raw/alternativas/`). La 89 usa ZL3b y
los rasgos de color de la 87 (`resultados/prueba_color_pliegos_rasgos.csv`). No descargan nada.

## Usados el 2026-12-21 sin descargas (prueba 90)

La 90 usa ZL3b, 18 de los textos reales ya guardados (8 familias de lenguas) y, como comprobación, IT2a y GC2a
(`raw/alternativas/`). No descarga nada.

## Usados el 2026-12-22 sin descargas (prueba 91)

La 91 usa las imágenes del herbario ya guardadas (`raw/beinecke/herbario_full/` para separar la escritura del dibujo y
`raw/beinecke/herbario_2000/` para medir la tinta), ZL3b y los rasgos de pergamino y de verde de la 87. No descarga nada.

## Usados el 2026-12-22 sin descargas (prueba 92)

La 92 usa las imágenes del herbario a resolución completa ya guardadas (`raw/beinecke/herbario_full/`) y las cabeceras de ZL3b. No
descarga nada. Como antecedentes se consultaron, leídas por una herramienta automática y sin guardar copia,
`https://www.ic.unicamp.br/~stolfi/voynich/Notes/087/report/report_087.html` (J. Stolfi, calcos en los cambios de cuadernillo) y
`https://ciphermysteries.com/?p=272` (N. Pelling, leída solo en parte).

## Usados el 2026-12-22 sin descargas (prueba 93)

La 93 usa las imágenes del herbario a resolución completa ya guardadas (`raw/beinecke/herbario_full/`) y las cabeceras de ZL3b. No
descarga nada ni consulta fuentes externas.

## Usados el 2026-12-22 sin descargas (pruebas 94 a 96)

La 94 usa ZL3b con las hojas, pliegos y grupos de la prueba 84, y como controles cinco textos reales ya guardados
(`datos/derivados/`: Dante, Boccaccio, Muntaner, *Curial e Güelfa* y los Nibelungos). La 95 usa ZL3b (Currier A y B), ocho textos
reales ya guardados (César, Dante, Boccaccio, trovadores occitanos, Muntaner, *Curial e Güelfa*, Nibelungos y Albo) y la autocopia G4.
La 96 usa ZL3b, César y Descartes (`datos/referencia/`), Dante y Boccaccio (`datos/derivados/`), el libro 16 de Plinio del repositorio Naibbe ya
guardado para la prueba 28 (`datos/raw/naibbe/repo/input/examples/nathist_book16.txt`) y la autocopia G4. No descargan nada.

## Usados el 2026-12-22 sin descargas (pruebas 97 a 101)

La 97 y la 98 usan ZL3b, los ocho textos reales de la 95 y los generadores de las pruebas 5, 21 y 78. La 99 usa ZL3b, los trovadores occitanos,
Muntaner, *Curial e Güelfa*, los Nibelungos, Albo, Nissim de Gerona, César, Descartes, Dante, Boccaccio y el Plinio del repositorio Naibbe, todos
ya guardados. La 100 usa ZL3b, los cinco textos de control de la 94 y los rasgos de tinta de la 91
(`resultados/prueba_tinta_pliegos_rasgos.csv`). La 101 usa ZL3b y las correspondencias entre farmacia y herbario del recuento previo
(`resultados/recuento_farmacia_correspondencias.csv`; R. Zandbergen, Th. Petersen y J. Stolfi, voynich.nu). No descargan nada.

## Usados el 2026-12-22 sin descargas (prueba 102)

La 102 usa ZL3b (Currier B), los ocho textos reales de la 95, el escriba de la prueba 78 y, como letras que se barajan, los textos de las pruebas 78 y 83:
César, Dante, trovadores occitanos y Nibelungos para ajustar; Boccaccio, *Curial e Güelfa*, Justinger, Chiampel, Saadi y Sayf Sarayi para comprobar.
Todos estaban ya guardados. No descarga nada.

## Usados el 2026-12-22 sin descargar datos (prueba 103)

La 103 usa ZL3b, IT2a y GC2a (Currier A y B), los 26 textos reales, el escriba de la prueba 78 y los 38 textos de galimatías humano de Gaskell y Bowern (2022), que
ya estaban guardados. Para los antecedentes se consultó en línea, sin incorporarlo al proyecto, el artículo de Gaskell y Bowern
(https://ceur-ws.org/Vol-3313/paper4.pdf) y la parte abierta de un hilo de Voynich Ninja
(https://www.voynich.ninja/archive/index.php/thread-4910.html).

## Usados el 2026-12-22 sin descargas (pruebas 104 a 108)

La 104 y la 105 usan ZL3b (Currier A y B), el escriba de la prueba 78 y, como letras que se barajan, los textos de las pruebas 78 y 83: César, Dante, trovadores
occitanos y Nibelungos para ajustar; Boccaccio, *Curial e Güelfa*, Justinger, Chiampel, Saadi y Sayf Sarayi para comprobar. La 106 y la 107 usan ZL3b, IT2a y GC2a
(herbario A y, para la dirección hacia B, herbario B del escriba 2) y los 18 textos reales con los que la prueba 90 hacía sus libros. La 108 usa ZL3b: párrafos y
etiquetas. Todos estaban ya guardados. No descargan nada.

## Usados el 2026-12-22 sin descargas (pruebas 109 a 113)

La 109 usa ZL3b y catorce textos que conservan sus párrafos: César, Descartes, Plinio (libro 16, guardado con el repositorio de Naibbe), Quijote, Manzoni, Fontane, Austen, Ackermann, Boccaccio, Muntaner,
Curial, Albo, Nissim de Gerona e Ibn al-Baytar. La 110 y la 111 usan ZL3b, los escribas de las pruebas 78 y 105 con sus textos, y los 26 textos reales de la prueba 3 y siguientes. La 112 usa los siete textos en
verso y los manuscritos de CREMMA de las pruebas 62 y 63, y doce textos en prosa. La 113 usa el orden de los pliegos de la 107 y la tinta medida en la 91 sobre fotos ya guardadas. No descargan nada.

## Usados el 2026-12-24 sin descargas de datos (pruebas 139 a 143)

Las cinco usan ZL3b (los tres bloques de una sola mano: estrellas, herbario A y balneológica) y textos ya guardados. Los controles de la 139, que reutilizan la 140, la 141 y la 143, son: César, el Quijote, Manzoni y Muntaner para calibrar;
Descartes, Plinio, Fontane, Austen y Boccaccio para comprobar; otras seis lenguas ya guardadas (el *Ackermann* en alemán temprano, los trovadores occitanos, Albo en hebreo, Ibn Battuta en árabe, el Dede Korkut en turco anatolio y Saadi en persa); los manuscritos latinos con sus líneas; el galimatías de los voluntarios de Gaskell y Bowern; y los escribas sin mensaje de
las pruebas 78, 105, 110 y 131, generados con su código. La 142 usa además los modelos de lengua de la prueba 135 (César, Plinio y Dante). La imagen de la tanda (`docs/img/pruebas/139_143_orden_f103r.jpg`) es un recorte de f103r
(`raw/beinecke/secciones_2000/`) con marcas puestas a mano. No se ha descargado nada.

## Usados el 2026-12-24 sin descargas de datos (pruebas 134 a 138)

La 134 usa solo ZL3b. La 135 usa César, Plinio y Dante para los modelos de lengua, Descartes y Boccaccio como controles, los escribas de las pruebas 110 y 131, y ZL3b. La 136 usa César, el Quijote, Manzoni y Muntaner para ajustar, y
Descartes, Plinio, Fontane, Austen y Boccaccio para comprobar. La 137 usa ZL3b y los textos del escriba de la 131. La 138 usa ZL3b y las palabras medidas en la prueba 127 sobre las fotos del herbario a resolución completa
(`raw/beinecke/herbario_full/`). La imagen de la tanda (`docs/img/pruebas/129_138_sh_f39r.jpg`) es un recorte de f39r (`herbario_2000/`) con marcas puestas a mano.

## Usados el 2026-12-24 sin descargas de datos (pruebas 129 a 133)

La 129 usa ZL3b y, para comparar, nueve textos con párrafos de la 109 y los escribas de las pruebas 78 y 110. La 130 usa César, el Quijote, Manzoni y Muntaner para ajustar, y Descartes, Plinio, Fontane, Austen y Boccaccio para comprobar.
La 131 usa los textos del escriba de la 110. La 132 usa César, Plinio y las palabras sin abreviar de los manuscritos de CREMMA para el modelo, y Descartes como control. La 133 usa los rasgos ya medidos en fotos del herbario en las pruebas
79, 80 y 87, y el orden de la 107.

## Usados el 2026-12-23 sin descargas de datos (pruebas 124 a 128)

La 124 usa ZL3b y el escriba de la prueba 110 con sus textos. La 125 usa César, el Quijote, Manzoni y Muntaner para ajustar, y Descartes, Plinio, Fontane, Austen y Boccaccio para comprobar. La 126 usa solo ZL3b. La 127 usa ZL3b y
las fotos del herbario a resolución completa ya descargadas para la prueba 80 (`raw/beinecke/herbario_full/`). La 128 usa los modelos y textos de la prueba 99 (en hebreo, italiano y latín) y, para el latín por sílabas, los
manuscritos de CREMMA. La imagen de la tanda (`docs/img/pruebas/124_128_bordes_f10r.jpg`) es un recorte de f10r (`herbario_full/`) con marcas puestas a mano.

## Usados el 2026-12-23 sin descargas de datos (pruebas 114 a 123)

La 114 y la 120 usan ZL3b y los escribas de las pruebas 78, 105 y 110 con sus textos; la 120, además, los 26 textos reales. La 115 usa nueve de los catorce textos con párrafos de la 109 (César, Descartes, Plinio, Quijote,
Manzoni, Fontane, Austen, Boccaccio y Muntaner) y las tablas de Naibbe. La 116, la 119, la 122 y la 123 usan ZL3b; la 122 lee en ella los espacios dudosos (coma) y, para comparar, los 26 textos reales. La 117 usa las voces del
*Ars notoria* y la *Lingua ignota* (derivados de las pruebas 44 y 45), Ibn al-Baytar, Plinio y los manuscritos médicos de CREMMA (Egerton 821, H318, CLM 13027, Latin 16195 y Philadelphia 10a 135). La 118 usa los rasgos de
las fotos medidos en la 91 y el orden de la 107. La 121 usa ZL3b, siete textos en verso, CREMMA, doce textos en prosa y los tres escribas.

Se leyeron, sin guardarlos en el proyecto ni usar sus datos: Stafford, Feaster y Zattera (2022, CEUR Vol-3313, artículos 13, 12 y 10), Montemurro y Zanette (2013, PLOS ONE), Rozanova y Temerev (2026, arXiv 2608.17096) y las
entradas de Cipher Mysteries sobre las claves de Neal (2020 y 2026).

Las imágenes de `docs/img/pruebas/` (README e informe) son recortes de fotos ya guardadas de Beinecke MS 408: f75r, f71r, f88r y f103r (`raw/beinecke/secciones_2000/`) y f22r, f23r, f33r, f40v, f44v y f57r
(`raw/beinecke/herbario_2000/`), con marcas añadidas a mano por `analisis/imagenes_readme.py`. La portada de la introducción (`docs/img/intro_secciones.jpg`) usa además f2r (`herbario_2000/`) y f78r (`secciones_2000/`), sin marcas. Rige la misma advertencia de derechos de Yale. No descargan nada.
