# Manuscrito Voynich: copia local y primer intento de lectura

> **El informe principal está ahora en HTML**, en español e inglés:
> [informes/informe_voynich_es.html](informes/informe_voynich_es.html) ·
> [informes/informe_voynich_en.html](informes/informe_voynich_en.html). Se regeneran con
> `python3 -I analisis/generar_informes.py .` tras cada prueba.

Fechas: 2026-12-09 a 2026-12-21 · Script: [analisis/voynich_analisis.py](analisis/voynich_analisis.py) · Datos y procedencia: [datos/PROCEDENCIA.md](datos/PROCEDENCIA.md)

## Conclusión

**No he podido traducir el manuscrito, y ninguna traducción publicada hasta hoy cuenta con aceptación general.**
Lo que sí está hecho y comprobado:

1. **Copia local completa del texto** (no solo una parte): la transliteración Landini-Zandbergen v3b
   (voynich.nu, 13/05/2025), con 227 cabeceras de página y 5.385 líneas. De las imágenes se han descargado las de 120 páginas del herbario, a 500 px (prueba 23) y a 2000 px (prueba 49), y diez páginas de otras secciones a 2000 px para los vídeos.
2. **Un fragmento legible** de los folios 1r-3v en [datos/derivados/fragmento_f1r_f3v.txt](datos/derivados/fragmento_f1r_f3v.txt)
   y el corpus limpio, línea a línea, en [datos/derivados/voynich_eva_limpio.tsv](datos/derivados/voynich_eva_limpio.tsv).
3. **Dos experimentos de descifrado con control**, ambos negativos. El primero, la sustitución simple: el mismo programa que descifra sin ayuda un texto latino o español
   cifrado por sustitución (99,8 % y 100 % de palabras exactas) no produce latín ni español con el Voynich.
   El manuscrito no es una sustitución letra a letra de ninguna de esas dos lenguas. El segundo, el cifrado
   verboso con homófonos, probado en latín, español, italiano y alemán: el Voynich no da más palabras reales que
   un texto falso hecho al azar (ver más abajo).
4. **Una prueba de texto sin significado**, no concluyente pero la que mejor encaja. Las palabras parecidas se
   agrupan como en un proceso de copia. La prueba 3 concluyó que el orden de las palabras no lleva información;
   la prueba 17 corrigió esa medida: el orden es débil, no nulo (ver punto 18).
5. **Una prueba de código silábico**, con resultado muy improbable. Puede imitar la falta de orden, pero no las
   repeticiones seguidas del Voynich, y el código de palabras completas queda descartado.
6. **Una autocopia mejorada**, que tampoco reproduce el Voynich: si gana vocabulario, pierde la agrupación de
   palabras parecidas, y nunca genera el efecto de principio de línea.
7. **Etiquetas y dibujos**, con relación débil: las etiquetas no aparecen en el texto de su página más que en otra
   y las del zodíaco son variantes unas de otras; solo la primera palabra de cada página del herbario parece un
   encabezado (única en el 55 % de los casos).
8. **Cifrados de la época**, casi todos descartados; solo un nomenclátor con palabras nulas copiadas se acerca,
   sin llegar a encajar.
9. **Alemán medieval** (hacia 1200 y hacia 1400), sin indicios: se parece en la forma, pero conserva el orden de la
   lengua y su descifrado no produce texto legible.
10. **Occitano e italiano antiguo** (trovadores h. 1100-1290, Dante, Boccaccio), sin indicios: el mismo patrón que el
    alemán medieval; descifrar con modelos de estas lenguas solo da palabras cortas sueltas.
11. **Hebreo medieval** (Albo, 1425; Nissim de Gerona, s. XIV), sin indicios: agrupa palabras parecidas como el
    Voynich, pero por sus prefijos de una letra; conserva el orden y su descifrado es ilegible.
12. **Árabe medieval** (Ibn al-Baytar, h. 1240; Ibn Battuta, 1355), sin indicios: agrupa palabras parecidas por sus
    prefijos y palabras cortas, pero en mucha menor cantidad que el Voynich, y conserva el orden. El descifrado da el
    mayor exceso sobre el Voynich falso, pero un texto sin significado que repite como el Voynich saca casi lo mismo.
13. **Catalán medieval** (Muntaner, 1325-1328; *Curial e Güelfa*, h. 1435-1462), sin indicios: se comporta como las
    demás lenguas europeas (conserva el orden, no agrupa ni repite palabras) y su descifrado es ilegible.
14. **Veneciano y milanés antiguos** (sermones venecianos de h. 1300; Bonvesin da la Riva, h. 1270-1300), sin
    indicios: el mismo patrón que las demás lenguas europeas; un texto sin significado que repite como el Voynich
    saca más en el descifrado que el propio Voynich.
15. **Arco alpino** (sermones subalpinos en piamontés, h. 1200; Justinger, Berna, 1420; Chiampel, romanche, 1562),
    sin indicios: el mismo patrón que las demás lenguas europeas. Con el alemánico, el Voynich B superó por primera
    vez a la autocopia sin significado, pero el exceso desaparece al quitar del diccionario los restos de OCR.
16. **Turco anatolio antiguo** (*Libro de Dede Korkut*, s. XV; Ahmedî, h. 1390; Süleyman Çelebi, 1409), sin
    indicios: es la lengua que más se acerca al Voynich en repeticiones y agrupación de palabras parecidas (por la
    épica y los sufijos), pero conserva el orden y la entropía de lengua. En el descifrado, el Voynich supera por
    primera vez a la autocopia sin significado en todas las semillas, pero solo con cadenas de tres letras.
17. **Voynich barajado** (control con las mismas palabras en orden aleatorio): el orden no aporta nada. Con el
    modelo turco, el Voynich barajado acierta lo mismo que el real; el exceso de la prueba 15 viene de la forma de
    las palabras, y ningún descifrado forma pares de palabras turcas seguidas.
18. **Orden por escriba y sección** (prueba 17): orden débil, no nulo. La medida de la prueba 3 la anulaba la
    última palabra de cada línea. Corregida, el Voynich tiene 0,06-0,14 bits de orden, en el extremo bajo de las
    lenguas (0,09-0,54) y muy por encima de la autocopia sin significado (0,01). Esa dependencia está sobre todo en
    las letras de contacto entre palabras, más que en ninguna lengua. Los cinco escribas comparten el perfil.
19. **Copiadora con reglas de línea** (prueba 18): reproduce el efecto de línea, pero no el orden, salvo cuando
    degenera y repite palabras 76-94 veces por mil.
20. **Clave en páginas apartadas** (prueba 19), sin indicios: la clave del Voynich se mantiene en la mitad apartada,
    pero igual que la de los textos sin significado; solo el control acierta palabras de 5+ letras.
21. **Voynich barajado con árabe, alemánico y catalán** (prueba 20): el orden no aporta nada, como con el turco.
22. **Otras transliteraciones** (prueba 21): la huella se mantiene con las de Takahashi y Claston (v101).
23. **Persa y chagatai** (prueba 22; Saadi, 1258; Hafez, h. 1340-1390; Sayf Sarayi, 1391), sin indicios: se
    comportan como lenguas. El persa es la lengua con menos orden y en eso se solapa con el Voynich, pero no en
    lo demás; en el descifrado, el Voynich no supera a la autocopia sin significado con el persa.
24. **Dibujos del herbario** (prueba 23), sin relación detectable: con las imágenes de la Beinecke, las páginas con
    plantas parecidas no comparten más vocabulario una vez descontados el cuadernillo y la lengua.
25. **Generador al estilo de Bouchard** (prueba 24): imita el orden copiando tramos de dos o tres palabras, pero
    repite parejas de palabras en la página tres veces más que el Voynich, y palabras seguidas cuatro veces más.
    Ningún generador probado reproduce todo a la vez.
26. **Espacios falsos** (prueba 25): explican el reparto entre orden y letras de contacto del Voynich, pero no su
    entropía, sus repeticiones ni su efecto de línea.
27. **Generador combinado** (prueba 26): no hay un punto que encaje; el orden solo sale de copiar parejas exactas, y
    entonces se repiten demasiadas.
28. **La línea como unidad** (prueba 27): dentro de la línea, el Voynich tiene la dependencia entre palabras vecinas
    más fuerte de todos los textos; entre una línea y la siguiente, ninguna. En las lenguas, la dependencia cruza.
29. **Cifrado Naibbe** (prueba 28; Greshko, 2025): reproduce la forma de las palabras, no su secuencia.
30. **Latín medieval con abreviaturas** (prueba 29; 18 manuscritos con sus líneas reales), sin indicios: abreviar no
    acerca el latín al Voynich, pero las líneas reales explican parte del efecto de línea.
31. **Zodíaco** (prueba 30): 27-30 figuras por signo, como días de un mes, pero sus etiquetas no forman un calendario
    numerado.
32. **Clave reiniciada en cada línea** (prueba 31): el Naibbe con una autoclave que vuelve a empezar en cada línea da a
    la vez la forma de las palabras, las letras de contacto y su corte en el salto de línea, pero no las repeticiones,
    la agrupación, el final de línea ni el orden débil del Voynich.
33. **Autoclave con nulas copiadas** (prueba 32): con un 40 % de nulas copiadas de lo ya escrito, la entropía, las
    repeticiones, el orden y el corte de las letras entre líneas quedan a la vez cerca del Voynich; pero el contacto se
    diluye, no hay agrupación de palabras parecidas ni final de línea marcado.
34. **Gestos del escriba y ajuste conjunto** (pruebas 33, 34 y 36): abreviar al final de línea, nulas que obedecen a la
    autoclave y copia de lo inmediato arreglan cada uno su rasgo; con los parámetros ajustados, el escriba deja 9 de 12
    rasgos dentro de las bandas del Voynich en textos que el ajuste no vio, pero con ocho parámetros libres. Un texto
    llano de entradas cortas e independientes quita el cruce de palabras entre líneas.
35. **Galimatías humano** (prueba 35): el texto sin sentido escrito por voluntarios no tiene efecto de línea ni letras de
    contacto, y su entropía es la de una lengua.
36. **A y B** (prueba 37): difieren en la ortografía interna de las palabras más de lo que cambia este cifrado con otra
    clave o con otra lengua.
37. **Otras estructuras descartadas** (pruebas 38, 40, 41 y 42): una palabra del texto por línea, registros de tabla con
    campos fijos, un nomenclátor de códigos y tablas de números no reproducen el texto.
38. **Iniciales de línea enlazadas** (prueba 39; descrito antes por tavie en 2024, ver «Antecedentes»): el primer signo de
    cada línea depende del de la línea anterior, algo que no pasa en ninguna lengua medida; no llega a dos líneas y es más débil que un acróstico: parece
    una regla de alternancia del escriba. La tinta, a 500 px, no muestra recargas de pluma al empezar la línea (prueba 43).
39. **Lenguas inventadas y chino** (pruebas 44-46): las voces mágicas del *Ars notoria* y la *Lingua ignota* de
    Hildegarda tienen la entropía de una lengua y pocas palabras parecidas entre sí (la segunda solo coincide en lo
    repetidos que son sus finales); el chino clásico en pinyin, una sílaba por palabra, iguala la entropía y las
    repeticiones, pero tiene un vocabulario de cuatro a cinco veces menor, mucho orden entre palabras y ningún efecto
    de línea.
40. **El escriba a examen** (pruebas 47-49): el enlace de las iniciales de línea lo comparten tres escribas en cuatro
    secciones, siempre evitando repetir la inicial. El escriba ajustado de la prueba 36 se parece a cada sección casi
    tanto como las secciones entre sí, pero enlaza las iniciales repitiéndolas, al revés que el Voynich. La tinta, a
    2000 px, no demuestra que la pluma se recargara al empezar línea (veredicto corregido el 2026-12-21).
41. **Alternancia de iniciales** (prueba 50): el enlace del Voynich combina evitar repetir la inicial con parejas
    preferidas. Evitar la repetición no basta; cambiar la letra repetida por un sustituto fijo reproduce las dos partes y
    mantiene 9 de 12 rasgos, con un enlace algo más fuerte que el del manuscrito (regla pensada a posteriori).
42. **Sustitutos comunes** (prueba 51): los cinco escribas prefieren las mismas parejas de iniciales (r medio 0,44,
    z 6,6), también entre Currier A y B; una tabla del escriba 1 predice a los escribas 2 y 3 en una comprobación
    registrada de antemano, pero la preferencia afecta a todas las líneas, no solo a las que repetirían.
43. **La regla del margen izquierdo** (pruebas 52-58): el enlace se mantiene con las transliteraciones de Takahashi y
    Claston y frente a controles de lugar, longitud y maqueta; está solo en el primer signo de la línea (ni la palabra,
    ni la última letra, ni otras posiciones: no hay rejilla ni rima); la columna de iniciales no tiene más estructura que
    sus parejas ni lleva un contador. Una tabla común en todas las líneas da la fuerza, pero pierde la evitación.
44. **Corrección del barajado** (prueba 59): el barajado usado desde la prueba 39 podía emparejar una línea consigo
    misma. Corregido, el enlace del Voynich crece (A: 0,136 → 0,165 bits), su evitación de la misma inicial baja (de −14
    a −8 puntos en A) pero sigue, y la de las lenguas desaparece (de −3,4 a +0,3). Las conclusiones no cambian.
45. **Las dos reglas juntas** (prueba 60, predicción registrada): cambiar la inicial con la tabla común en una de cada
    diez líneas y además evitar repetirla deja a la vez el enlace y la evitación en el rango del Voynich en textos nuevos
    (T2); el resto sin parejas iguales se pasa por poco y la predicción no se cumple entera.
46. **Origen de la tabla** (prueba 61): la tabla de iniciales del margen no se parece a la de palabras seguidas, letras
    de contacto ni letras dentro de la palabra (r ≤ 0,21), pero sí la de A a la de B (r 0,59): es una regla aparte.
47. **Nadie más lo hace** (pruebas 62 y 63): en líneas reales de manuscritos latinos (CREMMA) no hay enlace de iniciales
    (0,008 bits, z 1,2) ni evitación; en siete textos en verso con sus versos reales, de 0,004 a 0,036 bits, de dos a
    cuarenta veces menos que el Voynich, aunque la misma medida ve la rima donde la hay.
48. **La regla vive dentro del párrafo** (pruebas 64 y 66): la cadena se corta al cambiar de párrafo (z 0,3 y 0,9, con
    potencia del 85-100 %) y no aparece entre etiquetas ni radios de los diagramas.
49. **Sin pasada aparte** (prueba 65): en la tinta, la primera palabra va con su línea (r 0,27 con la segunda), no con
    la primera de la línea de arriba (r 0,05).
50. **Ajuste fino** (prueba 67, predicción registrada): calibrando con cuatro textos, la regla combinada cumple en
    cuatro textos nuevos P1, P2, P3 y P5; falla por poco P4 (preferencias de los escribas 2 y 3, z de 1,3 a 2,7).
51. **Ni forma ni alfabeto** (prueba 68): la tabla no evita signos parecidos (solo un indicio en A, p 0,017) ni sigue un
    orden cíclico; sus sucesores preferidos se repiten mucho (q, o, d), sobre todo por frecuencia (prueba 71).
52. **La columna no es un mensaje** (prueba 69): descifrada por sustitución con trigramas de 26 lenguas, no encaja
    mejor que columnas falsas con las mismas parejas (z ≤ 1,9); el control con mensaje se reconoce en 25 de 26.
53. **Una sola tabla** (prueba 70): el escriba 2 en el herbario B no tiene otra tabla; su correlación con tres de los
    otros cuatro grupos es la de repartos al azar de las mismas páginas (p ≥ 0,14; con las estrellas, 0,034, como todas
    las comparaciones con las estrellas, sin resistir diez comparaciones) y ningún grupo se separa del resto (p ≥ 0,058).
    Con la tabla del escriba 1 da r 0,48 (z 2,5), lo mismo
    que submuestras de su tamaño, que solo pasan de z 2 en el 63 % de los casos. El fallo de P4 es falta de muestra.
54. **q, o y d no son una clase** (prueba 71): concentran preferencias sobre todo por ser las iniciales más
    frecuentes; como clase recogen el 7-9 % del enlace y no hay alternancia. La pieza mayor es «¿empieza la línea
    siguiente por q?» (34-45 % del enlace).
55. **Ni tabla del escriba 3 ni contacto** (pruebas 72 y 73): con la predicción sellada, la comprobación del escriba 3 quedó
    declarada no informativa (potencia 0,28); su texto fuera de las estrellas sigue la tabla del resto, no la de las
    estrellas. La inicial no depende del final de la línea de arriba (en latín, sí): es una regla de margen. En Currier B,
    la línea que cierra párrafo acaba más en «y» y menos en «m» (repetición de una observación de A. Bouchard).
56. **Restos explicados** (pruebas 74-76): las líneas con q son una inicial, no un tipo de línea; la preferencia de la
    segunda línea viene de la línea de arriba y la de la longitud, de la primera palabra; la tabla solo deriva despacio en
    el herbario A.
57. **Diccionario estricto en las quince lenguas** (prueba 77): el Voynich queda al nivel de los textos sin significado
    salvo por cadenas cortas y unas pocas palabras largas repetidas que cambian de una semilla a otra.
58. **Generador completo** (prueba 78): el escriba de la prueba 36 con la regla del margen de la 67 deja 14,5 de 19 rasgos
    dentro de las bandas del Voynich (sin la regla, 11,7); sigue sin reproducir el efecto de principio de línea.
59. **Forma de las plantas** (prueba 79): con 15 rasgos de forma a 2000 px, el texto tampoco se parece más entre páginas
    con plantas parecidas una vez controlados lengua, escriba y cuadernillo.
60. **Ni con el detalle de las plantas** (prueba 80, predicción registrada): con las imágenes a resolución completa y
    rasgos de tinta, borde, nervios y textura, el texto no se parece más entre páginas con dibujos parecidos (p ≥ 0,19
    con Bonferroni); se cumple la predicción. Los rasgos de la prueba 79 apenas cambian con la resolución.
61. **El cierre de párrafo es de las estrellas** (prueba 81): el cambio del último signo al cerrar párrafo (más «y»,
    menos «m») solo resiste la corrección en las estrellas del escriba 3 (z 5,3); en el resto de B va en la misma
    dirección sin significación y en el herbario A no aparece. No hay pruebas de que sea un hábito compartido.
    Matizado por la prueba 108: la palabra de cierre es distinta de las de en medio de línea en todo el libro.
62. **Los pliegos, por sus dibujos** (prueba 82, propuesta de Astra_6.3, predicción registrada): el contorno de las plantas
    se parece algo más dentro del pliego (p 0,027, contra la predicción), pero no resiste sin los pliegos centrales
    (p 0,082) y depende de uno solo: indicio sin confirmar. El color, medida secundaria, es más estable (p 0,006) y
    apunta a tandas de pintura por pliego.
63. **Un signo delante no basta** (prueba 83, predicción registrada): marcar la primera palabra de cada línea arregla el
    principio de línea del generador (12 de 12), pero crea demasiadas palabras nuevas y baja de 14,8 a 13,4 rasgos de 19. En
    el Voynich, la primera palabra sin su primer signo suele ser una palabra corriente (82 % frente a 63 % entera).
64. **El texto cambia por pliegos** (prueba 84, predicción registrada): dentro del mismo cuadernillo, escriba y lengua, las dos
    hojas de un pliego se parecen más que dos cualesquiera (z 6,7), también con otras transliteraciones. Las hojas seguidas
    de distinto pliego, no con claridad (p 0,028; umbral 0,025). Confirma con controles a Layfield y Davis (2026).

65. **Pliegos sueltos, no cuadernillos** (prueba 85, predicción registrada): entre 8.640 libros simulados, los 100 más parecidos al
    Voynich se escribieron en pliegos sueltos. El encaje es justo (percentil 94) y no se distingue el orden original.
66. **Elegir y añadir** (prueba 86, predicción registrada): elegir una palabra corriente en unas líneas y añadir un signo en otras
    mejora el gesto de la prueba 83 (14,75 rasgos de 19 frente a 14,00), pero no basta frente a no hacer nada (14,33).
67. **El verde va por pliegos** (prueba 87, predicción registrada): el tono del verde, separado del pergamino, se parece más dentro
    del pliego (p 0,0055) y resiste todas las condiciones. Son las mismas páginas de la prueba 82, no datos nuevos.

68. **La forma, más que el vocabulario** (prueba 88, predicción registrada): lo que une las dos hojas de un pliego es cómo son las
    palabras (forma 1,00), no unas palabras propias (0,17). Una sola obra real casi nunca lo reproduce (1 %); una mezcla de
    dialectos, sí (hasta el 55 %). No demuestra que falte significado.
69. **Texto y pintura, sin vínculo a la vista** (prueba 89, predicción registrada): los pliegos de texto parecido no tienen verdes más
    parecidos (p 0,14). Solo descarta un vínculo fuerte.

70. **No cambia poco a poco** (prueba 90, predicción registrada, falla): en el herbario A, los pliegos cercanos no se escriben de forma más
    parecida que los lejanos (p 0,65 en los cuadernillos A a G, donde un cambio gradual se vería el 92 % de las veces). Si son pocas
    costumbres que se repiten queda sin decidir: la regla dio un sí por tres milésimas que no resiste otras semillas.

71. **La tinta va por pliegos** (prueba 91, predicción registrada): las dos hojas de un pliego se parecen en la tinta más que otras del mismo
    cuadernillo (p 0,0016), tanto como el recto y el verso de una hoja; las páginas enfrentadas en el libro, no. Con el texto (88) y el
    verde (87), es la tercera medida que apunta a un trabajo pliego a pliego. El vínculo entre tinta y texto queda sin resolver (p 0,0535).

72. **Los calcos son del orden actual** (prueba 92, propuesta de Astra_6.3, predicción registrada): la pintura dejó marca en la página que hoy
    tiene enfrente (nota 2,02), pero no entre las dos caras interiores de los pliegos no centrales (0,02; p 0,15), que se tocarían si
    hubieran pasado tiempo sueltos y doblados tras pintarse. No descarta que se escribieran sueltos.

73. **Las fotos no muestran si se pintó antes o después de escribir** (prueba 93, propuesta de Astra_6.3, piloto): hay solo 11 cruces limpios de
    trazo y pintura en 120 páginas y dos páginas donde la pintura parece tapar una letra. Sí se ve que la escritura esquiva la pintura (la sexta
    parte de los solapes esperados), pero eso no dice qué se hizo primero.

74. **No son unos pocos signos equivalentes** (prueba 94, predicción registrada): diez parejas de signos se eligen por costumbre de cada
    hoja, y siguen saliendo tras unir ocho, casi todas con ch. Un texto con unos pocos homófonos daría unos pocos y se detendría. Unirlas
    explica solo el 18 % del parecido de los pliegos: cada hoja tiene una costumbre que mueve muchos signos a la vez.

75. **Quitar el relleno copiado no saca una lengua** (prueba 95, predicción registrada): el filtro se lleva del 20 % al 27 % de las
    palabras y el orden que queda baja, no sube. El Voynich B sí tiene algo de orden de palabras más allá de las letras de contacto
    (0,078 bits, al nivel del latín de César); la mitad se va con las palabras casi copiadas.

76. **El Voynich no se rompe como un Naibbe** (prueba 96, predicción registrada): el ataque sin clave rompe un Naibbe latino y uno italiano
    (92 % y 94 % de palabras), pero con el Voynich no llega al umbral en ninguna lengua. El B encaja algo mejor en su orden que barajado
    (0,05 bits, frente a 0,30-0,60 en los controles), lo mismo que en la prueba 95.
77. **El orden de palabras del Voynich B no lo da ningún generador sin mensaje probado, pero por muy poco** (prueba 97, predicción
    registrada): 0,062 bits, frente a un techo de 0,062 y a 0,129 en una lengua típica. El escriba de la prueba 78 llega en el 4 % de sus
    textos. No demuestra que haya una lengua.
78. **Ese orden está en la propia sucesión de palabras** (prueba 98, predicción registrada): queda el 88 % al respetar la página y el 93 % al
    respetar también el sitio en la línea, y está en todas las secciones del B.
79. **Tampoco encaja con occitano, catalán ni alemán medio escritos por piezas** (prueba 99, predicción registrada): los controles se
    recuperan (90-94 % de palabras) y el Voynich queda lejos del umbral. El hebreo y las piezas de una sílaba quedan sin comprobar, porque el
    método no recupera sus controles.
80. **La costumbre de cada hoja son varias independientes** (prueba 100, predicción registrada, fallida en parte): saber qué signo de una
    pareja prefiere una hoja no dice nada de las otras. Su relación con la tinta (p 0,0045) desaparece al descontar los signos de la
    página (p 0,30) y queda sin resolver.
81. **Las etiquetas de la farmacia no son los nombres con que empieza el herbario** (prueba 101, predicción registrada): no coinciden ni en
    las 31 plantas emparejadas, ni en el conjunto del herbario, ni en su propia página. Se habría visto si fueran el 20-30 %.
82. **Un escriba sin mensaje puede dar tanto orden como el Voynich B** (prueba 102, predicción registrada): basta con que, según cómo acaba
    una palabra, repita otra que ya siguió a esa terminación. La cantidad de orden deja de apuntar a una lengua. Queda sin explicar que las
    palabras largas vayan con largas (+0,08), al revés que en seis de las ocho lenguas medidas.
83. **En todo el Voynich, una palabra larga atrae a otra larga justo al lado** (prueba 103, predicción registrada): el signo ya estaba publicado;
    lo nuevo es que no viene de la página ni de la línea, sino de la palabra vecina. El tamaño (+0,11 en el B) es más del triple que en cualquiera de
    los 26 textos reales. La mitad va con las letras que se tocan.
84. **Las causas sencillas no bastan para que largas vayan con largas** (prueba 104, predicción registrada): letras de contacto y espacios de más, juntos, dan una
    cuarta parte del efecto del Voynich B. Un texto sin mensaje sí lo alcanza si quien escribe prefiere palabras de largo parecido: el rasgo no distingue
    una lengua de un texto sin significado.
85. **Un escriba sin mensaje afinado a la lista de rasgos no se parece más al Voynich en lo que no se le enseñó** (prueba 105, predicción registrada): acierta 21,5 de los 24
    rasgos que se afinan, pero 3,8 de 8 reservados, casi como sin afinar (3,5). El fallo mayor: en el Voynich dos de cada tres palabras distintas salen
    una sola vez; en el generador, menos de la mitad.
86. **Con la forma de las palabras no se puede decidir si el herbario A usa pocas costumbres** (prueba 106, predicción registrada): dos medidas distintas llegan al mismo
    tope de aciertos con 23 pliegos.
87. **El orden en que se escribieron los pliegos no se puede demostrar solo con el texto** (prueba 107, predicción registrada): si lo hubo, el método lo recuperaría
    bastante bien, pero no puede probar que lo hubiera. Tampoco se ve que el herbario A vaya acercándose al B.
88. **La última palabra de cada párrafo es distinta en todo el libro** (prueba 108; fallan las tres predicciones): más rara y con otro principio y otro final que las de en medio
    de línea. No es propio de las estrellas, así que no apunta a una lista de entradas. La «y» de más de la prueba 81 es la frecuencia normal de en medio de la línea.
89. **En una lengua los párrafos también acaban en palabras más largas y casi siempre más raras** (prueba 109, predicción registrada; se cumplen dos de cuatro, y las otras fallan por muy poco):
    el Voynich lo hace y los generadores sin mensaje probados no. Es un indicio a favor de una lengua, no una prueba.
90. **Tener tantas palabras de un solo uso no es señal de un mensaje** (prueba 110, predicción registrada): un escriba sin mensaje las da si copia lo que le es familiar, lo retoca y junta mitades. Ese
    escriba sigue lejos del Voynich en el conjunto de los rasgos.
91. **Casi la mitad de las palabras de un solo uso son variantes de palabras comunes** (prueba 111, predicción registrada): ningún texto real se acerca. Encaja con copiar retocando y también con cifrar con una
    tabla.
92. **El verso y los manuscritos con sus líneas tampoco juntan palabras largas con largas** (prueba 112, predicción registrada).
93. **La tinta cambia a lo largo del orden de los pliegos que sale de las palabras** (prueba 113; la predicción falla): es la primera pista ajena al texto que acompaña a ese orden. No demuestra que sea el
    de escritura.
94. **Acabar los párrafos en palabras raras y largas no es, por sí solo, un indicio de lengua** (prueba 114, predicción registrada): un escriba sin mensaje lo consigue juntando dos palabras en uno de cada cinco
    cierres. No reproduce el cierre entero.
95. **Si el Voynich está cifrado, el cifrado respeta las palabras** (prueba 115; se cumplen dos predicciones de tres): los que lo hacen conservan los finales de párrafo de nueve textos reales, y el Naibbe, que las
    parte, pierde la rareza en todos y el largo en ocho.
96. **Las palabras hechas de dos comunes no siguen una regla propia** (prueba 116; fallan dos predicciones de tres): sus trozos son los que daría el azar, y casi todo su sitio se explica por las letras.
97. **Las voces mágicas del *Ars notoria* juntan palabras largas con largas como el Voynich** (prueba 117; falla la predicción): es el primer texto real medido que lo hace, y no tiene sentido. Son 392 palabras; hay que
    repetirlo con otras.
98. **El trazo no confirma el orden de los pliegos que acompaña a la tinta** (prueba 118, predicción registrada).
99. **La «p» y la «f» no son otras letras disfrazadas en el Voynich B; en el A, la «p» ocupa en la primera línea el sitio de la «k»** (prueba 119; falla una predicción), pero en otras palabras.
100. **Las «palabras de tema» no prueban que haya un mensaje** (prueba 120, predicción registrada): basta con copiar de lo que se tiene a la vista.
101. **Las letras cambian a lo largo de la línea en todas las secciones, como en el verso y no como en la prosa** (prueba 121, predicción registrada).
102. **Que casi la mitad de las palabras repetidas se partan en dos es, sobre todo, cosa del azar** (prueba 122; fallan dos predicciones de cuatro), y los espacios dudosos son de verdad intermedios.
103. **Las «claves de Neal» existen solo en las estrellas, y son mucho más débiles de lo publicado** (prueba 123, predicción registrada): 1,19 veces lo esperado, no el doble.
104. **Dos rasgos de la línea dejan de señalar una lengua** (prueba 124, predicción registrada): un escriba sin mensaje consigue las palabras de un solo uso en los extremos y las letras que cambian a lo largo de ella. Sigue sin imitar al
    Voynich.
105. **Cambiar letras por piezas, palabra por palabra, no da el Voynich** (prueba 125, predicción registrada): el mejor de más de mil cifrados acierta 11,8 de 32 rasgos; un escriba sin mensaje, 25,1. Falta lo que depende de las palabras de
    alrededor.
106. **La «p» de las primeras líneas no sustituye a la «k» ni letra a letra ni por grupos** (prueba 126, predicción registrada): ningún cambio fijo lo explica, y en la segunda línea la «k» ya es normal. Lo que mejor encaja es un vocabulario propio, sin demostrar.
107. **No se ve que la pluma se recargara al empezar la línea, tampoco a resolución completa** (prueba 127; se cumplen dos predicciones de tres): una bajada de dos niveles se habría visto casi siempre.
108. **El Voynich no se comporta como hebreo cifrado por piezas ni como italiano antiguo por sílabas** (prueba 128, predicción registrada): el método lee el 96 % y el 74 % de sus controles, y aquí se queda muy lejos de su señal. El latín por sílabas
    sigue pendiente.
109. **Las primeras líneas de párrafo se reconocen por sus palabras en todo el libro, pero sobre todo por unos pocos signos** (prueba 129, predicción registrada): más «p» y «f», y más «sh» donde otras líneas llevan «ch». Termina en la segunda línea.
110. **El relleno copiado acerca un cifrado al Voynich sin alcanzarlo, y el mensaje aún se podría leer con la clave** (prueba 130, predicción registrada): de 8,4 a 16,9 rasgos de 32 con cuatro turnos de copia por palabra del mensaje.
111. **Corregir los fallos del escriba sin mensaje no lo acerca al Voynich en lo que no se ajusta** (prueba 131, predicción registrada): corrige cinco de cinco, y en los 14 rasgos reservados pasa de 10,3 a 9,6.
112. **El Voynich B no se comporta como un latín cifrado por sílabas** (prueba 132, predicción registrada): da menos señal que dos textos sin mensaje. El A no se pudo examinar.
113. **Los dibujos del herbario no siguen el orden de los pliegos que sale del texto** (prueba 133, predicción registrada): de lo ajeno al texto, solo la tinta va con él.
114. **El «sh» de más de las primeras líneas parece un adorno de «ch»** (prueba 134, predicción registrada, con dos fallos de tres): en las palabras sin «k», «t», «p» ni «f» sube 25 puntos sin que cambie el total, y se apaga a lo largo de la línea. Las palabras con «p» sí son otras.
115. **Un mensaje en latín o italiano cifrado letra a letra se leería sin la clave hasta con un 80 % de relleno copiado, y en el Voynich no sale nada** (prueba 135, predicción registrada). Corrige el alcance de la 95, que no lo habría visto.
116. **La mejor mezcla de cifrado y relleno acierta 20,4 de 32 rasgos** (prueba 136, predicción registrada): un escriba sin mensaje llega a 25,8.
117. **El escriba sin mensaje se parece tanto al Voynich A como al B, y no imita a ninguno** (prueba 137, predicción registrada, con un fallo de tres): 24,8 y 24,0 de 32 rasgos. Ajustarlo al A le da medio más y empeora los de la línea.
118. **La relación entre la tinta de la hoja y sus signos preferidos no se confirma** (prueba 138, predicción registrada): descontar lo que deja cada signo casi no la cambia, y con 15 pliegos solo se verían relaciones fuertes.

## Qué es lo que se ha guardado

El texto no está en ningún alfabeto conocido. La transliteración **EVA** asigna letras latinas arbitrarias a cada
glifo (`daiin`, `chol`, `qokeedy`…) para poder procesarlo. Leer `daiin` no significa nada en sí: es solo una etiqueta.
Así empieza el libro (folio 1r):

```
fachys ykal ar ataiin shol shory cthres y kor sholdy
sory ckhar or y kair chtaiin shar ase cthar cthar dan
syaiir sheky or ykaiin shod cthoary cthes daraiin sy
```

Para el análisis se usaron solo las líneas de párrafo (no las etiquetas de los dibujos) y las palabras sin glifos
dudosos: 34.774 palabras, de las cuales 11.194 están en la «lengua A» de Currier y 23.033 en la «lengua B».

## Lo que dice la estadística

Se comparó una muestra de 20.219 palabras de cada texto: el Voynich frente a latín (César y Descartes),
español (*Quijote*) e inglés (Austen).

| Texto | Vocabulario | % palabras únicas | Longitud media | h1 (bits) | h2 condicional (bits) | Repeticiones seguidas por 1.000 |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (EVA) | 4.548 | 67,9 | 4,86 | 3,87 | **2,11** | **9,3** |
| Latín (César) | 5.639 | 61,0 | 6,01 | 4,01 | 3,30 | 0,0 |
| Latín (Descartes) | 4.567 | 59,7 | 5,35 | 4,01 | 3,30 | 0,3 |
| Español (Quijote) | 3.960 | 61,8 | 4,35 | 3,97 | 3,04 | 0,5 |
| Inglés (Austen) | 2.999 | 53,4 | 4,37 | 4,10 | 3,32 | 0,5 |

*h1 mide la variedad de letras; h2 condicional mide cuánto se puede adivinar la letra siguiente conocida la anterior.*

Lo que parece lengua:

- Cumple la **ley de Zipf** casi igual que los textos reales ([figuras/zipf.png](figuras/zipf.png)).
- El tamaño del vocabulario está dentro del rango de las lenguas europeas.
- Las palabras cambian según la sección. `daiin`, `chol` y `chor` dominan en el herbario; `shedy`, `qokain` y `qokedy`
  en la sección balneológica, la de las figuras en baños. Las lenguas A y B de Currier tienen listas de palabras
  frecuentes casi distintas: `daiin`, `chol` y `chor` en A; `chedy`, `shedy` y `qokeedy` en B.

Lo que no parece lengua europea, ni cifrado simple:

- **Entropía h2 muy baja (2,1 bits frente a 3,0-3,3).** La letra siguiente es demasiado predecible. Una sustitución
  simple conserva h2, así que no puede convertir latín o español en algo así.
- **Palabras con estructura rígida.** La longitud se concentra en 4-6 letras, con pocas palabras cortas o largas
  ([figuras/longitud_palabras.png](figuras/longitud_palabras.png)). Además, cada glifo tiene un sitio fijo:
  `q` va al principio en el 99 % de los casos; `n` (99 %), `m` (96 %) e `y` (87 %) van al final
  ([resultados/posicion_glifos.csv](resultados/posicion_glifos.csv)).
- **Repeticiones seguidas unas 20 veces más frecuentes** que en los textos de control (9,3 por mil frente a 0-0,5: `chol chol`, `cthar cthar`,
  `qokedy qokedy`…).
- **Efecto de línea.** La primera palabra de cada línea empieza por `p` en el 9,1 % de los casos, frente a un 0,5 %
  en el resto de posiciones. Con `t` pasa lo mismo (9,4 % frente a 1,9 %) y con `y` (14,7 % frente a 3,7 %).
  La línea funciona como una unidad, cosa poco habitual en prosa normal.
- El algoritmo de Sukhotin separa unas posibles «vocales» (`o`, `a`, `e`, `y`). Es compatible con un sistema
  silábico o de afijos, pero no lo demuestra.

## El intento de descifrado

**Método.** Un programa de ascenso de colina busca la sustitución letra a letra que hace el texto más parecido al
latín o al español según la frecuencia de pares de letras. Antes, los glifos `ch`, `sh` y las «gallows» con
pedestal se unificaron en un solo signo. Se probó con 4.000 palabras.

| Prueba | Latín | Español |
|:--|:--:|:--:|
| Texto real **cifrado** y descifrado por el programa: palabras exactas | 99,8 % | 100 % |
| Ese mismo texto: palabras de 3 o más letras que están en el diccionario | 50,0 % | 90,5 % |
| **Voynich** descifrado: palabras en el diccionario | **1,5 %** | **7,2 %** |
| Voynich con claves al azar | 0,1 % | 0,2 % |

*El diccionario sale de otro texto de la misma lengua. En latín el techo es más bajo porque César y Descartes
comparten poco vocabulario.*

El folio 1r con la mejor clave en español da `jiuay acin is imillo ten tesa psry a ces tenda yesa bis es…`.
Los aciertos son coincidencias de palabras cortas (`ten`, `dilo`, `des`, `den`), las mismas que aparecen al forzar
cualquier secuencia. **Resultado: se descarta la sustitución simple de latín y de español.** No se han probado
nada más que estas dos lenguas y este tipo de cifra.

## Segunda hipótesis: cifrado verboso con homófonos (2026-12-10)

**La idea.** Cada letra del original se escribiría con un grupo de 1-3 glifos (`qo`, `aiin`, `dy`…), y las letras
frecuentes tendrían varias formas posibles. Esto explicaría la entropía baja y la estructura rígida de las palabras,
que una sustitución simple no explica. Script: [analisis/hipotesis_verbosa.py](analisis/hipotesis_verbosa.py).

**El método**, igual para todos los textos:

1. Se cortan las palabras en unidades uniendo los pares de signos más frecuentes (BPE), sin saber dónde están los
   grupos reales. Se prueban 5 niveles de corte, de 0 a 80 uniones.
2. Se busca qué letra corresponde a cada unidad, permitiendo que varias unidades den la misma letra. El criterio es
   que el resultado se parezca a la lengua según un modelo de trigramas y tenga sus mismas frecuencias de letras.
3. Se mide qué % de las palabras descifradas, de 3 o más letras, existe en un diccionario de esa lengua sacado de
   otro libro.

**Los controles.** El positivo es un texto real de la lengua cifrado con un código verboso inventado: si el método no
lo descifra, la prueba no vale. El nulo son cuatro «Voynich falsos», generados al azar con la misma estadística de
letras que el manuscrito pero sin ningún significado. Marcan cuántos aciertos salen por pura casualidad.

Se usaron 12.000 palabras por texto. Para cada texto se toma su mejor nivel de corte, con la misma regla para todos
([resultados/hipotesis_verbosa_resumen.csv](resultados/hipotesis_verbosa_resumen.csv)).

| Lengua | Control cifrado: palabras exactas | Control cifrado: en diccionario | Voynich falso (4 réplicas) | Voynich A | Voynich B |
|:--|:--:|:--:|:--:|:--:|:--:|
| Latín | 73,9 % | 38,8 % | 8,5-9,4 % | 10,8 % | 10,2 % |
| Español | 81,9 % | 74,2 % | 15,7-19,7 % | 18,6 % | 19,5 % |
| Italiano | 77,1 % | 73,0 % | 15,8-17,8 % | 21,3 % | 23,5 % |
| Alemán | 71,1 % | 65,8 % | 15,9-19,5 % | 16,6 % | 18,1 % |

*El techo, el mismo texto sin cifrar, es 52 % en latín y 89-92 % en las demás lenguas.*

**Qué sale.** El control se descifra solo, sin ayuda. El texto de Descartes vuelve como «sapientissimis clarissimiste
viris sacrae facultatis theologiae parisiensis…» y el del *Quijote* como «bachiller de ellas son tan buenas tan
iardas…». Con el Voynich, en cambio, sale «snse iluon pe instil ceste ese a cini tsto lte uliiio eriorte…».

**Por qué se descarta la hipótesis.**

- **No hay más aciertos que con el texto falso.** En latín, español y alemán el Voynich queda dentro o muy cerca del
  margen del texto sin significado.
- **En italiano queda algo por encima, pero no es una señal estable.**
  - Al repetir la prueba solo en italiano con otro azar, las cifras del Voynich y del texto falso se solapan
    ([resultados/hipotesis_verbosa_italiano.csv](resultados/hipotesis_verbosa_italiano.csv)).
  - Si se cuentan palabras distintas, en vez de apariciones, el Voynich acierta un 6-9 % y el texto falso un 5-8 %,
    frente a un 43-60 % del control en las segmentaciones en que funciona. El exceso venía de unas pocas palabras cortas muy repetidas («dia», «ora»,
    «era», «sia»).
- **Las palabras serían demasiado cortas.** Con los cortes en que el control funciona, cada palabra del Voynich
  queda en unas 2 unidades. Eso equivaldría a palabras de 2 letras, cuando la media es de 4,3 a 5,4 letras en
  estas lenguas.

**Conclusión.** El Voynich no es latín, español, italiano ni alemán escrito con un cifrado verboso de este tipo, con
grupos de 1-3 signos por letra, homófonos y espacios reales entre palabras. Quedan abiertas otras explicaciones:
otras lenguas, un código de palabras o sílabas completas, abreviaturas, espacios que no separan palabras o un texto
sin significado.

## Tercera hipótesis: texto sin significado (2026-12-10)

Script: [analisis/hipotesis_sin_significado.py](analisis/hipotesis_sin_significado.py). Resultados:
[resultados/hipotesis_sin_significado.csv](resultados/hipotesis_sin_significado.csv). El detalle, con figura, está
en los informes HTML.

> **Corrección (prueba 17, 2026-12-20).** La medida de orden de esta prueba sale cercana a cero en el Voynich porque
> incluye la última palabra de cada línea, muy distinta de las demás. Con una medida controlada, el Voynich tiene un
> orden débil (0,06-0,14 bits), en el extremo bajo de las lenguas y muy por encima de los generadores. Las cifras de
> abajo se mantienen como se midieron.

**Veredicto: no demostrada, pero es la que mejor encaja.** Se comparó el Voynich con cinco lenguas reales y con tres
generadores de galimatías alimentados con el propio Voynich: Markov de letras, tablas y rejilla, y autocopia.

- **Dentro de una línea, el orden de las palabras no lleva información.** El Voynich da 0,011 bits (B) y −0,008 (A),
  igual que los generadores (de −0,009 a 0,016). Las lenguas reales dan entre 0,17 y 0,46.
- **Las palabras casi iguales aparecen juntas.** En el Voynich, 1,32-1,40 veces más que al azar; en las lenguas
  europeas, 0,96-1,04. Es la huella de un proceso de copia. (Añadido en la décima prueba: el hebreo también da
  1,32-1,41, pero por sus prefijos de una letra; sin contarlos baja a 1,13-1,14 y el Voynich sigue en 1,36-1,42.
  El árabe de la undécima prueba da 1,26-1,50, por sus prefijos y sus palabras gramaticales cortas.)
- **Qué reproduce cada generador:**
  - Markov y la rejilla no reproducen los temas ni la agrupación.
  - La autocopia, calibrada solo con vocabulario, longitud y repeticiones, reproduce la agrupación (1,44-1,61), los
    temas y la falta de orden. Falla en la riqueza de vocabulario: 34-36 % de palabras únicas frente al 69 %.
- **Límite.** Un texto con significado que no esté escrito como prosa (listas, etiquetas) o cuyos espacios no
  separen palabras también podría dar un orden sin información. Un código de palabras completas no lo explica,
  porque conserva el orden (prueba 4).

## Cuarta hipótesis: código silábico (2026-12-10)

Script: [analisis/hipotesis_silabas.py](analisis/hipotesis_silabas.py). Resultados en
`resultados/hipotesis_silabas_huella.csv` y `resultados/hipotesis_silabas_descifrado.csv`.

**Veredicto: muy improbable.** La hipótesis es que cada palabra del Voynich sea una sílaba del original, en latín,
español o italiano, de modo que los espacios separen sílabas y no palabras.

- **Sin homófonos no encaja.** Esas lenguas tienen 606-775 sílabas distintas en 10.000, y el Voynich B tiene 2.307
  palabras distintas.
- **Con homófonos se iguala el vocabulario, pero no las repeticiones.** Con varias formas por sílaba, calibradas
  para igualar el vocabulario, desaparece la información de orden, como en el Voynich. Pero el resultado casi nunca
  repite la misma palabra seguida (0-0,4 por mil frente a 8,4-9,9) y no agrupa palabras parecidas. Esto se cumple
  incluso con homófonos que difieren en un solo glifo.
- **El código de palabras completas queda descartado.** Conserva el orden de la lengua: 0,16-0,25 bits frente a
  0,06-0,10 del Voynich con el mismo tratamiento. Esto corrige el límite que se había escrito en la prueba 3.
- **El intento de descifrado sílaba a sílaba no permite concluir nada.** El solver no supera ni sus controles:
  acierta un 0,2-7,6 % de las sílabas incluso sin homófonos, en torno a lo que da decir siempre la
  más frecuente (4-6 %).

## Quinta prueba: autocopia mejorada (2026-12-10)

Script: [analisis/hipotesis_autocopia.py](analisis/hipotesis_autocopia.py). Resultados en
`resultados/hipotesis_autocopia*.csv`.

**Veredicto: no reproduce el Voynich.** Al copista de la prueba 3 se le añadieron tres mecanismos:

- inventar palabras nuevas con la «gramática» del Voynich;
- copiar de las últimas 300 palabras;
- copiar la primera palabra de la línea anterior.

Se calibró solo con rasgos de forma (vocabulario, longitud, repeticiones y % de palabras únicas). Se evaluó con cinco
rasgos estructurales que no entraron en la calibración.

- **El vocabulario mejora, pero no llega.** Las palabras únicas pasan del 34-36 % al 45-46 %, frente al 69 % del
  Voynich.
- **Hay un compromiso de fondo.** Cuantas más palabras inventa, menos se agrupan las palabras parecidas: con un
  90 % de palabras nuevas llega al 62 % de palabras únicas, pero la agrupación cae a 0,95-1,03, como en un texto al
  azar. Ningún punto de la frontera alcanza a la vez el 69 % y la agrupación de 1,33-1,40.
- **El efecto de principio de línea no aparece nunca.** Los generadores dan 0,04-0,08 y el Voynich 0,29-0,37.
- **La ventana de copia solo cambia los temas.** Con 300 palabras, los temas suben demasiado (0,86-0,91 frente a
  0,28). Con cualquier ventana, el vocabulario y el efecto de línea siguen sin corregirse.
- **Consecuencia.** La autocopia sencilla no basta para explicar el Voynich. El manuscrito combina rasgos que no
  aparecen juntos ni en las lenguas ni en los generadores probados.
- **Corrección.** La función que retoca palabras podía dejar una palabra vacía. Se corrigió y se repitieron las
  pruebas 3 y 4; los cambios fueron pequeños y no alteran ninguna conclusión.

## Sexta prueba: etiquetas y dibujos (2026-12-10)

Script: [analisis/prueba_etiquetas.py](analisis/prueba_etiquetas.py) (semilla 20261214, 2.000 permutaciones). Resultados
en `resultados/prueba_etiquetas_A.csv` y `resultados/prueba_etiquetas.json`.

**Veredicto: relación débil con los dibujos.** Sin imágenes, se comprueba con la transliteración si las palabras
escritas junto a los dibujos se comportan como nombres.

- **Etiquetas y texto de su página.** En la sección farmacéutica, las etiquetas de frascos y raíces aparecen en el
  texto de su página igual que en el de otra (5,7 % frente a 4,7 %, p = 0,25). En la balneológica tampoco hay
  diferencia (p = 0,22). El pequeño vínculo global (7,9 % frente a 5,7 %, p = 0,002) viene en más de la mitad de
  solo 4 páginas cosmológicas. Solo la mitad de las etiquetas existe en algún lugar del texto del libro.
- **Etiquetas del zodíaco.** Las de una misma página se parecen entre sí más que a las de otras páginas (distancia
  0,32 frente a 0,41, p = 0,005), tanto como palabras corrientes del texto (0,33). Una lista de palabras distintas
  de un texto latino es mucho más variada (0,55). El 29 % se repite en otra página y el 53 % empieza por `ot`, `ok`,
  `op` u `of` (12 % en el texto). No parecen una lista de nombres propios.
- **Primera palabra de cada página del herbario.** Es única en el libro en el 55 % de los casos, frente al 14 % del
  resto de palabras y al 18 % de las palabras que también empiezan por «gallow». Al quitar la «gallow», solo el 63 %
  se convierte en una palabra conocida (84 % en el control). Encaja con el nombre de la planta, aunque un copista
  que empieza página sin nada que copiar también produciría palabras nuevas.
- **Límite.** Sin las imágenes no se comprueba si una etiqueta corresponde a lo que señala. No se han usado las
  identificaciones de plantas que trae la transliteración (son propuestas de investigadores).

## Séptima prueba: cifrados y disfraces de la época (2026-12-10)

Script: [analisis/prueba_alternativas.py](analisis/prueba_alternativas.py) (semilla 20261215, unos 30 segundos).
Resultados en `resultados/prueba_alternativas*.csv/json`.

**Veredicto: casi todos descartados.** El pergamino se ha datado en 1404-1438 (NO VERIFICADO aquí). Las pruebas 1, 2
y 4 ya cubrían la sustitución simple, los homófonos y los códigos de sílabas y palabras. Se aplicaron siete
procedimientos más a cinco lenguas (latín, español, italiano, alemán e inglés):

- **Sin vocales y abreviaturas** conservan el orden de la lengua (0,16-0,49 bits), que el Voynich no tiene.
- **Espacios falsos** dispara el vocabulario (90 % de palabras únicas).
- **Orden revuelto en la línea** borra el orden por construcción, pero no agrupa palabras parecidas (0,99-1,05).
  (Con el hebreo y el árabe de las pruebas 10 y 11 sí la conserva, porque ya la tenían por sus prefijos, pero falla
  en la entropía.)
- **Una palabra por letra con homófonos** (como la cifra de Mantua de 1401) deja solo un 5 % de palabras únicas.
- **Polialfabético tipo Alberti** (1467) da una entropía muy alta (3,8-4,0 bits frente a 1,9-2,1).
- **Nomenclátor con nulas** (código de palabras más relleno copiado de las palabras anteriores) es el único que se
  acerca. Con un 20 % de nulas se parece al Voynich B en orden y agrupación. Para llegar al orden casi nulo del
  Voynich A hacen falta muchas más, y entonces las palabras parecidas se agrupan demasiado (hasta 3,3 frente a
  1,3-1,4). Las palabras únicas se quedan en 56-66 % (Voynich, 69 %). No queda descartado, pero no encaja del todo.
- **Límite.** Las fechas y usos de estos cifrados proceden de la historia de la criptografía (NO VERIFICADO). Cada
  procedimiento se probó en una versión concreta.

## Octava prueba: alemán medieval (2026-12-10)

Datos: dos textos nuevos de Project Gutenberg, con procedencia y SHA-256 en `datos/PROCEDENCIA.md`.
[analisis/preparar_aleman_medieval.py](analisis/preparar_aleman_medieval.py) separa el texto medieval del aparato
crítico y las notas del editor. Se añadieron al final de las pruebas 3 y 7, sin alterar las filas anteriores
(comprobado), y se pasó el descifrado verboso de la prueba 2 con tres semillas.

**Veredicto: sin indicios de alemán medieval.**

- ***Der Ackermann aus Böhmen*** (Johannes von Tepl, hacia 1400, prosa) se parece al Voynich en la forma: longitud
  media 4,93 y 69 % de palabras únicas, como el Voynich. Pero conserva el orden de la lengua (0,17 bits frente a
  −0,01-0,01) y no agrupa palabras parecidas (1,05 frente a 1,32-1,40). Tiene unas 9.900 palabras.
- **El *Cantar de los Nibelungos*** (hacia 1200, verso) se comporta como las demás lenguas (orden 0,30 bits).
- **Descifrado verboso** (modelo y diccionario: Nibelungos más medio *Ackermann*). El control se descifra (72-74 %
  de palabras exactas). El Voynich B da algo más de palabras de diccionario que el Voynich falso en las 3 semillas
  (39,6 / 35,1 / 34,5 % frente a un máximo de 33,4-33,5 %), pero son palabras cortas muy repetidas (`ine`, `ere`,
  `die`) dentro de un texto ilegible. El Voynich A no supera al falso en ninguna semilla.
- **Cifrados de la época** (prueba 7): con estos textos dan lo mismo que con las demás lenguas.
- **Límite.** Ediciones del siglo XIX con ortografía en parte normalizada. El origen alemán es solo una propuesta
  (los nombres de meses del zodíaco parecen romances); el occitano y el italiano antiguo se prueban en la novena prueba.

## Novena prueba: occitano e italiano antiguo (2026-12-10)

Datos: cuatro textos nuevos, con procedencia y SHA-256 en `datos/PROCEDENCIA.md`: las poesías de Peire Raimon de
Toulouse (Gutenberg 9053), la antología de trovadores de Lommatzsch (1917, **OCR** de Internet Archive), la *Divina
Commedia* (Gutenberg 1012) y el primer volumen del *Comento* de Boccaccio (Gutenberg 21424).
[analisis/preparar_romance_medieval.py](analisis/preparar_romance_medieval.py) separa el texto medieval de la
traducción francesa, las glosas en alemán, las notas y las citas latinas. Se añadieron al final de las pruebas 3 y 7,
sin alterar las filas anteriores (comprobado), y se pasó el descifrado verboso con tres semillas por lengua.

**Veredicto: sin indicios de occitano ni de italiano antiguo.**

| Texto | Longitud media | % palabras únicas | Repeticiones por mil | Palabras parecidas cerca | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 4,95 | 69 | 9,9 | 1,32 | 0,011 |
| Voynich A | 4,78 | 69 | 8,4 | 1,40 | −0,008 |
| Occitano (trovadores) | 3,54 | 67 | 0,1 | 1,03 | 0,279 |
| Dante (h. 1310) | 3,96 | 66 | 0,4 | 1,00 | 0,271 |
| Boccaccio (h. 1360) | 4,76 | 66 | 0,3 | 1,00 | 0,235 |

- Se parecen al Voynich en riqueza de vocabulario, pero conservan el orden de la lengua, no agrupan palabras
  parecidas y casi no repiten la misma palabra seguida. La longitud del occitano es baja porque las elisiones
  (*qu'*, *l'*, *m'*) se separan como palabras.
- **Descifrado verboso.** Los controles se descifran (78-82 % de palabras exactas). Occitano: el Voynich B supera al
  Voynich falso en 3 de 3 semillas y el A en 2 de 3; italiano: el B en 2 de 3 y el A en 1 de 3; como mucho por unos
  4 puntos. Son excesos pequeños e inestables, como con el alemán medieval, y el resultado es ilegible (por ejemplo,
  `odes auza cs iola nos son n lioi lors as rara…`).
- **Nomenclátor con nulas** (prueba 7): con el italiano se acerca al Voynich B (1,18-1,22 y 0,14 bits frente a 1,31 y
  0,11); con el occitano agrupa demasiado (2,97).
- **Límite.** La antología occitana es un OCR con errores de lectura. Dante y Boccaccio son florentino literario, no
  dialectos del norte de Italia ni alpinos. El catalán se probó después (duodécima prueba); el veneciano y el milanés antiguos, en la decimotercera, y el arco
  alpino, en la decimocuarta.

## Décima prueba: hebreo medieval (2026-12-10)

Datos: dos obras escritas en hebreo en la península ibérica, de la exportación de Sefaria en Hugging Face, con
procedencia, licencia y SHA-256 en `datos/PROCEDENCIA.md`: el *Sefer ha-Ikkarim* de Joseph Albo (1425) y las
*Derashot ha-Ran* de Nissim de Gerona (siglo XIV).
[analisis/preparar_hebreo_medieval.py](analisis/preparar_hebreo_medieval.py) quita cabeceras, etiquetas y referencias
del editor y escribe cada letra hebrea con una letra latina fija (formas finales unificadas, sin puntos vocálicos).
Se añadieron al final de las pruebas 3 y 7, sin alterar las filas anteriores (comprobado), y se pasó el descifrado
verboso con tres semillas.

**Veredicto: sin indicios de hebreo medieval.**

| Texto | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Sin pares de prefijo | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 69 | 9,9 | 1,94 | 1,32 | 1,36 | 0,011 |
| Voynich A | 69 | 8,4 | 2,14 | 1,40 | 1,42 | −0,008 |
| Hebreo (Albo, 1425) | 59 | 0,3 | 3,57 | 1,41 | 1,13 | 0,447 |
| Hebreo (Nissim de Gerona) | 68 | 0,5 | 3,61 | 1,32 | 1,14 | 0,225 |

- **Agrupación de palabras parecidas.** El hebreo la tiene (el árabe también, prueba 11), porque pega a la palabra
  prefijos de una letra (`hwa` / `whwa`, «él» / «y él»). Sin contar esos pares
  ([analisis/prueba_hebreo_prefijos.py](analisis/prueba_hebreo_prefijos.py), semilla 20261218), baja a 1,13-1,14,
  mientras el Voynich se queda en 1,36-1,42. Además, en el Voynich tiene una palabra parecida cerca el 23-27 % de las
  palabras; en hebreo, el 9-10 %.
- **Orden.** El hebreo conserva el orden de la lengua (0,22-0,45 bits), como todas las demás.
- **Descifrado verboso** (modelo: Albo y las *Derashot* salvo sus últimas 12.000 palabras, que son el control). El
  control se descifra (87-93 % de palabras exactas). El Voynich A supera al Voynich falso en las 3 semillas, por
  0,9-4,5 puntos, y el B en 1 de 3 (el árabe de la prueba 11 también lo supera siempre, y allí se ve que un texto sin
  significado que repite como el Voynich supera al Voynich con el modelo hebreo). El resultado son palabras
  cortas sueltas (`nyhh vy y yvh h amw aryh…`, ניהה שי י ישה ה אמו אריה), y en hebreo sin vocales casi cualquier
  grupo de 2-3 consonantes es palabra: el Voynich falso ya da 37-43 % (con el árabe, 44-49 %).
- **Prueba 7.** Revolver el orden de la línea en el hebreo es lo que más se acerca al Voynich (agrupación 1,31-1,38,
  orden ≈0, 59-68 % de palabras únicas), pero falla en la entropía (3,6 bits frente a 1,9-2,1) y en las
  repeticiones (4,6-6,5 frente a 8,4-9,9). Quitar vocales apenas cambia el hebreo, que ya no las escribe.
- **Límite.** Ediciones modernas; la transliteración letra a letra es una decisión de método; la licencia de las
  *Derashot* en Sefaria figura como desconocida; que el «descifrado» no tenga sentido es una valoración de este
  análisis, no de un hebraísta.

## Undécima prueba: árabe medieval (2026-12-10)

Datos: dos obras del corpus OpenITI (licencia CC BY-NC-SA 4.0), con procedencia, commits y SHA-256 en
`datos/PROCEDENCIA.md`: el *Kitab al-Jami'* de Ibn al-Baytar (hacia 1240; diccionario andalusí de plantas
medicinales, temático como el herbario del Voynich) y la *Rihla* de Ibn Battuta (dictada en 1355; relato de viajes).
[analisis/preparar_arabe_medieval.py](analisis/preparar_arabe_medieval.py) quita la cabecera, las marcas de OpenITI y
los títulos de los editores, y escribe cada letra árabe con una letra latina fija (sin vocales breves, que estos
textos no escriben; tres pares de consonantes unidos para caber en 25 letras). Se añadieron al final de las pruebas 3
y 7 y de la comprobación de prefijos, sin alterar las filas anteriores (comprobado), y se pasó el descifrado verboso
con tres semillas.

**Veredicto: sin indicios de árabe medieval.**

| Texto | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Sin pares de prefijo | Solo 4+ letras: % de palabras | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 69 | 9,9 | 1,94 | 1,32 | 1,36 | 16,0 | 0,011 |
| Voynich A | 69 | 8,4 | 2,14 | 1,40 | 1,42 | 12,5 | −0,008 |
| Árabe (Ibn Battuta, 1355) | 74 | 0,8 | 3,53 | 1,49 | 1,40 | 1,2 | 0,206 |
| Árabe (Ibn al-Baytar, h. 1240) | 68 | 0,8 | 3,54 | 1,26 | 1,12 | 0,8 | 0,265 |
| Hebreo (Albo, 1425) | 59 | 0,3 | 3,57 | 1,41 | 1,13 | 1,1 | 0,447 |

- **Agrupación de palabras parecidas.** El árabe la tiene por sus prefijos (*wa-* «y», *bi-* «con», *li-* «para») y
  porque muchas palabras gramaticales cortas se diferencian en una letra (`mn` / `an` / `on`, «de» / «que» /
  «sobre»); por eso Ibn Battuta sigue en 1,40 sin los pares de prefijo. La medida nueva cuenta solo palabras de 4 o
  más letras: en el Voynich el 12,5-16,0 % de las palabras son palabras largas con otra casi igual cerca; en árabe y
  hebreo, el 0,8-1,3 %. La razón frente al barajado sube en las lenguas (1,9-3,0) solo porque el barajado casi no
  tiene coincidencias.
- **Orden.** El árabe conserva el orden de la lengua (0,21-0,26 bits).
- **Descifrado verboso** (modelo: Ibn al-Baytar y la *Rihla* salvo sus últimas 12.000 palabras, que son el
  control). El control se descifra (53-65 % de palabras exactas); su % de diccionario es bajo (42-48 %) porque el
  propio texto sin cifrar solo tiene un 64 % de palabras en el diccionario (muchos nombres propios). El Voynich A
  supera al Voynich falso en las 3 semillas (A 50-51 % frente a un máximo de 48-49 %) y el B también (54-56 %): de
  1 a 8 puntos, el mayor exceso de todas las lenguas. El resultado son palabras de una a tres letras
  (`lmla alktr oa almal mala ala e mala…`).
- **¿Viene de las repeticiones?**
  ([analisis/prueba_verbosa_nulo_autocopia.py](analisis/prueba_verbosa_nulo_autocopia.py)). El Voynich falso imita
  las letras, pero no repite palabras enteras. Con la autocopia mejorada de la prueba 5 como nulo (sin significado,
  calibrada con el vocabulario, longitud, repeticiones y palabras únicas del Voynich; 4 réplicas, tres semillas):

  | Modelo | Semilla | Autocopia (%) | Voynich A (%) | Voynich B (%) |
  |:--|:--:|:--:|:--:|:--:|
  | Árabe | 20261210 | 44,7-48,1 | 50,4 | 49,5 |
  | Árabe | 20261216 | 43,4-48,3 | 49,9 | 56,5 |
  | Árabe | 20261217 | 46,0-51,3 | 50,0 | 47,4 |
  | Hebreo | 20261210 | 44,7-47,5 | 44,1 | 42,7 |
  | Hebreo | 20261216 | 47,0-48,6 | 44,1 | 41,0 |
  | Hebreo | 20261217 | 45,8-47,8 | 42,6 | 44,2 |

  Con el hebreo, la autocopia supera al Voynich en todas las semillas: el exceso de la prueba 10 se explica por las
  repeticiones. Con el árabe, el Voynich A queda por encima en 2 de 3 semillas y el B en 2 de 3, por 1,4-8,2 puntos; y
  el B de una misma semilla cambia hasta 7 puntos de una ejecución a otra (56,0 frente a 49,5). No es una señal
  estable.
- **Prueba 7.** Revolver el orden de la línea en árabe vuelve a acercarse en orden (0,006-0,011 bits) y agrupación
  (1,25-1,39), pero falla en la entropía (3,5 bits frente a 1,9-2,1) y en las repeticiones (4,2-6,1 frente a 8,4-9,9).
- **Límite.** Ediciones modernas de bibliotecas digitales (una de ellas, marcada «JK», sin identificar), no
  cotejadas con manuscritos; la transliteración letra a letra es una decisión de método; que el «descifrado» no
  tenga sentido es una valoración de este análisis, no de un arabista.

## Duodécima prueba: catalán medieval (2026-12-10)

Datos: dos obras en prosa de Viquitexts (Wikisource en catalán; obras de dominio público, transcripción CC BY-SA
4.0), con procedencia, revisiones y SHA-256 en `datos/PROCEDENCIA.md`: la *Crònica* de Ramon Muntaner (1325-1328;
edición de Lanz, 1844) y la novela anónima *Curial e Güelfa* (h. 1435-1462, contemporánea del pergamino; edición de
Rubió y Lluch, 1901). [analisis/preparar_catalan_medieval.py](analisis/preparar_catalan_medieval.py) quita el
marcado, las notas del editor, los rótulos de capítulo y las cifras. Se añadieron al final de las pruebas 3 y 7 y de
la comprobación con autocopia, sin alterar las filas anteriores (comprobado), y se pasó el descifrado verboso con
tres semillas.

**Veredicto: sin indicios de catalán medieval.**

| Texto | Longitud media | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 4,95 | 69 | 9,9 | 1,94 | 1,32 | 0,011 |
| Voynich A | 4,78 | 69 | 8,4 | 2,14 | 1,40 | −0,008 |
| Catalán (Muntaner, h. 1325) | 4,01 | 59 | 0,1 | 3,06 | 1,01 | 0,566 |
| Catalán (*Curial e Güelfa*, h. 1440) | 4,18 | 59 | 0,1 | 3,08 | 1,04 | 0,347 |

- **Huella.** El catalán se comporta como las demás lenguas europeas: conserva el orden, no agrupa palabras
  parecidas, casi no repite palabras seguidas y tiene menos palabras únicas que el Voynich.
- **Descifrado verboso** (modelo: Muntaner y *Curial* salvo sus últimas 12.000 palabras, que son el control). El
  control se descifra (77-82 % de palabras exactas). El Voynich A y el B superan al Voynich falso (27-31 %) en las 3
  semillas, por 1,6-5,1 puntos (A 33-35 %, B 34-35 %), como con el occitano. Pero la autocopia sin significado de la
  prueba 5 saca 32-40 % y supera al Voynich A y al B en todas las semillas
  ([analisis/prueba_verbosa_nulo_autocopia.py](analisis/prueba_verbosa_nulo_autocopia.py)): el exceso viene de las
  repeticiones. El resultado son palabras sueltas (`rlda alens ga aulal lare are e laua lrra le eliia…`).
- **Prueba 7.** Los procedimientos de la época dan lo mismo que con las demás lenguas: quitar vocales o abreviar
  conserva el orden (0,30-0,58 bits); el nomenclátor con nulas agrupa demasiado (1,78-3,14).
- **Límite.** Ediciones de 1844 y 1901, cada una de una fuente concreta; son prosa narrativa, no textos de
  medicina o de plantas. Los meses del zodíaco («abril», «mars») encajan con varias lenguas romances, el catalán
  entre ellas; estas pruebas no permiten atribuirlos a una sola.

## Decimotercera prueba: veneciano y milanés antiguos (2026-12-10)

Datos: texto de OCR de dos ediciones de Internet Archive, con procedencia y SHA-256 en `datos/PROCEDENCIA.md`:
sermones y ejemplos en veneciano antiguo (ms. Add. 22557 del Museo Británico, h. 1300; edición de J. Ulrich, 1891)
y *Il libro delle tre scritture* y *Il volgare delle vanità* de Bonvesin da la Riva, en milanés antiguo (verso,
h. 1270-1300; edición de De Bartholomaeis, 1901).
[analisis/preparar_norte_italia_medieval.py](analisis/preparar_norte_italia_medieval.py) toma solo el texto
dialectal (sin introducción, erratas, notas, glosario ni índice) y quita números de página, verso y línea; de
Bonvesin deja fuera la «Scrittura rossa», la única parte con variantes del editor mezcladas con el texto. Quedan
31.543 y 18.833 palabras. Una tercera edición (la *Navigatio Sancti Brendani* veneciana de Novati, 1892) se descargó
pero no se usó, porque su OCR confunde la «ſ» larga con la «f» de forma irregular. Se añadieron al final de las
pruebas 3 y 7 y de la comprobación con autocopia, sin alterar las filas anteriores (comprobado), y se pasó el
descifrado verboso con tres semillas. El norte de Italia es una de las procedencias propuestas para el manuscrito
(NO VERIFICADO aquí).

**Veredicto: sin indicios de dialectos del norte de Italia.**

| Texto | Longitud media | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 4,95 | 69 | 9,9 | 1,94 | 1,32 | 0,011 |
| Voynich A | 4,78 | 69 | 8,4 | 2,14 | 1,40 | −0,008 |
| Veneciano antiguo (*Trattati*, h. 1300) | 3,93 | 67 | 1,1 | 3,04 | 1,00 | 0,468 |
| Milanés antiguo (Bonvesin, h. 1280) | 4,12 | 62 | 0,2 | 3,03 | 1,01 | 0,384 |

- **Huella.** Los dos dialectos se comportan como las demás lenguas europeas: conservan el orden, no agrupan
  palabras parecidas, casi no repiten palabras seguidas y tienen una entropía de pares de letras de lengua europea.
- **Descifrado verboso** (modelo: Bonvesin y los sermones salvo sus últimas 12.000 palabras, que son el control). El
  control se descifra (81-85 % de palabras exactas; 55-58 % en el diccionario, con un techo del 70 % porque los
  textos son cortos y tienen errores de OCR). Frente al Voynich falso (21-27 %), el Voynich A queda por encima en 2
  de 3 semillas y el B en 3 de 3, por 3,5 puntos como mucho (A 23-28 %, B 26-28 %). La autocopia sin significado de
  la prueba 5 saca 26-34 %, y su mejor réplica supera al Voynich A y al B en todas las semillas. El resultado son
  palabras sueltas (`rmlo iios po irli ere ore o ciri trno ie…`).
- **Prueba 7.** Lo mismo que con las demás lenguas: quitar vocales conserva el orden (0,33-0,36 bits); el
  nomenclátor con nulas agrupa demasiado (1,79-2,20).
- **Límite.** OCR de ediciones de 1891 y 1901, con errores de lectura (por ejemplo, «honiini» por «homini») que
  entran en el diccionario. Textos más cortos que los de otras lenguas; Bonvesin es verso; los dos son religiosos, no
  de medicina o de plantas. El arco alpino se probó en la decimocuarta prueba.

## Decimocuarta prueba: arco alpino (2026-12-10)

Datos: texto de OCR de tres ediciones de Internet Archive, con procedencia y SHA-256 en `datos/PROCEDENCIA.md`, una
por cada familia de lenguas de los Alpes: los *Sermoni subalpini* en piamontés antiguo (fines del s. XII o
principios del XIII; ed. Foerster, 1879-80), la crónica de Berna de Conrad Justinger en alemánico (empezada en 1420,
contemporánea del pergamino; ed. Studer, 1871) y los salmos de Durich Chiampel en romanche de la Baja Engadina
(Basilea, 1562; ed. Ulrich, 1906). El romanche **no es medieval**: no hay textos romanches extensos anteriores.
[analisis/preparar_alpino_medieval.py](analisis/preparar_alpino_medieval.py) toma solo el texto vernáculo, quita
notas de variantes, títulos, íncipits latinos e indicaciones de melodía en alemán, y separa frase a frase las citas
latinas de los sermones y la crónica con un léxico latino (César, Descartes y la *Cronica de Berno* latina). Quedan
18.415, 88.402 y 82.769 palabras. Se añadieron al final de las pruebas 3 y 7 y de la comprobación con autocopia, sin
alterar las filas anteriores (comprobado), y se pasó el descifrado verboso con dos modelos (alemánico y romanche;
los sermones son demasiado cortos para entrenar uno), con tres semillas.

**Veredicto: sin indicios de lenguas alpinas.**

| Texto | Longitud media | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 4,95 | 69 | 9,9 | 1,94 | 1,32 | 0,011 |
| Voynich A | 4,78 | 69 | 8,4 | 2,14 | 1,40 | −0,008 |
| Piamontés antiguo (*Sermoni subalpini*, h. 1200) | 3,75 | 66 | 1,8 | 3,16 | 1,04 | 0,346 |
| Alemánico (Justinger, h. 1420) | 4,56 | 62 | 0,8 | 3,07 | 1,02 | 0,338 |
| Romanche (Chiampel, 1562) | 4,51 | 67 | 0,7 | 3,22 | 1,01 | 0,346 |

- **Huella.** Los tres se comportan como las demás lenguas europeas: conservan el orden, no agrupan palabras
  parecidas, casi no repiten palabras seguidas y tienen una entropía de pares de letras de lengua europea.
- **Descifrado verboso.** Los dos modelos descifran el control (71-81 % de palabras exactas). Con el romanche, la
  autocopia sin significado saca más que el Voynich A y el B en las 3 semillas, como con las demás lenguas.
- **Anomalía con el alemánico.** En la comprobación con autocopia, el Voynich B la superó en las 3 semillas, por
  2,8-5,9 puntos: es la primera vez que pasa. Sus «aciertos» son fragmentos de tres letras (*den*, *ire*, *ine*,
  *een*, *ern*), varios de ellos restos de OCR que aparecen una sola vez en la crónica, y el diccionario del método
  admite cualquier palabra vista una vez. Se repitió todo en una sola ejecución con un diccionario estricto (solo
  palabras que aparecen al menos dos veces;
  [analisis/prueba_alpino_diccionario_estricto.py](analisis/prueba_alpino_diccionario_estricto.py)): el control
  sigue descifrándose (69-73 % en el diccionario), y el Voynich B ya no supera a la autocopia en ninguna semilla
  (−0,1, −2,4 y −0,1 puntos; el A, en una de tres, por 1,0). Con el romanche estricto, el B la supera en una
  semilla por 2,0 puntos. El mismo Voynich B cambia hasta 3,4 puntos de una ejecución a otra: el exceso venía de los
  restos de OCR y de esa variación. El resultado son palabras sueltas (`edin esse gn iele nen nen n diei dert…`).
- **Prueba 7.** Lo mismo que con las demás lenguas: quitar vocales conserva el orden (0,29-0,36 bits); el
  nomenclátor con nulas agrupa 1,02-1,91 con un orden de 0,064-0,264 bits.
- **Límite.** OCR de ediciones de 1871 a 1906, con errores de lectura. En los sermones, la «ſ» larga sale siempre
  como «f» y «est» como «ejl» (errores constantes); tras quitar el latín, alrededor de un 4 % de sus palabras
  siguen pareciendo latinas. De la crónica quedan algunos restos de notas del editor. El romanche es de 1562 y en
  verso. No se encontraron textos extensos en ladino, friulano o franco-provenzal medievales, ni ediciones
  descargables de Oswald von Wolkenstein (Tirol, h. 1400-1445).

## Decimoquinta prueba: turco anatolio antiguo (2026-12-18)

Pregunta: el turco forma las palabras con sufijos sobre una raíz, así que podría agrupar palabras casi iguales sin
depender de prefijos (a diferencia del hebreo y el árabe), y el Voynich se ha comparado con lenguas así. Se pidieron
variantes próximas a la datación del pergamino (1404-1438).

Datos, con procedencia y SHA-256 en `datos/PROCEDENCIA.md`: el *Libro de Dede Korkut* (relatos épicos oguces
compuestos hacia el s. XV; transcripción de Wikisource del manuscrito de Dresde, del s. XVI), los primeros 700
dísticos del *İskendernâme* de Ahmedî (h. 1390; Wikisource) y el *Mevlid* de Süleyman Çelebi (1409; OCR de la
edición de Timurtaş, 1990, solo el texto antiguo). [analisis/preparar_turco_anatolio.py](analisis/preparar_turco_anatolio.py)
deja 31.475 palabras de *Dede Korkut* y una muestra en verso de 16.245 (Ahmedî y Çelebi juntos). La «ı» sin punto se
escribe «q». Se añadieron al final de las pruebas 3 y 7, de la comprobación de prefijos y de la comprobación con
autocopia, sin alterar las filas anteriores (comprobado), y se pasó el descifrado verboso con tres semillas
(entrenamiento: el verso y *Dede Korkut* salvo sus últimas 12.000 palabras; control: esas 12.000).

**Veredicto: sin indicios de turco anatolio.**

| Texto | Longitud media | % palabras únicas | Repeticiones por mil | h2 (bits) | Palabras parecidas cerca | Orden en la línea (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 4,95 | 69 | 9,9 | 1,94 | 1,32 | 0,011 |
| Voynich A | 4,78 | 69 | 8,4 | 2,14 | 1,40 | −0,008 |
| Turco anatolio (*Dede Korkut*, s. XV) | 5,41 | 62 | 6,5 | 3,24 | 1,61 | 0,396 |
| Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409) | 4,19 | 65 | 1,5 | 3,35 | 1,24 | 0,173 |

- **Huella.** Es la lengua más cercana al Voynich en dos rasgos: *Dede Korkut* repite palabras seguidas 6,5 veces
  por mil (las reduplicaciones de la épica: *tavla tavla*, *katar katar*, *ogul ogul*) y agrupa palabras parecidas
  1,61 veces más de lo esperado. Pero conserva el orden de las palabras (0,17-0,40 bits) y su entropía de pares de
  letras es de lengua (3,24-3,35 bits frente a 1,94-2,14).
- **¿De dónde sale la agrupación?** La comprobación de prefijos de las pruebas 10 y 11
  ([analisis/prueba_hebreo_prefijos.py](analisis/prueba_hebreo_prefijos.py)) se amplió con una medida que tampoco
  cuenta los pares que solo cambian o añaden la última letra. En números absolutos, solo el 3,5-13,1 % de las
  palabras turcas tiene otra casi igual entre las diez anteriores (Voynich: 23,4-27,5 %); con palabras de 4+ letras
  y sin variantes de principio ni de final, 1,1-1,3 % frente a 9,0-14,7 %.
- **Descifrado verboso.** El modelo descifra el control (80-87 % de palabras exactas; el texto sin cifrar solo
  tiene un 75 % de palabras en el diccionario, por los sufijos). El Voynich B supera al Voynich falso en las 3
  semillas (por 1,1-5,7 puntos; el A, en 1). Por primera vez, el Voynich A y el B superan a la autocopia sin
  significado en las 3 semillas, también con un diccionario estricto (solo palabras vistas al menos dos veces;
  `prueba_alpino_diccionario_estricto.py . turco_anatolio`): en la comprobación con autocopia, por 2,8-12,1 puntos;
  con el diccionario estricto, por 2,2-7,7. Es el mayor exceso sobre la
  autocopia de todas las lenguas (sobre el Voynich falso, el árabe dio más).
- **¿Qué acierta?** [analisis/prueba_turco_aciertos.py](analisis/prueba_turco_aciertos.py) separa los aciertos por
  longitud: el Voynich acierta casi solo palabras de tres letras (26-31 % de sus palabras), con 0,0-0,2 % en
  palabras de cinco o más letras, frente a 36-40 % del control. Sus «aciertos» son las mismas cadenas cortas que
  salen del Voynich falso (*dan*, *den*, *ali*, *alq*), varias de ellas sufijos turcos. El turco tiene muchas
  palabras y sufijos de tres letras, y las palabras del Voynich se cortan en unidades que dan palabras de unas tres
  letras. El resultado son cadenas sueltas (`edar agca dr meda nen rek n smem behl an…`). Contadas por palabras
  distintas en vez de apariciones (una semilla, comprobación rápida no guardada), el B sigue unos puntos por
  encima de los nulos con las mismas cadenas cortas: queda un pequeño exceso estructural sin explicación completa,
  pero no forma palabras largas ni frases.
- **Prueba 7.** Lo mismo que con las demás lenguas: quitar vocales conserva el orden y el nomenclátor con nulas
  agrupa demasiado.
- **Límite.** Transcripción latina moderna, no la escritura árabe original (que no escribe la mayoría de las
  vocales). El manuscrito de *Dede Korkut* es del s. XVI y la transcripción de Wikisource no tiene revisión
  filológica. El *Mevlid* es OCR de una edición de 1990, probablemente protegida (NO VERIFICADO): se usa solo en
  local. Del *İskendernâme* solo hay 700 dísticos. Al leer, «ş», «ç», «ğ», «ö» y «ü» pierden el signo, y en la prueba
  7 la «ı» no cuenta como vocal. Quedan sin probar el persa del s. XV y el chagatai.

## Decimosexta prueba: el Voynich barajado (2026-12-18)

Idea tomada del trabajo de Alex Bouchard (github.com/alxbouchard/voynich-research), que compara cada resultado con
secuencias fabricadas sin mensaje. En la prueba 15, el Voynich superó con el modelo turco a todos los textos sin
significado, pero esos textos se inventan sus palabras. Aquí el testigo es el propio Voynich con sus palabras
barajadas (4 réplicas por semilla): mismas palabras y mismas frecuencias, sin orden.
[analisis/prueba_voynich_barajado.py](analisis/prueba_voynich_barajado.py) usa el mismo código, textos, semillas y
regla de mejor segmentación que la prueba 15; el control y el Voynich real salen idénticos a los de entonces
(comprobado), y una segunda ejecución dio un CSV idéntico byte a byte.

**Veredicto: el orden de las palabras no aporta nada.**

| Semilla | Control | A real | A barajado | B real | B barajado | A real (estricto) | A barajado (estricto) | B real (estricto) | B barajado (estricto) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 20261210 | 62,5 | 29,0 | 26,9-28,5 | 34,7 | 32,6-33,6 | 21,5 | 19,1-22,4 | 27,0 | 24,9-28,0 |
| 20261216 | 65,9 | 28,0 | 25,9-31,3 | 31,4 | 30,2-32,0 | 22,0 | 20,6-23,5 | 23,6 | 22,7-23,6 |
| 20261217 | 63,8 | 26,3 | 25,8-27,2 | 30,2 | 31,1-33,3 | 20,8 | 18,6-22,4 | 23,6 | 23,0-26,1 |

(% de palabras de 3+ letras en el diccionario turco.)

- **Aciertos.** En 3 de 6 comparaciones el real queda dentro del rango de sus versiones barajadas; por encima en 2
  (por 0,5-1,1 puntos) y por debajo en 1 (por 0,9). De media, real menos barajado: +0,4 puntos en el A y −0,1 en
  el B. El exceso sobre la autocopia de la prueba 15 lo reproduce igual el Voynich barajado: viene de cómo están
  hechas sus palabras, no de su secuencia.
- **Frases.** Medida que depende del orden directamente: de los pares de palabras seguidas del descifrado (ambas
  de 3+ letras), qué parte aparece tal cual en el texto turco de entrenamiento. Control: 14,6-16,6 % (el texto sin
  cifrar, 21,4 %); Voynich real o barajado: 0,0-0,3 %.
- **Límite.** El descifrado solo ve el orden a través de las letras que cruzan el espacio entre palabras; por eso
  se añadió la medida de pares. Una réplica barajada dio un 4 % de aciertos en palabras de 5+ letras porque una
  palabra frecuente del Voynich se descifró como *eydur* («dice») 182 veces (comprobado repitiendo esa semilla).
  Solo se probó con el modelo turco, el de mayor exceso.

## Decimoséptima prueba: el orden de las palabras, por escriba y sección (2026-12-20)

Script: [analisis/prueba_escribas.py](analisis/prueba_escribas.py). Semilla 20261220.

Al repetir la prueba 3 por escriba, la medida de orden salía negativa, algo imposible en una dependencia real. Era un
artefacto de la última palabra de cada línea, que en el Voynich es muy distinta de las demás. Se definió una medida
corregida, el **orden controlado**: la información mutua entre palabras vecinas del interior de la línea (sin la
primera ni la última), menos la que queda al intercambiar palabras solo entre líneas de la misma página, en la misma
posición y con el mismo papel en el párrafo. Los textos reales y la autocopia se cortan en páginas de 25 líneas.

| Texto (10.000 palabras) | Orden de la prueba 3 (bits) | Orden controlado (bits) | Sin parejas parecidas (bits) | Letras de contacto (bits) | Efecto de línea |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich A | −0,007 | 0,061 | 0,068 | 0,117 | 0,29 |
| Voynich B (2 ventanas) | −0,081 a 0,021 | 0,100-0,143 | 0,116-0,119 | 0,225-0,248 | 0,37-0,54 |
| Lenguas reales (25 textos) | 0,066-0,569 | 0,088-0,536 | 0,018-0,390 | 0,033-0,144 | 0,04-0,07 |
| Autocopia G4 (3 réplicas) | 0,007-0,020 | 0,009-0,013 | 0,010-0,015 | −0,002 a 0,001 | 0,06 |

- **Orden débil, no nulo.** El Voynich tiene algo de orden, en el extremo bajo de las lenguas (el mínimo es el persa
  de Hafez, 0,088) y muy por encima de la autocopia.
- **Dónde está.** En la última letra de una palabra y la primera de la siguiente. En las lenguas, el orden pesa
  1,8-7,9 veces lo que las letras de contacto; en el Voynich, 0,4-0,6 veces.
- **Escribas.** Los cinco escribas de Davis comparten el perfil (a 2.500 palabras la medida es ruidosa: 0,014-0,105).
- **Corrección.** La afirmación de la prueba 3 («el orden no lleva información») queda corregida en los informes.

## Decimoctava prueba: una copiadora con reglas de línea (2026-12-20)

Script: [analisis/prueba_copiadora_linea.py](analisis/prueba_copiadora_linea.py). Semilla 20261221.

A la autocopia G4 se le añadió una regla sin significado: para cada hueco escribe K candidatas y se queda con la que
mejor encaja por su primera letra (al principio de línea o tras la última letra de la palabra anterior) y por la
última (al final de la línea). Las tablas de letras salen de Voynich B.

| Texto | Repeticiones por mil | Inicio de línea | Final de línea | Orden controlado (bits) | Letras de contacto (bits) |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 8,0-9,9 | 0,37-0,54 | 0,14-0,25 | 0,096-0,139 | 0,223-0,249 |
| G4 | 11,5-12,4 | 0,03-0,08 | 0,03 | 0,009-0,015 | −0,001 a 0,002 |
| G4 + encaje, K = 4 | 10,1-13,0 | 0,41-0,45 | 0,12-0,15 | 0,014-0,019 | 0,122-0,141 |
| G4 + encaje, K = 6 | 12,2-14,0 | 0,48-0,51 | 0,13-0,16 | 0,021-0,027 | 0,143-0,170 |
| G4 + encaje, K = 8 | 76,0-94,4 | 0,55-0,57 | 0,19-0,32 | 0,152-0,356 | 0,251-0,347 |

Con K = 4-6 aparecen el efecto de línea y parte de las letras de contacto, pero no el orden. K = 8 alcanza el orden
porque degenera en repeticiones. La variante con un «núcleo» de 40 palabras favoritas no cambia el resultado.

## Decimonovena prueba: la clave en páginas apartadas (2026-12-20)

Script: [analisis/prueba_clave_apartada.py](analisis/prueba_clave_apartada.py). Semillas 20261210, 20261216 y 20261217.

Cada texto se parte en bloques alternos de 400 palabras: los pares sirven para ajustar la segmentación y la clave, y
los impares quedan apartados. Modelos turco (prueba 15) y alemánico (prueba 14). Medias por semilla.

| Modelo | Texto | Ajuste (%) | Apartada (%) | Apartada, estricto (%) | Apartada, 5+ letras (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Turco | Control cifrado | 57,2-62,9 | 59,7-64,2 | 52,9-57,8 | 33,7-38,8 |
| Turco | Voynich A | 24,9-26,4 | 24,1-27,7 | 17,6-18,4 | 0,0-0,3 |
| Turco | Voynich B | 26,0-32,1 | 25,7-31,9 | 17,9-25,0 | 0,2 |
| Turco | Voynich falso | 25,3-27,0 | 24,0-27,2 | 18,0-19,5 | 0,2-0,3 |
| Turco | Autocopia G4 | 19,2-23,6 | 17,4-21,0 | 13,1-15,6 | 0,1 |
| Alemánico | Control cifrado | 69,3-75,3 | 69,8-75,3 | 67,4-73,1 | 22,1-29,2 |
| Alemánico | Voynich A | 36,4-38,0 | 34,4-38,5 | 19,5-20,9 | 0,1-0,3 |
| Alemánico | Voynich B | 40,4-46,6 | 39,4-42,2 | 26,6-30,8 | 0,6-4,0 |
| Alemánico | Voynich falso | 36,3-37,3 | 35,1-37,0 | 23,0-26,8 | 0,2-0,9 |
| Alemánico | Autocopia G4 | 37,6-38,3 | 33,0-35,1 | 18,9-20,9 | 0,2-0,4 |

Sin indicios. La clave del Voynich se mantiene en la mitad apartada, pero igual que la de los textos sin
significado: el método acierta sobre todo cadenas cortas que existen en cualquier mitad. Solo el control acierta
palabras de cinco o más letras.

## Vigésima prueba: el Voynich barajado con otras lenguas (2026-12-20)

Script: [analisis/prueba_voynich_barajado.py](analisis/prueba_voynich_barajado.py), con la lengua como parámetro.

| Modelo | Control cifrado (%) | Voynich A (%) | A barajado (%) | Voynich B (%) | B barajado (%) | Pares en la lengua: control / Voynich (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Árabe medieval | 42,2-47,6 | 48,6-52,8 | 45,5-50,3 | 47,2-53,2 | 45,6-56,5 | 3,0-4,5 / 1,1-4,7 |
| Alemánico | 72,0-75,2 | 37,2-39,1 | 36,2-39,3 | 41,4-43,2 | 39,8-43,5 | 28,4-32,0 / 0,1-3,1 |
| Catalán medieval | 75,7-80,3 | 31,8-34,6 | 30,8-34,9 | 32,9-35,6 | 30,2-35,7 | 28,3-32,3 / 0,2-1,1 |

El orden no aporta nada. En 10 de 18 comparaciones el Voynich real queda dentro del rango de sus cuatro barajados;
por encima en 5 (0,1-3,8 puntos) y por debajo en 3 (0,2-1,1). De media, el real acierta 0,6 puntos más, menos de lo
que difieren entre sí los barajados (hasta 10,9). Con el árabe la medida de pares no distingue: el propio texto
árabe sin cifrar solo llega al 10,2 %.

## Vigesimoprimera prueba: otras transliteraciones (2026-12-20)

Script: [analisis/prueba_transliteraciones.py](analisis/prueba_transliteraciones.py). Semilla 20261222. Archivos
IT2a (Takahashi, EVA) y GC2a (Glen Claston, v101) de voynich.nu.

| Transliteración | Lengua | h2 (bits) | Repeticiones por mil | Palabras parecidas cerca | Orden controlado | Letras de contacto | Efecto de línea |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| ZL (EVA) | A | 2,14 | 8,4 | 1,39 | 0,061 | 0,116 | 0,29 |
| ZL (EVA) | B | 1,94-2,00 | 8,0-9,9 | 1,30-1,32 | 0,100-0,144 | 0,223-0,248 | 0,37-0,54 |
| Takahashi (EVA) | A | 2,13 | 9,6 | 1,41 | 0,042 | 0,090 | 0,29 |
| Takahashi (EVA) | B | 1,95-2,01 | 7,7-10,0 | 1,32-1,39 | 0,089-0,133 | 0,204-0,232 | 0,37-0,55 |
| Claston (v101) | A | 2,59 | 7,7 | 1,28 | 0,070 | 0,149 | 0,34 |
| Claston (v101) | B | 2,31-2,42 | 4,5-7,3 | 1,27-1,30 | 0,102-0,112 | 0,260-0,326 | 0,47-0,55 |

La huella se mantiene. Con v101 (unos 140 signos distintos por ventana, frente a 24 en EVA) la entropía sube,
pero sigue muy por debajo de las lenguas (3,0-3,6). El orden de la prueba 3 sale cercano a cero en las tres.

## Vigesimosegunda prueba: persa y chagatai (2026-12-20)

Scripts: [analisis/preparar_persa_chagatai.py](analisis/preparar_persa_chagatai.py),
[analisis/hipotesis_verbosa.py](analisis/hipotesis_verbosa.py) (`persa_medieval`, `chagatai`),
[analisis/prueba_alpino_diccionario_estricto.py](analisis/prueba_alpino_diccionario_estricto.py).

Textos: el *Golestán* de Saadi (1258) y el *Diván* de Hafez (h. 1340-1390), de Wikisource en persa; el *Gulistan
bit-Turki* de Sayf Sarayi (1391), en la edición de Davron (cirílico uzbeko, OCR de Internet Archive). El persa se
translitera con el esquema del árabe (پ→b, چ→j, ژ→z, گ→k, como en los manuscritos que no las distinguían). Los gazales
de Atayî se descargaron, pero dan solo 1.469 palabras y no se usan.

| Texto | h2 (bits) | Repeticiones por mil | Palabras parecidas cerca | Orden controlado | Letras de contacto | Efecto de línea |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Persa (Saadi) | 3,48 | 0,7 | 1,11 | 0,130 | 0,059 | 0,07 |
| Persa (Hafez) | 3,48 | 1,1 | 1,06 | 0,088 | 0,040 | 0,06 |
| Chagatai (Sayf Sarayi) | 3,32 | 0,3 | 1,64 | 0,202 | 0,049 | 0,06 |
| Voynich (A y B) | 1,94-2,14 | 8,4-9,9 | 1,32-1,40 | 0,061-0,143 | 0,117-0,248 | 0,29-0,54 |

| Modelo | Control (%) | Voynich A (%) | Voynich B (%) | Voynich falso (%) | Autocopia G4 (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Persa, todas | 72,0-76,4 | 46,6-48,9 | 42,9-45,0 | 38,4-41,0 | 46,0-51,7 |
| Persa, estricto | 65,3-69,5 | 41,0-41,8 | 37,9-38,1 | 32,0-35,1 | 39,6-43,4 |
| Chagatai, todas | 57,5-62,7 | 16,7-18,8 | 19,1-20,1 | 13,4-17,9 | 10,6-17,2 |
| Chagatai, estricto | 48,8-53,9 | 14,3-15,7 | 12,3-14,6 | 9,0-14,3 | 6,8-11,7 |

Sin indicios. El persa es la lengua con menos orden controlado y en eso se solapa con el Voynich, pero tiene entropía
alta, pocas repeticiones y letras de contacto débiles. Con el persa, el Voynich no supera a la autocopia; con el
chagatai, supera algo a los textos sin significado, como con otras lenguas, lejos del control. Límites: la edición de
Sayf Sarayi está abreviada y modernizada, y el texto es de OCR; las decisiones de transliteración del persa están
SIN VERIFICAR con especialistas.

## Vigesimotercera prueba: los dibujos del herbario y su texto (2026-12-20)

Script: [analisis/prueba_dibujos.py](analisis/prueba_dibujos.py). Semilla 20261223. Imágenes IIIF de Yale (Beinecke
MS 408) a 500 px en `datos/raw/beinecke/herbario_500/`, con inventario y SHA-256.

Rasgos de cada dibujo: histograma de tono de los píxeles pintados (relativo al pergamino de la página), fracción
pintada y mapas de 6 × 6 del verde y del resto de colores. Texto: tf-idf de las palabras de la página. Correlación de
Spearman entre las dos matrices de parecido, con 2.000 permutaciones.

| Contraste | Parejas | rho | Nulo: media | Nulo: p95 | p |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Todas las parejas | 7.021 | 0,065 | 0,000 | 0,019 | < 0,001 |
| Todas; nulo dentro de la lengua de Currier | 7.021 | 0,065 | 0,040 | 0,056 | 0,010 |
| Misma lengua, distinto cuadernillo; nulo dentro de la lengua | 3.866 | 0,028 | 0,017 | 0,043 | 0,252 |
| Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba | 3.866 | 0,028 | 0,019 | 0,045 | 0,303 |

Sin relación detectable. La correlación bruta se explica porque las páginas del mismo cuadernillo se parecen en el
dibujo y en el texto (ambas comprobaciones, p < 0,001). Control positivo: si el 2, 5 o 10 % de las palabras dependiera
de grupos de dibujos, se detecta en 5 de 5 réplicas (rho 0,057, 0,108 y 0,166). Límite: los rasgos son toscos y el
control positivo supone que el texto depende de esos mismos rasgos.

## Vigesimocuarta prueba: un generador al estilo de Bouchard (2026-12-20)

Script: [analisis/prueba_generador_bouchard.py](analisis/prueba_generador_bouchard.py). Semilla 20261224.

Reimplementación desde la descripción publicada de Alex Bouchard (seis gestos: copiar de la página o de una reserva,
retocar, seguir copiando la palabra siguiente, concordar con la anterior, cortar y marcar la línea). Su repositorio no
declara licencia, así que no se usó ni se copió su código; la equivalencia con su generador está SIN VERIFICAR. Misma
maqueta de páginas y líneas que Voynich B.

| Texto | Repeticiones por mil | Palabras parecidas cerca | Inicio de línea | Orden controlado | Letras de contacto | Parejas repetidas en la página (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 8,0-9,9 | 1,33 | 0,37-0,54 | 0,097-0,149 | 0,223-0,249 | 1,6-2,4 |
| Autocopia G4 | 10,4-13,3 | 1,06-1,20 | 0,05-0,10 | 0,009-0,016 | −0,002 a 0,003 | 1,2-1,4 |
| Seis gestos | 33,3-40,4 | 3,14-3,83 | 0,25-0,35 | 0,082-0,097 | 0,088-0,122 | 5,7-7,2 |
| v3 (cadena de letras) | 31,2-33,5 | 2,21-2,86 | 0,24-0,33 | 0,083-0,110 | 0,107-0,137 | 5,3-6,1 |
| Seis gestos, vecina 0,8 % | 17,6-20,7 | 2,65-3,54 | 0,22-0,31 | 0,068-0,076 | 0,090-0,113 | 6,3-7,5 |
| … y sin copiar tramos | 14,2-20,7 | 2,57-3,46 | 0,23-0,33 | 0,009-0,037 | 0,069-0,096 | 3,3-5,3 |

Imita el orden, pero deja huella. Es el primer generador sin significado que alcanza el orden controlado del Voynich,
y lo hace copiando tramos de dos o tres palabras: sin ese gesto, el orden cae. Pero repite en la página tres veces
más parejas de palabras que el Voynich B (en el Voynich A, 0,57 %; en 24 textos reales, 1,2-10,1 %, con el latín
de César y el persa en el extremo bajo, según [analisis/prueba_pares_repetidos.py](analisis/prueba_pares_repetidos.py)),
repite palabras seguidas cuatro veces más y sus letras son menos previsibles (h2 = 2,44-2,55 frente a 1,94-2,00).

## Vigesimoquinta prueba: ¿espacios falsos? (2026-12-20)

Script: [analisis/prueba_espacios_falsos.py](analisis/prueba_espacios_falsos.py). Semilla 20261225.

Si los espacios del Voynich cortaran unidades más largas por dentro, la dependencia entre letras de una misma palabra
quedaría a los dos lados del espacio. Se cambiaron de sitio los espacios de nueve lenguas reales: E1, todos al azar
con las longitudes de Voynich B; E2, la mitad de los espacios quitados y cortes al azar dentro de las palabras; E3,
grupos de una a tres sílabas aproximadas.

| Texto (9 lenguas) | h2 (bits) | Repeticiones por mil | Efecto de línea | Orden controlado | Letras de contacto |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (A y B) | 1,94-2,14 | 8,0-9,9 | 0,29-0,54 | 0,062-0,142 | 0,116-0,249 |
| Texto original | 2,98-3,57 | 0,0-6,5 | 0,05-0,07 | 0,124-0,577 | 0,036-0,142 |
| E1: espacios al azar | 3,44-3,87 | 0,0-0,1 | 0,05-0,08 | 0,000-0,003 | 0,262-0,699 |
| E2: la mitad de los espacios | 3,32-3,71 | 1,6-5,2 | 0,03-0,07 | 0,173-0,352 | 0,158-0,476 |
| E3: grupos de sílabas | 3,24-3,88 | 0,0-0,8 | 0,04-0,07 | 0,002-0,048 | 0,286-0,511 |

**Explica las letras de contacto, no la forma.** Con espacios falsos, las letras de contacto suben y el orden entre
«palabras» cae, como en el Voynich; una mezcla de espacios verdaderos y falsos podría dar su perfil. Pero la entropía
sigue siendo de lengua y no aparecen repeticiones, agrupación ni efecto de línea.

## Vigesimosexta prueba: un generador combinado (2026-12-20)

Script: [analisis/prueba_generador_combinado.py](analisis/prueba_generador_combinado.py). Semilla 20261226.

Autocopia G4 + regla de encaje de la prueba 18 + el gesto de Bouchard de seguir copiando la palabra siguiente de la
fuente, retocada con cierta probabilidad. Tres réplicas por variante (exploración declarada, no ajuste).

| Texto | Repeticiones por mil | h2 (bits) | Efecto de línea | Orden controlado | Letras de contacto | Parejas repetidas en la página (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 8,0-9,9 | 1,94-2,00 | 0,37-0,54 | 0,100-0,149 | 0,225-0,249 | 1,6-2,4 |
| Voynich A | 8,4 | 2,14 | 0,29 | 0,059 | 0,116 | 0,6 |
| Seguir 0,30, copia exacta | 11,3-28,0 | 2,31-2,47 | 0,26-0,34 | 0,272-0,281 | 0,099-0,127 | 10,5-13,4 |
| Seguir 0,30, retocada la mitad | 9,4-12,3 | 2,44-2,48 | 0,31-0,33 | 0,129-0,139 | 0,115-0,120 | 5,6-5,8 |
| Seguir 0,45, retocada el 75 % | 6,7-8,6 | 2,48-2,50 | 0,23-0,24 | 0,088-0,099 | 0,090-0,102 | 3,8-4,1 |
| Seguir 0,17, retocada la mitad | 11,1-11,3 | 2,43-2,48 | 0,34-0,38 | 0,073-0,081 | 0,119-0,128 | 3,6-4,0 |
| Seguir 0,30, siempre retocada | 8,2-9,6 | 2,45-2,47 | 0,30-0,32 | 0,020-0,028 | 0,098-0,111 | 1,2-1,6 |

**No hay un punto que encaje.** El orden solo sale de copiar parejas exactas: con orden como el del Voynich B (0,10
bits o más), el generador repite al menos el 3,8 % de las parejas en la página (Voynich B, 1,6-2,4 %); si se retoca
siempre, las parejas quedan como en el Voynich, pero el orden desaparece. La entropía no baja de 2,3-2,5 bits y las
letras de contacto se quedan en la mitad de las del Voynich B. Una réplica de G4 + encaje degeneró en repeticiones,
como en la prueba 18. Al añadir las variantes intermedias, las filas anteriores solo cambiaron en el decimoquinto
decimal.

## Vigesimoséptima prueba: la línea como unidad (2026-12-20)

Script: [analisis/prueba_lineas.py](analisis/prueba_lineas.py). Semilla 20261227.

Para líneas seguidas de la misma página y párrafo: dependencia entre el final de una línea y el principio de la
siguiente («cruce»), con un barajado de las primeras palabras dentro de la página, y como control las letras de
contacto de la primera y la última pareja de cada línea.

| Texto | Contacto dentro de la línea | Primera pareja | Última pareja | Cruce, letras | Cruce, palabras | Parecido de líneas vecinas |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich A | 0,117 | 0,121 | 0,120 | −0,004 | −0,009 | 1,11 |
| Voynich B | 0,223-0,248 | 0,244-0,296 | 0,248-0,264 | −0,012 a −0,008 | 0,005-0,011 | 1,34 |
| Lenguas reales (25) | 0,033-0,140 | 0,013-0,141 | 0,006-0,115 | −0,011 a 0,150 | 0,004-0,199 | 0,98-2,05 |
| Autocopia G4 | −0,003 a 0,000 | −0,009 a 0,003 | −0,018 a −0,005 | 0,011-0,035 | 0,055-0,079 | 4,75-5,37 |
| G4 + encaje (prueba 18) | 0,118-0,130 | 0,112-0,160 | 0,063-0,115 | −0,013 a 0,002 | 0,058-0,070 | 4,91-5,38 |
| Seis gestos (prueba 24) | 0,094-0,113 | 0,079-0,105 | 0,071-0,136 | −0,011 a −0,002 | −0,002 a 0,000 | 1,36-1,42 |

**Cada línea es una unidad.** En el Voynich, la dependencia entre palabras vecinas es la más fuerte de todos los textos
dentro de la línea, también en sus extremos, pero no cruza el salto de línea. En las 25 lenguas cruza, en letras o
en palabras (las excepciones parciales, el árabe de Ibn Battuta en letras y el persa en palabras, tienen poca
dependencia también dentro de la línea). Las líneas vecinas se parecen en vocabulario como en las lenguas, no como en
G4. Límite: la regla de encaje y el generador de seis gestos también tienen cruce nulo, así que este rasgo no
distingue un texto sin significado de un cifrado que trate cada línea por separado.

## Vigesimoctava prueba: el cifrado Naibbe (2026-12-20)

Script: [analisis/prueba_naibbe.py](analisis/prueba_naibbe.py). Semilla 20261228. Fuente: Greshko, M. A. (2025). *The
Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext*.
Cryptologia. https://doi.org/10.1080/01611194.2025.2566408. El artículo no se pudo leer (la editorial bloquea el
acceso automático, HTTP 403); el procedimiento se reimplementó desde el código publicado por el autor
(`greshko/naibbe-cipher`, licencia MIT modificada) y se usan sus tablas sin cambios.

| Texto | Vocabulario | h2 | Repeticiones por mil | Palabras parecidas | Efecto de línea | Orden controlado | Contacto |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 1,94-2,00 | 8,0-9,9 | 1,31 | 0,37-0,54 | 0,097-0,141 | 0,223-0,249 |
| Voynich A | 2.966 | 2,14 | 8,4 | 1,39 | 0,29 | 0,063 | 0,118 |
| Cifrados del autor (4) | 2.979-3.043 | 2,06-2,09 | 1,2-1,5 | 0,96-1,02 | 0,03-0,05 | 0,025-0,039 | −0,001 a 0,006 |
| Naibbe, latín (César, Plinio) | 3.000-3.089 | 2,08-2,10 | 1,0-2,3 | 0,96-1,01 | 0,02-0,05 | 0,029-0,046 | 0,002-0,005 |
| Naibbe, italiano (Dante, Boccaccio) | 2.906-3.003 | 2,10-2,11 | 0,9-2,8 | 0,92-1,03 | 0,03-0,05 | 0,027-0,047 | 0,000-0,004 |
| Naibbe reespaciado | 3.157-3.326 | 2,11-2,14 | 0,9-2,4 | 0,90-1,01 | 0,03-0,06 | 0,021-0,051 | −0,001 a 0,006 |

**Reproduce la forma, no la secuencia.** La reimplementación da las mismas cifras que los cifrados del propio autor.
Vocabulario, longitud y entropía como las del Voynich; pero pocas repeticiones, sin agrupación de palabras parecidas,
sin efecto de línea ni letras de contacto, y un orden menor que desaparece sin las parejas parecidas.

## Vigesimonovena prueba: latín medieval con sus abreviaturas (2026-12-20)

Script: [analisis/prueba_latin_abreviado.py](analisis/prueba_latin_abreviado.py). Semilla 20261229. Datos: CREMMA
Medii Aevi (HTR-United, CC BY 4.0), 121 páginas de 18 manuscritos latinos de los siglos XII-XVI, transcripción
grafemática con abreviaturas y líneas originales.

| Texto | Signos | h2 | Repeticiones por mil | Inicio de línea | Final de línea | Contacto | Cruce de línea |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 22-24 | 1,94-2,00 | 8,0-9,9 | 0,37-0,54 | 0,14-0,25 | 0,22-0,25 | −0,007 a −0,006 |
| Voynich A | 24 | 2,14 | 8,4 | 0,29 | 0,24 | 0,12 | −0,007 |
| Latín abreviado, líneas reales (5 ventanas) | 180-269 | 3,66-3,85 | 0,7-1,0 | 0,15-0,24 | 0,16-0,21 | 0,08-0,35 | 0,039-0,095 |
| Mismas palabras, líneas recortadas | 178-267 | 3,66-3,84 | 0,7-1,0 | 0,08-0,11 | 0,08-0,11 | 0,08-0,32 | 0,046-0,167 |
| Solo médicos, líneas reales | 207 | 3,85 | 1,1 | 0,18 | 0,22 | 0,14 | 0,115 |
| César, edición moderna | 23 | 3,29 | 0,0 | 0,07 | 0,05 | 0,03 | 0,011 |

**Sin indicios, pero explica parte del efecto de línea.** Abreviar no acerca el latín al Voynich: con tantos signos
la entropía sube y casi no hay repeticiones. Pero las líneas reales de un manuscrito sí tienen efecto de línea (0,15-0,24
frente a 0,08-0,11 recortadas): parte del efecto del Voynich es normal en un manuscrito. Lo que no es normal es que no
cruce el salto: en el latín medieval la dependencia sí cruza (0,04-0,12 bits). Límite: 18 manuscritos con pocas
páginas cada uno; el efecto de línea del latín incluye palabras partidas que la transcripción no siempre marca.

## Trigésima prueba: ¿son las etiquetas del zodíaco un calendario? (2026-12-20)

Script: [analisis/prueba_zodiaco.py](analisis/prueba_zodiaco.py). Semilla 20261230.

| Signo | Piscis | Aries | Tauro | Géminis | Cáncer | Leo | Virgo | Libra | Escorpio | Sagitario |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Figuras con etiqueta | 29 | 30 | 30 | 29 | 29 | 29 | 30 | 27 | 30 | 29 |

| Medida | Real | Nulo: media | Nulo: extremo | p | Detectado |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Etiquetas con una igual o casi igual en otro mes (%) | 55,5 | 73,5 | 78,1 (p95) | 1,00 | — |
| Desfase de posición entre parejas parecidas | 0,337 | 0,344 | 0,318 (p5) | 0,35 | — |
| Control: calendario en el 100 % de los días | 0,092 | 0,345 | 0,332 | < 0,01 | 5 / 5 |
| Control: calendario en el 50 % de los días | 0,168 | 0,345 | 0,327 | < 0,01 | 5 / 5 |
| Control: calendario en el 25 % de los días | 0,205 | 0,345 | 0,322 | < 0,01 | 5 / 5 |

**No es un calendario numerado.** Las 27-30 figuras por signo encajan con los días de un mes, pero las etiquetas no
se repiten entre meses más que palabras al azar del texto de los anillos, ni las parecidas ocupan la misma posición.
La prueba detecta un calendario aunque solo una cuarta parte de los días lleve la misma etiqueta. Límite: no descarta
un calendario de santos (cada día con un nombre distinto), y el orden de la transliteración puede no ser el de los días.

## Trigésima primera prueba: un cifrado que reinicia la clave en cada línea (2026-12-20)

Script: [analisis/prueba_clave_por_linea.py](analisis/prueba_clave_por_linea.py). Semilla 20261231. Datos:
`resultados/prueba_clave_por_linea.csv`.

La prueba 27 mostró que la dependencia entre palabras vecinas se corta en cada salto de línea. Un cifrado lo produciría
si cada palabra se cifrara según la anterior (autoclave) y la clave volviera al principio en cada línea. Todos estos
cifrados reinician la clave al empezar la línea; el texto llano (César y Dante) sigue de una línea a la siguiente.

- C1, alfabeto por posición: tres alfabetos de sustitución según el lugar de la palabra en la línea (clave progresiva).
- C2, autoclave palabra a palabra: el alfabeto lo decide la última letra de la palabra cifrada anterior.
- N0, Naibbe original con naipes (referencia, prueba 28).
- N1, Naibbe con autoclave: la tabla de cada trozo la decide el último signo de la palabra cifrada anterior; tabla alfa al
  empezar la línea.
- N2, Naibbe con clave por posición: seis tablas según el lugar en la línea.
- N3, autoclave solo al principio de la palabra (letra suelta o prefijo); el sufijo sale de un naipe. Se añadió después
  de ver N1, que tenía poco vocabulario: exploración declarada, no ajuste.

| Texto (3 réplicas) | Vocabulario | h2 | Repeticiones por mil | Palabras parecidas | Orden controlado | Contacto |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (A y B) | 2.307-2.966 | 1,94-2,14 | 8,0-9,9 | 1,32-1,38 | 0,06-0,14 | 0,12-0,25 |
| Texto llano | 2.723-3.393 | 3,10-3,29 | 0,0-0,4 | 0,97-1,00 | 0,18-0,26 | 0,03-0,14 |
| C1 alfabeto por posición | 3.754-4.760 | 3,68-3,83 | 0,0-1,7 | 0,96-1,05 | 0,07-0,16 | 0,04-0,15 |
| C2 autoclave palabra a palabra | 3.353-4.692 | 3,48-3,81 | 0,0-2,3 | 0,96-1,10 | 0,09-0,22 | 0,24-0,37 |
| N0 Naibbe con naipes | 2.926-3.060 | 2,07-2,10 | 1,8-2,2 | 0,96-1,02 | 0,03-0,05 | 0,00-0,01 |
| N1 Naibbe con autoclave | 702-1.440 | 1,83-1,99 | 2,9-6,9 | 0,96-1,04 | 0,50-0,62 | 0,19-0,34 |
| N2 Naibbe, clave por posición | 1.069-1.381 | 2,06-2,16 | 0,2-2,4 | 0,97-1,00 | 0,18-0,25 | 0,00-0,03 |
| N3 autoclave al principio de la palabra | 2.143-2.582 | 1,96-2,10 | 1,8-3,8 | 0,95-1,00 | 0,32-0,36 | 0,30-0,40 |

| Texto (3 réplicas) | Inicio de línea | Final de línea | Cruce de línea, letras | Cruce de línea, palabras |
|:--:|:--:|:--:|:--:|:--:|
| Voynich (A y B) | 0,29-0,54 | 0,14-0,25 | −0,010 a −0,003 | −0,008 a 0,006 |
| Texto llano | 0,04 | 0,04 | 0,018-0,108 | 0,024-0,078 |
| C1 alfabeto por posición | 0,20-0,29 | 0,05-0,09 | 0,008-0,071 | 0,007-0,025 |
| C2 autoclave palabra a palabra | 0,16-0,32 | 0,05-0,11 | −0,001 a 0,128 | 0,011-0,052 |
| N0 Naibbe con naipes | 0,03-0,06 | 0,03-0,04 | −0,010 a 0,017 | 0,001-0,028 |
| N1 Naibbe con autoclave | 0,11-0,31 | 0,02-0,05 | −0,006 a 0,014 | 0,075-0,131 |
| N2 Naibbe, clave por posición | 0,18-0,53 | 0,02-0,06 | −0,003 a 0,025 | 0,034-0,081 |
| N3 autoclave al principio de la palabra | 0,17-0,40 | 0,01-0,05 | −0,017 a 0,033 | 0,017-0,040 |

**Explica la línea como unidad, no el resto.** N3 es el primer cifrado probado que da a la vez la forma de las palabras
(vocabulario y entropía), letras de contacto fuertes dentro de la línea y casi ninguna dependencia en el salto de línea
(en letras). Pero repite poco las palabras, no agrupa palabras parecidas, no marca el final de la línea y tiene
demasiado orden entre palabras (0,32-0,36 bits, frente a 0,06-0,14); como el texto llano sigue de una línea a otra,
algo cruza aún el salto en palabras completas. Las claves por posición o por lo ya cifrado están documentadas después
del pergamino (Alberti 1467, Tritemio 1508, Cardano 1550: fechas de referencia general, NO VERIFICADAS en esta sesión).
La regla de autoclave y el reparto de signos entre tablas son nuestros; otra regla podría dar otras cifras.

## Trigésima segunda prueba: autoclave por línea con autocopia (2026-12-20)

Script: [analisis/prueba_autoclave_autocopia.py](analisis/prueba_autoclave_autocopia.py). Semilla 20261232. Datos:
`resultados/prueba_autoclave_autocopia.csv`.

El cifrado N3 de la prueba 31 y la autocopia fallan en rasgos opuestos. Se combinan como lo haría un escriba que
intercala nulas (palabras sin valor) copiadas de lo ya escrito: antes de cada palabra, con probabilidad «nulas», escribe
una copia con las reglas de G4 (prueba 5) en lugar de la palabra cifrada siguiente. La autoclave sigue con lo escrito,
nulas incluidas, y vuelve a la tabla alfa al empezar la línea. Se prueban 0, 25, 40 y 55 % de nulas (en G4 se copia el
55 %; exploración declarada, no ajuste). César y Dante, tres réplicas.

| Texto | Vocabulario | h2 | Repeticiones por mil | Palabras parecidas | Parejas repetidas (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (A y B) | 2.307-2.966 | 1,94-2,14 | 8,0-9,9 | 1,31-1,36 | 0,6-2,4 |
| Autocopia G4, sin cifrado | 2.722-2.845 | 2,39-2,41 | 9,6-10,4 | 1,13-1,19 | 1,1-1,4 |
| Nulas 0 % (N3) | 1.751-2.749 | 1,91-2,09 | 1,9-5,8 | 0,97-1,03 | 1,3-2,8 |
| Nulas 25 % | 1.738-2.513 | 1,96-2,12 | 5,2-10,4 | 0,98-1,07 | 1,1-2,2 |
| Nulas 40 % | 1.668-2.429 | 1,97-2,14 | 8,2-13,5 | 0,99-1,04 | 1,1-2,3 |
| Nulas 55 % | 1.692-2.130 | 2,04-2,16 | 12,8-19,5 | 1,02-1,14 | 1,7-2,5 |

| Texto | Orden controlado | Contacto | Inicio de línea | Final de línea | Cruce, letras | Cruce, palabras |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (A y B) | 0,06-0,14 | 0,12-0,25 | 0,29-0,54 | 0,14-0,25 | −0,011 a −0,002 | −0,009 a 0,006 |
| Autocopia G4, sin cifrado | 0,01 | 0,00 | 0,05-0,09 | 0,03-0,05 | −0,010 a 0,008 | 0,062-0,070 |
| Nulas 0 % (N3) | 0,31-0,37 | 0,16-0,33 | 0,06-0,43 | 0,03-0,05 | −0,006 a 0,018 | 0,026-0,049 |
| Nulas 25 % | 0,13-0,18 | 0,07-0,17 | 0,06-0,37 | 0,02-0,05 | −0,003 a 0,016 | −0,002 a 0,041 |
| Nulas 40 % | 0,09-0,12 | 0,05-0,11 | 0,07-0,32 | 0,02-0,05 | −0,007 a 0,013 | 0,010-0,057 |
| Nulas 55 % | 0,05-0,08 | 0,02-0,06 | 0,10-0,29 | 0,02-0,05 | −0,007 a 0,010 | 0,031-0,058 |

**Se acerca más, pero las nulas diluyen las letras de contacto.** Con un 40 % de nulas, la entropía, las repeticiones,
el orden entre palabras, las parejas repetidas y el corte de las letras en el salto de línea caen a la vez cerca de los
del Voynich, algo que no lograba ningún sistema anterior. Pero las nulas diluyen igual el contacto que el orden (0,05-0,11
bits, frente a 0,22-0,25 en Voynich B; en el Voynich el contacto vale entre 1,5 y 2,5 veces el orden), las palabras
parecidas no se agrupan, el final de línea no se marca y algo del texto llano cruza todavía el salto en palabras
completas. Límite: el lector tendría que reconocer las nulas, y aquí nada las distingue; hacerlas encajar con la palabra
anterior (como en la prueba 18) subiría el contacto, pero sería ya un ajuste a las cifras del Voynich.

## Trigésima tercera prueba: texto llano de entradas cortas (2026-12-20)

Script: [analisis/prueba_entradas_cortas.py](analisis/prueba_entradas_cortas.py). Semilla 20261233. Datos: `resultados/prueba_entradas_cortas.csv`.

En las pruebas 31 y 32 algo del texto llano cruzaba todavía el salto de línea. Si el texto llano fuera una lista de
entradas cortas e independientes (recetas, nombres de plantas), cada una en su línea, ese cruce desaparecería. Texto
llano: los cinco manuscritos médicos de CREMMA (prueba 29), con sus abreviaturas, sin las marcas y con los signos
especiales escritos con letras (⁊ et, ꝑ per, ꝓ pro, ꝯ con, ꝰ us, ꝵ rum...). Los puntos del copista (. : ¶) lo cortan en
3.061 segmentos (mediana, cuatro palabras). Se cifra con el motor común de las pruebas 33-38
([analisis/escriba_cifrador.py](analisis/escriba_cifrador.py)): N3 + 40 % de nulas copiadas (prueba 32). Ocho cortes de
línea: V0 texto seguido; V1 corte solo entre palabras; V2 cada segmento en línea nueva; V3 un segmento por línea; V4 como
V3 con los segmentos barajados; V5 solo los 1.185 segmentos de 12 letras o menos, en orden; V6 como V5, barajados; V7 como
V6 sin nulas (con dos copias de los segmentos para llegar al tamaño). Ventanas de 6.000 palabras, también en el Voynich
(los segmentos cortos no dan para 10.000); cinco réplicas.

| Texto (5 réplicas) | Palabras por línea | Inicio de línea | Final de línea | Contacto | Orden controlado | Cruce, palabras |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B (ventanas de 6.000) | 8,5-9,9 | 0,36-0,55 | 0,16-0,24 | 0,21-0,24 | 0,08-0,12 | −0,002 a 0,006 |
| Voynich A | 6,6 | 0,33 | 0,25 | 0,12 | 0,06 | −0,011 |
| V0 | 9,3-9,5 | 0,05-0,25 | 0,03-0,06 | 0,06-0,14 | 0,07-0,11 | 0,016-0,064 |
| V1 | 12,4-12,5 | 0,20-0,37 | 0,06-0,09 | 0,07-0,13 | 0,10-0,13 | −0,034 a 0,037 |
| V2 | 7,8-7,9 | 0,09-0,31 | 0,03-0,05 | 0,06-0,10 | 0,07-0,10 | 0,004-0,083 |
| V3 | 24,5-25,5 | 0,17-0,36 | 0,07-0,15 | 0,08-0,12 | 0,07-0,11 | −0,018 a 0,111 |
| V4 | 25,0-32,6 | 0,24-0,34 | 0,07-0,10 | 0,08-0,12 | 0,07-0,11 | −0,010 a 0,008 |
| V5 | 6,5-6,7 | 0,11-0,29 | 0,06-0,10 | 0,02-0,12 | 0,06-0,10 | −0,004 a 0,059 |
| V6 | 6,3-6,4 | 0,17-0,33 | 0,05-0,07 | 0,06-0,09 | 0,06-0,11 | 0,005-0,048 |
| V7 | 3,7 | 0,21-0,47 | 0,06-0,09 | 0,24-0,34 | 0,21-0,23 | −0,033 a 0,010 |

**El cruce entre líneas desaparece; el resto no cambia.** Con los segmentos barajados, el cruce en palabras completas baja
al nivel del Voynich, y sin nulas desaparece del todo: parte del cruce venía de las nulas copiadas de la línea de arriba.
Un segmento por línea sube algo el efecto de inicio de línea, pero no hasta el del Voynich, y el final de línea sigue sin
marcarse. Los segmentos medios dan líneas de 25 palabras: hacen falta entradas de dos o tres palabras.

## Trigésima cuarta prueba: tres gestos del escriba (2026-12-20)

Script: [analisis/prueba_mecanismos_escriba.py](analisis/prueba_mecanismos_escriba.py). Semilla 20261234. Datos: `resultados/prueba_mecanismos_escriba.csv`.

A la prueba 32 le faltaban el final de línea marcado, letras de contacto sin diluir y la agrupación de palabras
parecidas. Un gesto para cada una: **abreviar** (la mitad de las veces, la última palabra de la línea pierde su último
signo y lleva una marca fija de la clave, como hacían los copistas al llegar al margen); **encaje** (las nulas también
obedecen a la autoclave: de hasta cuatro copias, el escriba se queda con la primera que empieza por un signo que la tabla
vigente podría producir; la regla sale del cifrado, no del Voynich); **local** (nulas copiadas de las 8 palabras
anteriores, retocadas la mitad de las veces); **todo** (los tres). César y Dante, tres réplicas.

| Texto (César y Dante, 3 réplicas) | Vocabulario | h2 | Repeticiones por mil | Palabras parecidas | Final de línea | Contacto | Orden controlado |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 1,94-2,00 | 8,0-9,9 | 1,30-1,33 | 0,14-0,25 | 0,22-0,25 | 0,10-0,14 |
| Voynich A | 2.966 | 2,14 | 8,4 | 1,39 | 0,24 | 0,12 | 0,06 |
| base | 2.149-2.503 | 2,07-2,19 | 6,9-9,7 | 1,00-1,10 | 0,02-0,04 | 0,09-0,13 | 0,08 |
| abreviar | 2.417-2.746 | 2,15-2,21 | 6,4-8,5 | 0,98-1,11 | 0,41-0,49 | 0,10-0,13 | 0,08-0,11 |
| encaje | 2.135-2.423 | 2,07-2,15 | 7,5-10,5 | 0,99-1,06 | 0,02-0,04 | 0,15-0,20 | 0,08-0,10 |
| local | 2.804-3.124 | 2,16-2,24 | 32,3-37,5 | 1,71-2,37 | 0,02-0,05 | 0,10-0,14 | 0,10-0,12 |
| todo | 3.036-3.331 | 2,19-2,26 | 30,3-35,2 | 1,83-2,47 | 0,37-0,47 | 0,16-0,21 | 0,11-0,13 |

**Cada gesto arregla su rasgo, pero se pasa.** Abreviar marca el final de línea (0,41-0,49, más que el Voynich); el
encaje devuelve las letras de contacto (0,15-0,20); la copia local agrupa las palabras parecidas (1,7-2,4), pero dispara
las repeticiones (32-38 por mil). Las cantidades hay que ajustarlas (prueba 36).

## Trigésima quinta prueba: galimatías escrito por personas (2026-12-20)

Script: [analisis/prueba_galimatias_humano.py](analisis/prueba_galimatias_humano.py). Semilla 20261235. Datos: `resultados/prueba_galimatias_humano.csv`.

Gaskell y Bowern (2022) pidieron a voluntarios que escribieran a mano texto sin sentido. Sus 38 transcripciones (79-640
palabras cada una, con sus líneas; vienen en el repositorio de Naibbe) se miden como el Voynich. Cada texto es una
página, para que los barajados solo mezclen palabras de la misma persona; juntos forman una ventana de unas 10.000
palabras de 38 manos. Con 20-40 líneas por texto, el efecto de línea sale alto por azar, así que texto a texto se da el
exceso sobre el mismo cálculo con las palabras barajadas dentro de cada línea (media de 20), y el Voynich se mide igual
en trozos del mismo tamaño.

| Texto | Vocabulario | h2 | Repeticiones por mil | Palabras parecidas | Orden controlado | Contacto |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 1,94-2,00 | 8,0-9,9 | 1,30-1,32 | 0,10-0,14 | 0,22-0,25 |
| Voynich A | 2.966 | 2,14 | 8,4 | 1,38 | 0,06 | 0,12 |
| Galimatías humano (38 textos juntos) | 6.848 | 3,98 | 5,0 | 1,89 | 0,04 | 0,01 |

| Muestra | Trozos | Inicio de línea (ajustado) | Final de línea (ajustado) |
|:--:|:--:|:--:|:--:|
| Voynich B, trozos de unas 270 palabras | 84 | 0,30 | 0,10 |
| Voynich A, trozos de unas 270 palabras | 41 | 0,21 | 0,14 |
| Galimatías humano, mediana texto a texto | 36 | 0,03 | 0,04 |

**No tiene los rasgos de línea del Voynich.** Descontado el azar, el galimatías humano no tiene efecto de inicio ni de
final de línea, tampoco letras de contacto (mediana 0,06 bits por texto), y su entropía es la de una lengua (h2 mediana
3,09 por texto). Si el Voynich fuera galimatías, no sería uno espontáneo como estos: haría falta un procedimiento.
Fuente: Gaskell, D. E. y Bowern, C. L. (2022). Gibberish after all? Voynichese is statistically similar to
human-produced samples of meaningless text. *CEUR Workshop Proceedings*, International Conference on the Voynich
Manuscript 2022, Universidad de Malta (los datos se usan bajo la licencia MIT modificada, que obliga a citarlo). Límite:
voluntarios de hoy y textos cortos.

## Trigésima sexta prueba: tablero conjunto y búsqueda de parámetros (2026-12-20)

Script: [analisis/prueba_tablero_busqueda.py](analisis/prueba_tablero_busqueda.py). Semilla 20261236. Datos: `resultados/prueba_tablero_bandas.csv`, `prueba_tablero_sistemas.csv`, `prueba_busqueda_sorteos.csv` y `prueba_busqueda_comprobacion.csv`.

Para doce rasgos a la vez, la banda del Voynich va de la ventana más baja a la más alta de A y B (10.000 palabras),
ampliada en dos desviaciones típicas del ruido de muestreo (40 muestras de Voynich B con páginas al azar). El tablero
cuenta cuántos rasgos caen dentro para cada sistema ya medido (pruebas 26, 28, 31, 32 y 34). Después, una búsqueda: 300
sorteos de los ocho parámetros del escriba de las pruebas 32-34 sobre César y 100 variaciones de las diez mejores;
distancia, cuánto se sale cada rasgo en anchos de banda. Comprobación: las cinco mejores, tres réplicas con César y tres
con Dante, con semillas nuevas. (Una primera versión, con bandas sacadas solo de las muestras al azar de B, daba bandas
tan estrechas que Voynich A quedaba fuera en 8 de 12 rasgos; se cambió antes de la búsqueda.)

| Rasgo | Límite inferior | Mediana | Límite superior |
|:--:|:--:|:--:|:--:|
| Vocabulario | 2.140,6 | 2.822,0 | 3.132,4 |
| Longitud media | 4,716 | 4,955 | 5,238 |
| h2 | 1,897 | 2,002 | 2,179 |
| Repeticiones por mil | 6,56 | 8,40 | 11,34 |
| Palabras parecidas | 1,275 | 1,340 | 1,404 |
| Inicio de línea | 0,243 | 0,374 | 0,584 |
| Final de línea | 0,105 | 0,243 | 0,284 |
| Orden controlado | 0,040 | 0,096 | 0,169 |
| Contacto | 0,094 | 0,223 | 0,271 |
| Parejas repetidas (%) | 0,14 | 1,61 | 2,81 |
| Cruce, letras | −0,0323 | −0,0053 | 0,0214 |
| Cruce, palabras | −0,0251 | 0,0050 | 0,0224 |

| Prueba | Sistema | Rasgos dentro (media) | Máximo | Siempre fuera |
|:--:|:--:|:--:|:--:|:--:|
| 34 | encaje | 8,5 / 12 | 10 | Palabras parecidas, Final de línea |
| 34 | abreviar | 8,2 / 12 | 10 | Palabras parecidas, Final de línea |
| 34 | base | 7,8 / 12 | 9 | Palabras parecidas, Final de línea, Cruce, palabras |
| 26 | Combinado: seguir 0,17, siempre retocada | 7,3 / 10 | 8 | h2, Orden controlado |
| 26 | Combinado: seguir 0,17, retocada la mitad | 7,3 / 10 | 8 | h2, Parejas repetidas (%) |
| 26 | Combinado: seguir 0,30, retocada la mitad | 7,3 / 10 | 8 | h2, Parejas repetidas (%) |
| 34 | local | 7,3 / 12 | 9 | Repeticiones por mil, Palabras parecidas, Final de línea |
| 32 | p_copia 0.25 | 7,0 / 12 | 8 | Palabras parecidas, Final de línea |
| 31 | N3 | 5,5 / 12 | 6 | Repeticiones por mil, Palabras parecidas, Final de línea, Orden controlado, Contacto |
| 32 | G4 | 5,0 / 12 | 5 | h2, Palabras parecidas, Inicio de línea, Final de línea, Orden controlado, Contacto, Cruce, palabras |
| 31 | C0 | 2,5 / 12 | 3 | Longitud media, h2, Repeticiones por mil, Palabras parecidas, Inicio de línea, Final de línea, Orden controlado, Cruce, palabras |

| Rasgo | Fuera de la banda en la comprobación (de 30) |
|:--:|:--:|
| Inicio de línea | 17 |
| Longitud media | 16 |
| Palabras parecidas | 16 |
| h2 | 13 |
| Repeticiones por mil | 11 |
| Orden controlado | 5 |
| Cruce, palabras | 4 |
| Vocabulario | 3 |
| Contacto | 2 |
| Final de línea | 1 |
| Cruce, letras | 1 |

**Ajustado, el escriba llega a 9 de 12 rasgos en textos nuevos.** Ningún sistema medido antes pasa de 8,5 de media (el
mejor, el escriba con nulas que obedecen a la autoclave). La búsqueda encuentra combinaciones con 12 de 12 sobre César;
en la comprobación, las cinco mejores dan 9,0 de media (6-12). Lo que más falla es el inicio de línea, la longitud de las
palabras, la agrupación de palabras parecidas y la entropía. Las bandas son anchas (el texto llano sin cifrar ya cae
dentro en 2,5 de 12) y ajustar ocho parámetros a doce rasgos no demuestra nada por sí solo.

## Trigésima séptima prueba: ¿A y B, el mismo cifrado con dos claves? (2026-12-20)

Script: [analisis/prueba_dos_claves.py](analisis/prueba_dos_claves.py). Semilla 20261237. Datos: `resultados/prueba_dos_claves.csv`.

Distancia de Jensen-Shannon (bits) entre dos muestras de 10.000 palabras (9.000 en los cifrados) en cuatro
distribuciones. Cifrado: N3 + 40 % de nulas (prueba 32); la clave es el reparto de signos entre tablas, la marca de
abreviatura y los pesos de la baraja. Tres réplicas.

| Comparación | Palabras | Parejas de signos | Primer signo | Último signo |
|:--:|:--:|:--:|:--:|:--:|
| Voynich A frente a B | 0,501-0,517 | 0,091-0,104 | 0,053-0,082 | 0,019-0,039 |
| Voynich B frente a B | 0,285 | 0,023 | 0,017 | 0,014 |
| mismo texto, misma clave | 0,248-0,282 | 0,003 | 0,001-0,002 | 0,001 |
| mismo texto, dos claves | 0,411-0,523 | 0,019-0,028 | 0,016-0,044 | 0,002-0,010 |
| dos lenguas, misma clave | 0,298-0,324 | 0,006 | 0,003-0,006 | 0,002-0,005 |
| dos lenguas, dos claves | 0,441-0,542 | 0,025-0,032 | 0,008-0,038 | 0,005-0,014 |

**A y B difieren más que dos claves de este cifrado.** En palabras, la distancia entre A y B es del tamaño de un cambio
de clave; en las parejas de signos dentro de la palabra es de tres a cinco veces mayor que cualquier cambio de clave o
de lengua del cifrado. A y B se distinguen en cómo se escriben las palabras por dentro. Límite: aquí la clave no cambia
las tablas de Greshko; un cifrado cuya clave cambiara las propias tablas sí podría hacerlo.

## Trigésima octava prueba: una palabra del texto por línea (2026-12-20)

Script: [analisis/prueba_linea_por_palabra.py](analisis/prueba_linea_por_palabra.py). Semilla 20261238. Datos: `resultados/prueba_linea_por_palabra.csv`.

Cada palabra (P1) o pareja de palabras (P2) del texto llano se cifra en su propia línea con N3 y nulas copiadas;
P1-60 lleva un 60 % de nulas y P1-0 ninguna. César y Dante, tres réplicas.

| Texto (César y Dante, 3 réplicas) | Palabras por línea | Repeticiones por mil | Inicio de línea | Final de línea | Orden controlado | Contacto | Cruce, palabras |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 8,8-9,7 | 8,0-9,9 | 0,37-0,54 | 0,14-0,25 | 0,10-0,15 | 0,22-0,25 | 0,004-0,006 |
| Voynich A | 6,9 | 8,4 | 0,29 | 0,24 | 0,06 | 0,12 | −0,008 |
| P1 | 4,5-6,9 | 12,7-24,5 | 0,09-0,31 | 0,07-0,14 | 0,07-0,10 | 0,02-0,11 | −0,017 a 0,091 |
| P1-60 | 6,9-10,3 | 20,8-34,2 | 0,06-0,27 | 0,04-0,13 | 0,04-0,08 | 0,00-0,04 | −0,020 a 0,046 |
| P2 | 8,7-13,4 | 9,4-16,5 | 0,08-0,33 | 0,05-0,11 | 0,08-0,12 | 0,03-0,12 | −0,013 a 0,033 |
| P1-0 | 2,8-4,1 | 1,6-8,2 | 0,13-0,46 | 0,06-0,14 | 0,30-0,44 | 0,12-0,47 | 0,013-0,096 |

**Líneas demasiado cortas o demasiadas nulas.** Una palabra latina o italiana da líneas de 4,5-6,9 palabras; para
alargarlas hacen falta más nulas, y entonces se repite demasiado y desaparecen las letras de contacto. En ningún caso el
efecto de línea llega al del Voynich.

## Trigésima novena prueba: ¿un acróstico? (2026-12-20)

Script: [analisis/prueba_acrostico.py](analisis/prueba_acrostico.py). Semilla 20261239. Datos: `resultados/prueba_acrostico.csv`.

Información mutua entre el primer signo de una línea y el de la siguiente (misma página y párrafo), menos la media de
20 barajados de las líneas siguientes dentro de la página (con un barajado que respeta el papel de la línea en el
párrafo sale lo mismo); a dos y tres líneas; entre los últimos signos; y entre las iniciales de palabras seguidas (como
el orden controlado). Controles positivos: la autocopia G4 con el texto de César, letra a letra, en el primer signo de
cada línea o de cada palabra (sustitución fija por iniciales del Voynich). Lenguas: las 25 de la prueba 17.

| Texto | Iniciales de líneas seguidas | A dos líneas | A tres líneas | Finales de líneas seguidas | Iniciales de palabras seguidas | Misma primera palabra, % (esperado) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 0,083-0,099 | −0,006 a 0,033 | −0,004 a 0,002 | −0,001 a 0,005 | 0,047-0,051 | 0,6-0,9 (0,8) |
| Voynich A | 0,146 | 0,002 | −0,009 | −0,045 | 0,024 | 0,2 (0,5) |
| Lenguas reales (25) | −0,043 a 0,008 | −0,055 a 0,020 | −0,065 a 0,044 | −0,052 a 0,027 | 0,018-0,154 | 0,2-2,3 (0,3-2,1) |
| Autocopia G4 | 0,747-0,869 | 0,194-0,257 | 0,031-0,096 | 0,013-0,024 | 0,000 a 0,001 | 48,5-50,7 (5,9-6,6) |
| G4 + acróstico en las líneas | 0,443-0,523 | 0,115-0,163 | 0,033-0,049 | 0,011-0,017 | 0,001 | 1,3-2,2 (0,3-0,5) |
| G4 + acróstico en las palabras | −0,049 a −0,011 | −0,022 a −0,016 | −0,053 a −0,005 | 0,011-0,017 | 0,497-0,512 | 3,6-4,1 (0,4-0,6) |

**La inicial de cada línea depende de la de la línea anterior** (efecto ya descrito por tavie en 2024; ver «Antecedentes»). Pasa en el Voynich (0,08-0,15 bits por encima
del azar) y en ninguna lengua medida. Pero desaparece a dos y tres líneas: es un enlace de cada línea con la anterior, no
una deriva a lo largo de la página; y es de un tercio a un quinto de lo que da un acróstico. Las líneas no empiezan con
la misma palabra más de lo esperado, y la misma inicial seguida es menos frecuente de lo esperado (en Voynich B #1, 9 %
frente a 14 %): cada línea tiende a empezar con un signo distinto de la anterior, y algunas parejas se repiten (q→s, d→q,
o→q). Parece más una regla de alternancia del escriba que un mensaje. Límite: no distingue un acróstico débil (en algunas
líneas) de esa regla; las parejas se dan como orientación, sin corrección por comparaciones múltiples.

## Cuadragésima prueba: ¿cada línea, un registro de tabla? (2026-12-20)

Script: [analisis/prueba_registros.py](analisis/prueba_registros.py). Semilla 20261240. Datos: `resultados/prueba_registros.csv`.

Información mutua entre la posición de la palabra en el interior de la línea (2.ª a 6.ª) y su primer signo, su último
signo o la propia palabra (entre las 200 más frecuentes), menos un barajado de las palabras interiores de cada línea.
Solo líneas de 7 palabras o más. Controles: registros latinos sintéticos de 9-11 palabras («absinthium est calida in
gradu secundo et valet contra dolorem capitis»), en claro, con una sustitución palabra a palabra y cifrados con el
escriba (un registro por línea).

| Texto (líneas de 7 palabras o más) | Primer signo | Último signo | Palabra |
|:--:|:--:|:--:|:--:|
| Voynich B | 0,013-0,015 | 0,003-0,004 | 0,021-0,024 |
| Voynich A | 0,020 | 0,007 | 0,026 |
| Lenguas reales (25) | −0,002 a 0,002 | −0,002 a 0,002 | −0,009 a 0,006 |
| Registros en claro | 1,422-1,427 | 1,448-1,450 | 1,983-1,987 |
| Registros, sustitución palabra a palabra | 1,421-1,427 | 1,448-1,450 | 1,983-1,986 |
| Registros cifrados con el escriba | 0,000 a 0,001 | 0,001 | 0,001-0,006 |

**No hay campos fijos visibles.** La posición dice algo de la palabra en el Voynich (0,02-0,03 bits), más que en las
lenguas, pero cien veces menos que en unos registros en claro o sustituidos. Límite: el escriba con nulas borra los
campos del todo, así que la prueba no descarta registros cifrados así.

## Cuadragésima primera prueba: nomenclátor con palabras de casillas (2026-12-20)

Script: [analisis/prueba_nomenclator.py](analisis/prueba_nomenclator.py). Semilla 20261241. Datos: `resultados/prueba_nomenclator.csv`.

Cada palabra distinta de César o Dante recibe un código inventado: inicio opcional + una a tres sílabas (menos cuanto
más frecuente es la palabra) + final opcional. K1: un código por palabra. K3: de una a tres variantes por palabra que solo
cambian el final (homófonos), elegidas al azar. K3L: entre las variantes, una cuyo final esté entre los tres que una tabla
fija y arbitraria admite ante la inicial del código siguiente. Líneas como Voynich B; tres réplicas.

| Texto (César y Dante, 3 réplicas) | Vocabulario | h2 | Repeticiones por mil | Inicio de línea | Final de línea | Orden controlado | Contacto | Cruce, palabras |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 1,94-2,00 | 8,0-9,9 | 0,37-0,54 | 0,14-0,25 | 0,10-0,14 | 0,22-0,25 | 0,004-0,007 |
| Voynich A | 2.966 | 2,14 | 8,4 | 0,29 | 0,24 | 0,06 | 0,12 | −0,006 |
| K1 | 2.723-3.393 | 2,89-2,97 | 0,0-0,4 | 0,03-0,06 | 0,03 | 0,16-0,26 | 0,00 | 0,020-0,098 |
| K3 | 3.276-4.152 | 2,90-2,96 | 0,0-0,4 | 0,04-0,06 | 0,03-0,06 | 0,07-0,17 | 0,00 | 0,010-0,037 |
| K3L | 3.248-4.111 | 2,89-2,95 | 0,0-0,3 | 0,03-0,07 | 0,02-0,04 | 0,10-0,22 | 0,08-0,15 | 0,017-0,066 |

**Conserva la entropía y la secuencia de la lengua.** h2 de 2,9 (lengua), casi sin repeticiones, sin efecto de línea y
con texto que cruza las líneas. Elegir el homófono que encaja crea letras de contacto, pero nada más.

## Cuadragésima segunda prueba: ¿palabras que son números? (2026-12-20)

Script: [analisis/prueba_numeros.py](analisis/prueba_numeros.py). Semilla 20261242. Datos: `resultados/prueba_numeros.csv`.

Tablas sintéticas de 1.000 días: el día del año y, para el Sol, la Luna, Mercurio, Venus y Marte, grados y minutos
con su velocidad media. R1: cifras romanas (cero, «n»); R2: números alfabéticos de casillas (unidades, decenas,
centenas, como el sistema griego o hebreo); R3: R1 con el día al final. Sin descargas.

| Texto (3 réplicas) | Vocabulario | Longitud media | h2 | Repeticiones por mil | Inicio de línea | Final de línea | Orden controlado | Contacto |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 4,95-5,18 | 1,94-2,00 | 8,0-9,9 | 0,37-0,54 | 0,14-0,25 | 0,10-0,14 | 0,22-0,25 |
| Voynich A | 2.966 | 4,78 | 2,14 | 8,4 | 0,29 | 0,24 | 0,06 | 0,12 |
| R1 | 366 | 3,41-3,46 | 1,73 | 11,6-16,9 | 0,72 | 0,01-0,02 | 0,13-0,16 | 0,00 |
| R2 | 365 | 1,75-1,77 | 2,27 | 11,8-16,8 | 0,76-0,79 | 0,08-0,10 | 0,14-0,16 | 0,02 |
| R3 | 366 | 3,43-3,46 | 1,73 | 12,3-16,7 | 0,17 | 0,03 | 0,25-0,27 | 0,00 |

**Vocabulario diez veces menor.** Una tabla de números tiene repetición y, si la primera columna es el día, un efecto de
inicio de línea enorme, pero solo unas 365 palabras distintas y ninguna letra de contacto. El texto del Voynich no es una
tabla numérica, aunque alguna página pudiera serlo.

## Cuadragésima tercera prueba: la tinta al principio y al final de la línea (2026-12-20)

Script: [analisis/prueba_tinta.py](analisis/prueba_tinta.py). Semilla 20261243 (remuestreo). Datos: `resultados/prueba_tinta.csv`, `prueba_tinta_lineas.csv` y las imágenes de comprobación `prueba_tinta_f10r.png` y `prueba_tinta_f20v.png`.

Si el escriba mojara la pluma al empezar cada línea, la tinta sería más oscura al principio. En las 120 imágenes del
herbario (prueba 23, 500 px de ancho): tinta, píxeles al menos 40 niveles más oscuros que el fondo y de color pardo
(rojo > verde ≥ azul, lo que deja fuera hojas verdes, flores azules y casi toda la pintura ocre); líneas, filas con al
menos 18 trazos separados, agrupadas, dentro de la página; oscuridad, fondo local menos gris medio de la tinta en el
primer y el último 20 % de la línea. La sombra del lomo cae a la izquierda en los rectos y a la derecha en los versos;
la media de los dos lados separa la escritura de la sombra. Intervalos por remuestreo de páginas (2.000 veces).

| Líneas | Número | Inicio menos final | Inicio más oscuro (%) | IC 95 % |
|:--:|:--:|:--:|:--:|:--:|
| recto | 442 | 2,46 | 54,5 | — |
| verso | 363 | −2,98 | 32,5 | — |
| todas | 805 | 0,01 | 44,6 | — |
| escritura (recto y verso) | 805 | −0,26 | — | [−1,84; 1,35] |
| lomo (recto menos verso) | 805 | 2,72 | — | [1,24; 4,38] |

**Sin señal a esta resolución.** La diferencia entre principio y final de línea cambia de signo entre rectos y versos:
es la sombra del lomo (2,7 niveles de gris, IC 95 % 1,2-4,4). Quitada la sombra, la escritura no deja diferencia (−0,3,
IC −1,8 a 1,4). Como la prueba sí detecta un efecto del tamaño de la sombra, la pluma no se recargaba al empezar cada
línea de una forma visible a 500 px. Límite: unos 12 px por línea y compresión JPEG; la detección de líneas encuentra
casi todo el texto y algún falso positivo en los dibujos.

## Cuadragésima cuarta prueba: las «voces mágicas» del *Ars notoria* (2026-12-20)

Script: [analisis/prueba_lenguas_inventadas.py](analisis/prueba_lenguas_inventadas.py) (pruebas 44 y 45). Semilla 20261244.
Datos: `resultados/prueba_lenguas_inventadas.csv` y `prueba_lenguas_inventadas_repeticion.csv`; listas extraídas en
`datos/derivados/ars_notoria_voces.txt` y `lingua_ignota_palabras.txt`.

El *Ars notoria* (magia salomónica, desde el siglo XIII) intercala en sus oraciones series de nombres sin sentido. Del OCR
de la traducción de Turner (1657) se sacan los tramos de palabras que no están ni en el diccionario inglés del sistema
(con terminaciones antiguas) ni en el vocabulario de César: de 6 o más palabras, o de 3 o más con al menos la mitad en
mayúscula inicial. Salen 392 palabras. Como es una lista, se compara en el nivel del vocabulario: 50 muestras
al azar del mismo número de palabras distintas del Voynich y de cada lengua de la prueba 17.

| Muestra | Longitud media | h2 | Con otra a una letra (%) | Entropía 1.ª letra | Entropía última letra | Cinco finales más comunes (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voces del Ars notoria | 6,88 | 3,38 | 11,8 | 3,99 | 3,68 | 26,0 |
| Voynich B | 6,27 | 2,41 | 38,2 | 3,41 | 2,66 | 52,8 |
| Voynich A | 6,01 | 2,44 | 45,1 | 3,22 | 2,90 | 45,3 |
| Lenguas reales (25) | 5,03-8,92 | 3,08-3,56 | 3,3-21,5 | 3,37-4,16 | 2,20-3,75 | 18,1-48,6 |

| Texto | Palabras | Distintas por palabra |
|:--:|:--:|:--:|
| Voces del Ars notoria | 392 | 0,99 |
| Voynich A y B, trozos seguidos | 392 | 0,63 |
| Lenguas reales, trozos seguidos | 392 | 0,51-0,75 |

**Parecen nombres de una lengua, no Voynich.** Casi nunca se repiten, tienen la entropía de una lengua y pocas palabras a
una letra de otra. Límite: traducción inglesa de 1657 con errores de OCR y pocas palabras.

## Cuadragésima quinta prueba: la *Lingua ignota* de Hildegarda (2026-12-20)

Del OCR de Steinmeyer y Sievers, *Die althochdeutschen Glossen*, vol. III (*Glossae Hildegardis*, códice de Wiesbaden),
se toman las líneas «palabra [marcas] glosa latina ab...», corrigiendo cb → ch e ii → ü: 812 palabras distintas, unas
cuatro de cada cinco del glosario. Misma comparación que en la prueba 44.

| Muestra | Longitud media | h2 | Con otra a una letra (%) | Entropía 1.ª letra | Entropía última letra | Cinco finales más comunes (%) |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Lingua ignota | 7,24 | 3,00 | 19,5 | 3,93 | 2,54 | 54,8 |
| Voynich B | 6,30 | 2,43 | 57,2 | 3,43 | 2,67 | 53,0 |
| Voynich A | 6,00 | 2,48 | 64,3 | 3,25 | 2,93 | 44,6 |
| Lenguas reales (25) | 5,05-8,89 | 3,12-3,63 | 6,8-34,1 | 3,39-4,18 | 2,20-3,78 | 17,1-48,2 |

**Solo coincide en los finales.** Sus finales se repiten tanto como los del Voynich (-iz, -nz, -ia), más que en cualquier
lengua, pero la entropía es casi la de una lengua y pocas palabras tienen otra a una letra de distancia. Límite: es un
glosario; no se puede medir la secuencia ni la línea.

## Cuadragésima sexta prueba: chino clásico con tonos (2026-12-20)

Script: [analisis/prueba_chino_tonos.py](analisis/prueba_chino_tonos.py). Semilla 20261246. Datos:
`resultados/prueba_chino_tonos.csv`.

Las *Analectas* (論語, Project Gutenberg), primeras 10.000 sílabas, en pinyin con tono (pypinyin 0.56.0, frase a frase),
una sílaba por palabra: Z1 tono al final, Z2 sin tono, Z3 tono al principio, Z4 inicial, final y tono como un signo cada
uno. Líneas como Voynich B; tres cortes de línea.

| Texto (3 cortes de línea) | Vocabulario | Longitud media | h2 | Repeticiones por mil | Inicio de línea | Orden controlado | Contacto | Parejas repetidas (%) | Cruce, palabras |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich B | 2.307-2.822 | 4,95-5,18 | 1,94-2,00 | 8,0-9,9 | 0,37-0,54 | 0,10-0,14 | 0,22-0,25 | 1,6-2,4 | 0,000-0,007 |
| Voynich A | 2.966 | 4,78 | 2,14 | 8,4 | 0,29 | 0,06 | 0,12 | 0,6 | −0,008 |
| Z1 | 592 | 3,74 | 2,11 | 10,1 | 0,05-0,06 | 0,55-0,57 | 0,04 | 14,6-15,0 | 0,253-0,313 |
| Z2 | 306 | 2,74 | 2,14 | 14,0 | 0,05-0,08 | 0,43 | 0,03 | 16,1-16,6 | 0,168-0,258 |
| Z3 | 592 | 3,74 | 2,04 | 10,1 | 0,02 | 0,55-0,56 | 0,01 | 14,7-15,2 | 0,227-0,264 |
| Z4 | 592 | 2,97 | 2,08 | 10,1 | 0,06-0,07 | 0,54-0,57 | 0,05 | 14,5-14,7 | 0,253-0,284 |

**Iguala la entropía y las repeticiones, pero no el resto.** Solo 592 sílabas distintas con tono, palabras cortas, sin
efecto de línea y con muchísimo orden entre palabras (compuestos y frases hechas), de donde salen las parejas repetidas y
el texto que cruza las líneas. Límite: el pinyin es el mandarín actual, no el chino del siglo XV.

## Cuadragésima séptima prueba: el enlace de las iniciales, por escriba y sección (2026-12-20)

Script: [analisis/prueba_iniciales_secciones.py](analisis/prueba_iniciales_secciones.py). Semilla 20261247. Datos:
`resultados/prueba_iniciales_secciones.csv`.

Se separa el enlace de la prueba 39 por grupos de ZL3b con el mismo escriba de Davis, la misma sección y la misma lengua
de Currier (150 parejas de líneas seguidas o más). Enlace: información mutua entre la primera letra de una línea y la de
la siguiente, menos la de 200 barajados dentro de la página; z en desviaciones típicas del barajado. Control: las 25
lenguas en trozos del mismo tamaño.

| Escriba, sección, lengua | Parejas | Enlace (bits) | z | A dos líneas (bits) | Misma inicial % (esperado) | Pareja más por encima |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Escriba 1, herbario, Currier A | 1022 | 0,155 | 10,4 | 0,003 | 5,7 (20,3) | o→q (66, esperado 31.9) |
| Escriba 3, estrellas, Currier B | 767 | 0,090 | 5,9 | 0,004 | 11,2 (15,6) | q→c (9, esperado 1.9) |
| Escriba 2, balneológica, Currier B | 650 | 0,106 | 6,4 | 0,030 | 9,2 (20,2) | q→c (15, esperado 5.6) |
| Escriba 2, herbario, Currier B | 211 | 0,054 | 1,2 | −0,079 | 9,5 (21,9) | l→t (5, esperado 1.6) |
| Escriba 1, farmacia, Currier A | 180 | 0,138 | 3,3 | −0,026 | 5,6 (19,3) | o→q (7, esperado 2.5) |
| Lenguas reales (25) | 250-700 | −0,132 a 0,110 | −2,7 a 2,3 | — | — | — |

**Lo hacen tres escribas en cuatro secciones**, siempre con menos iniciales repetidas de las esperadas y sin llegar a dos
líneas; las parejas o → q y q → c se repiten en varios escribas. Es una regla compartida del sistema de escritura. El
grupo herbario B del escriba 2 es demasiado pequeño para decidir.

## Cuadragésima octava prueba: el escriba ajustado, frente a cada sección y con rasgos nuevos (2026-12-20)

Script: [analisis/prueba_escriba_secciones.py](analisis/prueba_escriba_secciones.py). Semilla 20261248. Datos:
`resultados/prueba_escriba_secciones.csv`, `prueba_escriba_secciones_valores.csv` y `prueba_escriba_rasgos_nuevos.csv`.

A: los 5 escribas ajustados en la prueba 36, cifrando César y Dante, frente a las tres secciones grandes (primeras 6.000
palabras de cada una; banda = valor de la sección ± 2 desviaciones típicas del ruido de muestreo). Rasgos dentro, de 12:

| Sección (6.000 palabras) | Escribas ajustados (10) | César sin cifrar | Otras dos secciones |
|:--:|:--:|:--:|:--:|
| Herbario A (escriba 1) | 5,6 (2-8) | 2 | 4,5 (4-5) |
| Estrellas B (escriba 3) | 5,9 (4-8) | 2 | 5,0 (5-5) |
| Balneológica B (escriba 2) | 3,1 (1-5) | 2 | 4,5 (4-5) |

B: rasgos que no se usaron para ajustar (ventanas de 10.000 palabras):

| Rasgo | Voynich (3 ventanas) | Escribas ajustados (10) | Lenguas (25) |
|:--:|:--:|:--:|:--:|
| Enlace de iniciales (bits) | 0,086-0,140 | 0,026-0,297 | −0,052 a 0,019 |
| A dos líneas (bits) | −0,007 a 0,026 | −0,021 a 0,026 | −0,067 a 0,020 |
| Misma inicial, puntos sobre lo esperado | −13,9 a −5,7 | 4,4-17,2 | −5,4 a −1,3 |
| Orden sin parecidas (bits) | 0,068-0,116 | 0,063-0,186 | 0,005-0,410 |
| Primera pareja de letras (bits) | 0,126-0,296 | 0,093-0,195 | 0,001-0,133 |
| Última pareja de letras (bits) | 0,125-0,264 | 0,053-0,178 | 0,011-0,124 |

**Pasa el examen de las secciones y falla el de las iniciales.** Se parece a cada sección casi tanto como las secciones
entre sí, pero enlaza las iniciales repitiendo la misma, justo al revés que el Voynich, que la evita.

## Cuadragésima novena prueba: la tinta palabra a palabra, a 2000 px (2026-12-20)

Script: [analisis/prueba_tinta_palabras.py](analisis/prueba_tinta_palabras.py). Semilla 20261249. Datos:
`resultados/prueba_tinta_palabras.csv` y `prueba_tinta_palabras_detalle.csv`; imágenes de comprobación
`resultados/prueba_tinta_palabras_f10r.jpg`, `_f20v.jpg` y `_recorte.jpg`. Corrección del 2026-12-21:
[analisis/prueba_tinta_palabras_emparejada.py](analisis/prueba_tinta_palabras_emparejada.py) →
`resultados/prueba_tinta_palabras_emparejada.csv`.

Las 120 páginas del herbario a 2000 px (unos 50 px por línea). Líneas de la prueba 43 pasadas a esta escala; palabras:
tramos de tinta separados por huecos de 14 px o más; oscuridad: fondo local menos tinta. 5122 palabras en
910 líneas. Subida o bajada brusca: más de 2 desviaciones típicas de los cambios dentro de la línea.

| Medida | Escritura [IC 95 %] | Lomo [IC 95 %] |
|:--:|:--:|:--:|
| Subidas bruscas dentro de la línea (%) | 1,4 [1,1; 1,9] | −0,0 [−0,4; 0,4] |
| Subidas bruscas al cambiar de línea (%) | 5,9 [4,2; 7,5] | 0,6 [−1,1; 2,2] |
| Bajadas bruscas dentro de la línea (%) | 2,3 [1,9; 2,7] | 0,1 [−0,2; 0,6] |
| Bajadas bruscas al cambiar de línea (%) | 3,2 [1,7; 5,7] | −1,2 [−3,3; 0,7] |
| Subidas menos bajadas al cambiar de línea (puntos) | 2,7 [−0,8; 5,0] | 1,9 [−0,9; 4,8] |
| Lo mismo, respecto al interior de la línea (puntos) | 3,5 [−0,3; 6,0] | 2,0 [−1,0; 5,2] |
| Correlación entre palabras seguidas | 0,37 [0,29; 0,44] | −0,05 [−0,12; 0,02] |
| Correlación a dos palabras | 0,11 [0,02; 0,19] | 0,02 [−0,06; 0,10] |
| Correlación última → primera de la línea siguiente | −0,04 [−0,13; 0,05] | −0,02 [−0,11; 0,07] |
| Primera palabra frente a la media de la línea (910 líneas) | −0,4 [−1,2; 0,5] | 1,7 [0,9; 2,5] |
| Última palabra frente a la media de la línea (438 líneas de 6 o más palabras) | −2,3 [−4,1; −0,7] | −0,3 [−1,9; 1,5] |

**No concluyente: no se demuestra recarga al empezar línea.** La tinta cambia cada pocas palabras. Al cambiar de línea
hay unas cuatro veces más subidas bruscas, pero también más bajadas (las palabras están lejos); el exceso neto de subidas
es positivo, sobre todo en los rectos, con un intervalo que incluye el cero. La foto mide lo oscura que se ve la tinta, no
su cantidad.

**Corrección (2026-12-21, señalada por la revisión de Astra_6.3).** Las dos últimas filas de la tabla no salen de las mismas
líneas: la primera palabra se medía en 910 y la última solo en las 438 de 6 palabras o más, así que no se pueden restar.
Primera menos última palabra **de la misma línea**, en niveles de gris (positivo: el principio se ve más oscuro), con
intervalos del 95 % remuestreando hojas enteras:

| Líneas | Recto | Verso | Escritura (media) | Lomo (mitad de la diferencia) |
|:--:|:--:|:--:|:--:|:--:|
| Todas (910) | 3,2 [1,3; 5,2] | −0,6 [−3,3; 2,3] | 1,3 [−0,3; 2,8] | 1,9 [0,1; 3,7] |
| De 3 a 5 palabras (472) | 2,2 [0,2; 4,2] | 0,0 [−3,9; 4,0] | 1,1 [−1,1; 3,3] | 1,1 [−1,0; 3,3] |
| De 6 o más palabras (438) | 4,0 [1,1; 7,2] | −1,3 [−4,8; 2,7] | 1,3 [−0,9; 3,9] | 2,7 [0,3; 5,1] |

El principio se ve más oscuro que el final en los rectos, pero no en los versos. Es lo que haría la sombra del lomo, como
en la prueba 43; que sea esa la causa está NO VERIFICADO. El efecto de la escritura incluye el cero. En las mismas 910
líneas, la última palabra queda 1,7 niveles por debajo de la media de su línea [−2,7; −0,7] y la primera, 0,4 [−1,2; 0,3].
El veredicto anterior era «indicio débil de recarga al empezar línea»; se rebaja porque ninguna de las dos medidas excluye
el cero. Es un análisis posterior a los datos, sin predicción registrada. Las cifras originales no cambian; solo se precisa
el nombre de las filas y se añade la de subidas menos bajadas sin descontar, que ya estaba en el CSV.

## Quincuagésima prueba: el escriba con una regla de alternancia en la inicial (2026-12-20)

Script: [analisis/prueba_alternancia_iniciales.py](analisis/prueba_alternancia_iniciales.py). Semilla 20261250. Datos:
`resultados/prueba_alternancia_iniciales.csv`.

A los 5 escribas de la prueba 36 (cifrando César y Dante) se les añaden reglas al empezar línea. Nueva medida: el enlace
que queda al quitar las parejas de líneas con la misma inicial (si solo se evitara repetir, sería cero).

| Variante | Enlace (bits) | A dos líneas | Misma inicial (puntos) | Sin parejas iguales, bits (z) | Rasgos dentro, de 12 |
|:--:|:--:|:--:|:--:|:--:|:--:|
| Voynich (3 ventanas) | 0,085-0,143 | 0,006 | −13,6 a −5,7 | 0,101 (7,9) | 12,0 (12-12) |
| E0: escriba de la prueba 36 | 0,019-0,266 | −0,008 | 3,0-17,7 | 0,006 (0,6) | 9,5 (8-11) |
| E1: sin copiar la primera palabra | −0,006 a 0,040 | −0,016 | −1,5 a 5,2 | 0,001 (0,0) | 9,2 (7-11) |
| E2a: relleno si repetiría (p = 0,5) | −0,014 a 0,096 | −0,007 | −6,2 a 3,9 | 0,018 (1,4) | 8,9 (8-11) |
| E2c: relleno (p = 0,75) | 0,020-0,096 | −0,012 | −12,8 a −6,5 | 0,025 (2,0) | 9,1 (7-11) |
| E2b: relleno (siempre) | 0,176-0,251 | 0,001 | −16,1 a −14,9 | 0,010 (0,9) | 9,0 (8-10) |
| E3: E1 + E2b | 0,153-0,210 | 0,003 | −16,7 a −14,7 | 0,000 (0,0) | 9,3 (8-10) |
| E4: clave encadenada | 0,197-0,455 | 0,025 | 0,3-19,8 | 0,244 (19,0) | 8,9 (7-10) |
| E5: E4 sin copiar | 0,097-0,282 | −0,005 | 0,7-6,4 | 0,210 (15,8) | 8,5 (7-10) |
| E6: E5 a medias + E2c | 0,047-0,142 | −0,001 | −12,7 a −9,6 | 0,027 (2,2) | 9,3 (8-10) |
| E7a: sustituto fijo (siempre) | 0,312-0,473 | 0,021 | −16,3 a −14,1 | 0,223 (17,8) | 8,8 (6-11) |
| E7b: sustituto fijo (p = 0,75) | 0,112-0,269 | 0,000 | −11,5 a −8,7 | 0,172 (13,9) | 9,1 (7-11) |

**Una regla sencilla da el signo; la fuerza, no del todo.** En el Voynich el enlace tiene dos partes: evitar repetir la
inicial y preferir ciertas parejas (el resto sin parejas iguales es de 0,10-0,11 bits, z 6,6-8,6). Solo evitar la
repetición con relleno (E2, E3) deja ese resto en cero; la clave encadenada (E4, E5) lo crea demasiado fuerte y no evita
repetir. Lo más cercano (E7b): si la línea iba a empezar con la misma letra que la anterior, en tres de cada cuatro
casos el escriba la cambia por un sustituto fijo; mantiene 9 de 12 rasgos, pero con un enlace 1,5-2 veces más fuerte.
E6 y E7 se pensaron después de ver E0-E5: son una pista, no una predicción.

## Quincuagésima primera prueba: ¿comparten los escribas los sustitutos de la inicial? (2026-12-20)

Script: [analisis/prueba_sustitutos_comunes.py](analisis/prueba_sustitutos_comunes.py) (fases `compartir`, `calibrar`,
`comprobar`). Semilla 20261251. Datos: `resultados/prueba_sustitutos_*.csv`; predicción registrada en
`resultados/prueba_sustitutos_prediccion.json` (2026-12-20 19:26 CET) y copia del script en ese momento,
`resultados/prueba_sustitutos_comunes_al_registrar.py.txt` (su SHA-256 coincide con el de la predicción).

**A. Sí se comparten.** Solo con parejas de líneas de inicial distinta y descontando la repetición, los residuos de qué
inicial sigue a cuál se parecen entre los cinco grupos de la prueba 47.

| Medida | Todas las parejas | Sin inicio ni fin de párrafo |
|:--|:--:|:--:|
| Correlación media entre los 10 pares de grupos | 0,44 (z 6,6; 0 de 200 barajados) | 0,42 (z 4,5) |
| Mismo escriba | 0,42-0,67 | — |
| Otro escriba y otra lengua de Currier | 0,33-0,61 | — |

Las parejas preferidas se repiten: o → q, d → q, s → q, q → c, y → o / y → d.

**B. Una tabla común predice a otros escribas, pero no toda la fuerza.** Tablas sacadas solo del escriba 1: C1 (un
sustituto por inicial) y C2 (con pesos). Calibradas con César y Dante (p = 0,75 en ambas) y comprobadas después con
occitano, catalán, alemán medio y veneciano.

| Predicción | C1 | C2 |
|:--|:--:|:--:|
| P1: 80 % de textos en el intervalo de calibración (3 medidas) | sí | sí |
| P2: enlace en el rango del Voynich | no (0,149) | sí (0,106) |
| P2: misma inicial en el rango | sí (−12,8) | sí (−12,0) |
| P2: enlace sin parejas iguales en el rango (0,095-0,113) | no (0,088) | no (0,051) |
| P3: a dos líneas ≈ 0 | sí | sí |
| P4: preferencias de los escribas 2 y 3 (r > 0, z > 2) | no por poco (r 0,34-0,44; un z 1,96) | sí (r 0,35-0,46) |
| P5: 8 de 12 rasgos o más | sí (8,8) | sí (9,1) |
| Control: E7b con sustitutos al azar, sin parecido | sí (r 0,06-0,09) | |

Las preferencias de iniciales son del sistema, no de cada mano, y una tabla de un escriba sirve para otro. Pero cambiar la
letra solo cuando se repetiría no alcanza la fuerza de esas preferencias sin pasarse en el enlace total: en el Voynich
afectan a todas las líneas, no solo a las que repetirían.

## Pruebas 52 a 58: la regla del margen izquierdo, a fondo (2026-12-20)

Scripts: [analisis/prueba_iniciales_robustez.py](analisis/prueba_iniciales_robustez.py) (52-54, semilla 20261252),
[analisis/prueba_tabla_todas_lineas.py](analisis/prueba_tabla_todas_lineas.py) (55, semilla 20261255) y
[analisis/prueba_margen_vertical.py](analisis/prueba_margen_vertical.py) (56-58, semilla 20261256). Todas usan el
barajado corregido de la prueba 59 (salvo la 55, registrada antes, que usa el de entonces para modelo y Voynich).

### Quincuagésima segunda prueba: el enlace en otras transliteraciones

Datos: `resultados/prueba_iniciales_transliteraciones.csv`. Enlace en bits (z); misma inicial, % real (esperado);
r: correlación de los residuos por pareja de iniciales con la transliteración ZL.

| Transliteración | Grupo | Enlace | Misma inicial | A dos líneas | Sin parejas iguales | r con ZL |
|:--|:--|:--:|:--:|:--:|:--:|:--:|
| ZL (EVA) | Currier A | 0,165 (19,6) | 6,0 (14,2) | 0,021 (1,9) | 0,089 (8,5) | — |
| ZL (EVA) | Currier B | 0,087 (13,3) | 9,8 (15,7) | 0,010 (1,1) | 0,097 (16,0) | — |
| ZL (EVA) | Escriba 1 | 0,180 (18,2) | 6,0 (14,1) | 0,017 (1,3) | 0,095 (9,0) | — |
| ZL (EVA) | Escriba 2 | 0,110 (10,9) | 9,2 (16,9) | 0,015 (1,1) | 0,107 (8,2) | — |
| ZL (EVA) | Escriba 3 | 0,072 (6,2) | 10,4 (14,3) | 0,006 (0,3) | 0,076 (6,0) | — |
| Takahashi IT2a (EVA) | Currier A | 0,171 (20,7) | 5,9 (14,1) | 0,022 (2,3) | 0,096 (10,5) | 0,981 |
| Takahashi IT2a (EVA) | Currier B | 0,097 (12,9) | 9,5 (15,5) | 0,011 (1,1) | 0,099 (12,4) | 0,980 |
| Takahashi IT2a (EVA) | Escriba 1 | 0,183 (18,2) | 6,0 (14,0) | 0,018 (1,7) | 0,101 (10,1) | 0,983 |
| Takahashi IT2a (EVA) | Escriba 2 | 0,126 (11,3) | 8,8 (16,7) | 0,018 (1,3) | 0,113 (9,6) | 0,978 |
| Takahashi IT2a (EVA) | Escriba 3 | 0,081 (6,9) | 10,1 (14,0) | −0,001 (0,0) | 0,079 (6,8) | 0,983 |
| Claston GC2a (v101) | Currier A | 0,168 (12,6) | 4,4 (12,2) | 0,019 (1,3) | 0,080 (5,8) | — |
| Claston GC2a (v101) | Currier B | 0,103 (9,7) | 7,9 (13,7) | 0,006 (0,5) | 0,095 (8,4) | — |
| Claston GC2a (v101) | Escriba 1 | 0,179 (14,0) | 4,3 (12,1) | 0,016 (1,2) | 0,080 (5,6) | — |
| Claston GC2a (v101) | Escriba 2 | 0,136 (8,4) | 7,6 (15,2) | 0,041 (2,3) | 0,115 (6,7) | — |
| Claston GC2a (v101) | Escriba 3 | 0,080 (5,3) | 8,1 (12,2) | −0,028 (−1,1) | 0,068 (4,2) | — |

Se mantiene en las tres transliteraciones, en Currier A y B y en cada escriba. Las parejas preferidas de Takahashi
coinciden casi del todo con las de ZL (r ≥ 0,97).

### Quincuagésima tercera prueba: ¿lugar de la línea o maqueta?

Datos: `resultados/prueba_iniciales_posicion.csv`. Los controles de lugar barajan entre páginas, solo entre líneas del
mismo escriba y sección en el mismo lugar del párrafo o de la página.

| Grupo | Control | Enlace, bits (z) | Misma inicial, % (esperado) |
|:--|:--|:--:|:--:|
| Currier A | barajado en la página (referencia) | 0,165 (21,0) | 6,0 (14,3) |
| Currier A | barajado entre páginas: mismo escriba, sección y lugar en el párrafo | 0,161 (21,5) | 6,0 (13,5) |
| Currier A | barajado entre páginas: mismo escriba, sección y lugar en la página | 0,175 (22,6) | 6,0 (13,6) |
| Currier A | barajado entre páginas: mismo escriba y sección (sin lugar) | 0,178 (26,6) | 6,0 (13,7) |
| Currier A | barajado en la página entre líneas de longitud parecida (tercios) | 0,155 (16,3) | 6,0 (13,1) |
| Currier A | sin la primera línea del párrafo ni la última | 0,184 (14,7) | 6,2 (15,5) |
| Currier A | solo líneas largas (las dos > 7 palabras) | 0,182 (9,0) | 5,2 (11,6) |
| Currier A | solo líneas cortas (las dos ≤ 7 palabras) | 0,143 (8,5) | 7,7 (14,7) |
| Currier B | barajado en la página (referencia) | 0,087 (11,5) | 9,8 (15,7) |
| Currier B | barajado entre páginas: mismo escriba, sección y lugar en el párrafo | 0,075 (11,0) | 9,8 (13,6) |
| Currier B | barajado entre páginas: mismo escriba, sección y lugar en la página | 0,097 (14,6) | 9,8 (13,4) |
| Currier B | barajado entre páginas: mismo escriba y sección (sin lugar) | 0,097 (16,1) | 9,8 (14,0) |
| Currier B | barajado en la página entre líneas de longitud parecida (tercios) | 0,086 (13,4) | 9,8 (15,2) |
| Currier B | sin la primera línea del párrafo ni la última | 0,082 (7,9) | 11,6 (19,1) |
| Currier B | solo líneas largas (las dos > 10 palabras) | 0,099 (4,1) | 12,0 (13,8) |
| Currier B | solo líneas cortas (las dos ≤ 10 palabras) | 0,116 (9,3) | 9,6 (16,5) |

El enlace sobrevive a todos los controles con una fuerza parecida.

### Quincuagésima cuarta prueba: ¿qué parte de la línea lleva el enlace?

Datos: `resultados/prueba_iniciales_unidad.csv`. Bits (z); «más allá de» = barajado solo entre líneas que comparten lo
que se descuenta. Lenguas: las 22 con 100 parejas o más.

| De arriba → abajo | Currier A | Currier B | Estrellas (texto corrido) | Lenguas, z |
|:--|:--:|:--:|:--:|:--:|
| inicial → inicial | 0,163 (21,0) | 0,087 (12,7) | 0,075 (7,0) | −2,0 a 3,3 |
| primera palabra → inicial, más allá de su inicial | −0,011 (−0,8) | −0,014 (−1,1) | 0,000 (0,0) | −2,4 a 2,3 |
| inicial → segunda letra, más allá de la inicial | 0,000 (0,0) | 0,019 (3,0) | 0,038 (2,7) | −3,1 a 2,5 |
| inicial → resto de la primera palabra, más allá de la inicial | 0,011 (0,8) | 0,029 (2,4) | 0,026 (1,4) | −1,6 a 2,0 |
| última letra → inicial | −0,006 (−0,7) | −0,003 (−0,6) | 0,004 (0,4) | 2,6 a 19,2 |
| última letra → última letra | −0,001 (−0,1) | 0,015 (3,2) | 0,015 (1,6) | −1,3 a 2,7 |
| dos últimas letras → dos últimas letras | 0,000 (0,0) | −0,008 (−0,5) | 0,012 (0,4) | −1,7 a 2,9 |
| longitud → inicial | 0,007 (1,3) | 0,002 (0,4) | 0,005 (0,8) | −1,3 a 2,8 |
| inicial → longitud | 0,032 (6,4) | 0,044 (9,2) | 0,038 (5,2) | −1,6 a 2,1 |
| inicial → longitud, más allá de la longitud de la línea de arriba | 0,026 (5,5) | 0,041 (10,0) | 0,040 (5,9) | −2,2 a 2,4 |
| inicial → longitud, más allá de la de arriba y de si es la última del párrafo | 0,003 (0,5) | 0,017 (3,3) | 0,019 (2,5) | −2,0 a 2,3 |
| longitud → longitud | 0,170 (13,6) | 0,153 (20,0) | −0,001 (−0,1) | −2,0 a 1,8 |

El enlace está en el primer signo, no en la palabra; no hay «rima». En las lenguas la última letra de una línea anuncia
la primera de la siguiente (texto corrido); en el Voynich no (como en la prueba 27). Las longitudes de líneas seguidas
se parecen en A y B pero no en las estrellas: es la maqueta junto a los dibujos. Lo que la inicial dice de la longitud
viene casi todo de que la última línea del párrafo es corta.

### Quincuagésima quinta prueba: la tabla común en todas las líneas (predicción registrada)

Predicción: `resultados/prueba_tabla_todas_prediccion.json` (2026-12-20 20:17 CET) y copia del script
`resultados/prueba_tabla_todas_lineas_al_registrar.py.txt` (SHA-256 comprobado en la fase `comprobar`). Calibración
con César y Dante: q = 0,20 para T1 (con pesos) y T2 (un sucesor), en el borde de la rejilla.
Comprobación con Boccaccio, Curial e Güelfa, Justinger y Chiampel.

| Predicción | T1 | T2 |
|:--|:--|:--|
| P1 iniciales_bits | sí (95 % dentro de [0,039; 0,118]) | sí (90 % dentro de [0,062; 0,148]) |
| P2 iniciales_bits | no (media 0,072; Voynich 0,085 a 0,143) | sí (media 0,089; Voynich 0,085 a 0,143) |
| P1 misma_inicial_dif | no (75 % dentro de [-2,648; 1,068]) | sí (80 % dentro de [-3,496; 2,411]) |
| P2 misma_inicial_dif | no (media -0,814; Voynich -13,6 a -5,7) | no (media -1,714; Voynich -13,6 a -5,7) |
| P1 sin_iguales_bits | sí (100 % dentro de [0,052; 0,144]) | sí (95 % dentro de [0,077; 0,173]) |
| P2 sin_iguales_bits | no (media 0,089; Voynich 0,095 a 0,113) | sí (media 0,106; Voynich 0,095 a 0,113) |
| P3 iniciales_a2_bits | sí (media -0,007) | sí (media -0,009) |
| P4 r con escribas 2 y 3 | no (0,27 (z 1,6); 0,42 (z 2,5); 0,45 (z 1,9)) | no (0,21 (z 1,4); 0,43 (z 2,6); 0,44 (z 2,0)) |
| P5 rasgos dentro | sí (media 8,1) | sí (media 8,1) |

Con T2 el enlace y el enlace sin parejas iguales caen por fin en el rango del Voynich, pero desaparece la evitación de la
misma inicial y las preferencias de los escribas 2 y 3 ya no se predicen bien (una z de 1,4). Ninguna regla probada da a
la vez la fuerza y la evitación.

### Quincuagésima sexta prueba: ¿rejilla?

Datos: `resultados/prueba_rejilla.csv`. Primera letra de la palabra k de una línea frente a la de la palabra k de la
siguiente (negativos: desde el final; 1 → 2, etc.: desalineadas). Bits (z).

| Posición | Currier A | Currier B | Lenguas, z |
|:--|:--:|:--:|:--:|
| 1 → 1 | 0,165 (19,2) | 0,089 (12,9) | −3,1 a 1,8 |
| 2 → 2 | 0,007 (0,8) | 0,024 (3,6) | −2,0 a 1,6 |
| 3 → 3 | −0,003 (−0,3) | 0,008 (1,1) | −1,8 a 2,9 |
| 4 → 4 | 0,015 (1,3) | 0,010 (1,4) | −1,6 a 2,5 |
| 5 → 5 | −0,004 (−0,3) | 0,010 (1,3) | −0,9 a 2,5 |
| 6 → 6 | −0,005 (−0,3) | −0,003 (−0,4) | −2,1 a 2,1 |
| -1 → -1 | 0,012 (1,4) | 0,010 (1,4) | −2,5 a 1,4 |
| -2 → -2 | 0,025 (2,3) | 0,006 (0,8) | −2,8 a 2,3 |
| -3 → -3 | 0,008 (0,8) | 0,012 (1,8) | −1,4 a 1,5 |
| 1 → 2 | −0,008 (−1,1) | 0,007 (1,0) | −1,6 a 3,0 |
| 2 → 3 | 0,006 (0,5) | 0,016 (2,1) | −2,7 a 3,7 |
| 3 → 4 | 0,008 (0,7) | 0,008 (1,1) | −1,8 a 2,9 |

Solo la primera palabra. Que la misma palabra aparezca justo debajo es tan raro como entre dos líneas cualesquiera.

### Quincuagésima séptima prueba: ¿secuencias de iniciales que se repiten en columna?

Datos: `resultados/prueba_columnas.csv`. cmi: información de la línea i−1 sobre la i+1 sabida la i (bits); rep3 y
rep4: tríos y cuartetos de iniciales presentes en dos páginas o más.

| Grupo | Nulo | Medida | Real | Nulo (media) | z |
|:--|:--|:--|:--:|:--:|:--:|
| Currier A | barajado en la página | cmi | 0,364 | 0,517 | −7,1 |
| Currier A | barajado en la página | rep3 | 212 | 255,6 | −5,9 |
| Currier A | barajado en la página | rep4 | 146 | 80,0 | 8,7 |
| Currier A | Markov de orden 1 | cmi | 0,364 | 0,307 | 2,5 |
| Currier A | Markov de orden 1 | rep3 | 212 | 217,3 | −0,7 |
| Currier A | Markov de orden 1 | rep4 | 146 | 138,9 | 0,8 |
| Currier B | barajado en la página | cmi | 0,382 | 0,452 | −3,8 |
| Currier B | barajado en la página | rep3 | 258 | 320,3 | −8,4 |
| Currier B | barajado en la página | rep4 | 146 | 121,3 | 3,2 |
| Currier B | Markov de orden 1 | cmi | 0,382 | 0,327 | 3,0 |
| Currier B | Markov de orden 1 | rep3 | 258 | 273,8 | −1,8 |
| Currier B | Markov de orden 1 | rep4 | 146 | 167,5 | −2,2 |

Frente a la cadena de Markov de las parejas, apenas queda nada: no hay patrón más largo que las parejas.

### Quincuagésima octava prueba: ¿un contador oculto?

Datos: `resultados/prueba_contador.csv`. Información mutua de la inicial con cada variable, menos el barajado (dentro de
la página, o dentro de escriba y sección para las del libro); «sobre Markov»: frente a la cadena de la prueba 57.

| Grupo | Variable | Bits (z) | Sobre Markov |
|:--|:--|:--:|:--:|
| Currier A | lugar en el párrafo (2.ª a 6.ª o más) | 0,0491 (10,4) | 0,0155 (2,6) |
| Currier A | lugar en la página (1.ª a 12.ª o más) | 0,0176 (2,6) | 0,0076 (1,1) |
| Currier A | paridad del número de línea en la página | −0,0004 (−0,2) | −0,0011 (−0,4) |
| Currier A | paridad del número de línea en el párrafo | 0,0101 (3,8) | 0,0021 (0,4) |
| Currier A | posición del folio en el libro (deciles) | 0,0600 (7,7) | — |
| Currier A | cuadernillo ($Q) | 0,0653 (8,7) | — |
| Currier B | lugar en el párrafo (2.ª a 6.ª o más) | 0,0321 (5,8) | 0,0064 (1,1) |
| Currier B | lugar en la página (1.ª a 12.ª o más) | 0,0039 (0,6) | 0,0105 (2,1) |
| Currier B | paridad del número de línea en la página | 0,0038 (2,2) | 0,0030 (1,4) |
| Currier B | paridad del número de línea en el párrafo | 0,0128 (7,0) | 0,0008 (0,2) |
| Currier B | posición del folio en el libro (deciles) | 0,0272 (5,0) | — |
| Currier B | cuadernillo ($Q) | 0,0145 (3,8) | — |

Control: en 26 lenguas, la inicial frente a la posición en el texto (deciles) da de −0,0058
a 0,0407 bits (z hasta 6,5). Lo que hay dentro de la página
es eco de las parejas (la cadena de Markov lo reproduce casi todo) y lo que hay a lo largo del libro, deriva como la
de cualquier texto. No hay contador.

## Quincuagésima novena prueba: corrección del barajado de las iniciales (2026-12-20)

Script: [analisis/prueba_barajado_sin_autopareja.py](analisis/prueba_barajado_sin_autopareja.py). Semilla 20261259.
Datos: `resultados/prueba_barajado_auditoria.csv` y `resultados/prueba_barajado_resumen.csv`.

El barajado de las pruebas 39-55 repartía las líneas de abajo entre las parejas de la página y podía dar a una pareja su
propia línea de arriba; una línea siempre empieza igual que sí misma, así que el % esperado de misma inicial salía
inflado (4-6 puntos) y el enlace algo desinflado. Se descubrió en la prueba 56. La corrección
(`barajar_abajo` en `analisis/prueba_iniciales_secciones.py`) rechaza esos repartos. Con la variable de entorno
`VOYNICH_BARAJADO_ANTERIOR=1` vuelve el barajado anterior, exacto: así se reprodujeron byte a byte
`resultados/prueba_iniciales_secciones.csv` (prueba 47) y los tres CSV de la comprobación de la prueba 55. Medias frente al rango de los tres tramos del Voynich que sirvieron de objetivo:

| Grupo | Barajado | Enlace (en rango; Voynich) | Misma inicial, puntos | Sin parejas iguales |
|:--|:--|:--:|:--:|:--:|
| Lengua real | anterior | −0,016 (no; Voynich 0,083 a 0,142) | −3,4 (no; −13,9 a −5,8) | −0,002 (no; 0,092 a 0,112) |
| Modelo E7b | anterior | 0,199 (no; Voynich 0,083 a 0,142) | −11,0 (sí; −13,9 a −5,8) | 0,155 (no; 0,092 a 0,112) |
| Modelo C2 | anterior | 0,109 (sí; Voynich 0,083 a 0,142) | −11,4 (sí; −13,9 a −5,8) | 0,058 (no; 0,092 a 0,112) |
| Modelo T2 | anterior | 0,101 (sí; Voynich 0,083 a 0,142) | −1,3 (no; −13,9 a −5,8) | 0,116 (no; 0,092 a 0,112) |
| Lengua real | corregido | 0,004 (no; Voynich 0,096 a 0,168) | 0,3 (no; −8,1 a −3,3) | 0,005 (no; 0,094 a 0,114) |
| Modelo E7b | corregido | 0,209 (no; Voynich 0,096 a 0,168) | −7,4 (sí; −8,1 a −3,3) | 0,159 (no; 0,094 a 0,114) |
| Modelo C2 | corregido | 0,117 (sí; Voynich 0,096 a 0,168) | −8,0 (sí; −8,1 a −3,3) | 0,062 (no; 0,094 a 0,114) |
| Modelo T2 | corregido | 0,112 (sí; Voynich 0,096 a 0,168) | 2,0 (no; −8,1 a −3,3) | 0,119 (no; 0,094 a 0,114) |

Voynich, Currier A entero: enlace 0,136 → 0,165 bits; misma inicial −14,1 → −8,3 puntos. Currier B: 0,071 → 0,087;
−8,4 → −5,8. La evitación de las lenguas era del barajado; la del Voynich es real. El enlace sin parejas iguales no
cambia. Ningún modelo reúne las tres medidas. Las cifras publicadas de las pruebas 39-51 y 55 se dejan como estaban.

## Sexagésima prueba: las dos reglas de iniciales a la vez (predicción registrada) (2026-12-20)

Script: [analisis/prueba_reglas_combinadas.py](analisis/prueba_reglas_combinadas.py) (fases `calibrar` y `comprobar`).
Semilla 20261260. Predicción: `resultados/prueba_reglas_combinadas_prediccion.json` (2026-12-20 20:44 CET) y copia
del script `resultados/prueba_reglas_combinadas_al_registrar.py.txt` (SHA-256 comprobado). Barajado corregido (prueba
59) en todo, también en el objetivo del Voynich, calculado en la calibración: enlace 0,095-0,170,
misma inicial de −8,1 a −3,5, sin parejas iguales 0,095-0,114.

Regla: al empezar cada línea, con probabilidad q, la inicial se elige con la tabla común (del escriba 1) a partir de la
inicial anterior; si aun así repetiría la anterior, con probabilidad p se cambia por otra de la tabla. Calibración en
una rejilla q ∈ {0; 0,1; 0,2; 0,3} × p ∈ {0,5; 0,75; 1} con César y Dante: T1 (con pesos) q = 0,1, p = 0,75;
T2 (un sucesor) q = 0,1, p = 0,50. Comprobación con Ackermann, milanés antiguo, hebreo
(Albo) y árabe (Ibn al-Baytar). Control: tabla de sucesores al azar (TA) con los q y p de T2 (columna derecha).

| Predicción | T1 | T2 (TA en el control) |
|:--|:--|:--|
| P1 iniciales_bits | sí (85 % dentro de [0,116; 0,217]) | no (50 % dentro de [0,114; 0,160]) |
| P1 misma_inicial_dif | no (75 % dentro de [-10,386; -6,570]) | sí (95 % dentro de [-7,432; -0,417]) |
| P1 sin_iguales_bits | sí (90 % dentro de [0,057; 0,147]) | no (55 % dentro de [0,083; 0,151]) |
| P2 iniciales_bits | no (media 0,188; Voynich 0,095 a 0,170) | sí (media 0,141; Voynich 0,095 a 0,170) |
| P2 misma_inicial_dif | no (media -9,696; Voynich -8,104 a -3,492) | sí (media -5,217; Voynich -8,104 a -3,492) |
| P2 sin_iguales_bits | no (media 0,119; Voynich 0,095 a 0,114) | no (media 0,121; Voynich 0,095 a 0,114) |
| P3 iniciales_a2_bits | sí (media 0,014) | sí (media 0,008) |
| P4 r con escribas 2 y 3 | sí (0,33 (z 2,2); 0,51 (z 3,1); 0,48 (z 2,3)) | no (0,34 (z 2,0); 0,44 (z 3,2); 0,40 (z 1,9)) |
| P5 rasgos dentro | sí (media 8,5) | sí (media 8,6) |
| Control r con escribas 2 y 3 |  | sí (-0,05 (z -0,1); 0,09 (z 0,4); 0,03 (z 0,1)) |

T2 deja por primera vez a la vez el enlace y la evitación en el rango del Voynich en textos nuevos; el resto sin parejas
iguales se pasa por poco. Pero los textos nuevos varían más que los de calibración (P1 falla en dos medidas) y una de
las tres correlaciones con los escribas 2 y 3 se queda en z 1,9. T1 sí predice a los escribas 2 y 3, pero se pasa de
fuerza. La tabla al azar no predice nada: el parecido viene de la tabla del escriba 1.

## Sexagésima primera prueba: ¿de dónde sale la tabla de iniciales? (2026-12-20)

Script: [analisis/prueba_origen_tabla.py](analisis/prueba_origen_tabla.py). Semilla 20261261. Datos:
`resultados/prueba_origen_tabla.csv` y `resultados/prueba_origen_tabla_preferidos.csv`.

Tabla de iniciales de líneas seguidas (residuos sin diagonal, como en la prueba 51) frente a cuatro tablas de dentro de
las líneas; z frente a las parejas de líneas barajadas en la página; techo: dos mitades de las páginas.

| Grupo | Comparación | Casillas | r | z | Techo | Mismo sucesor preferido |
|:--|:--|:--:|:--:|:--:|:--:|:--:|
| Currier A | inicial de palabra → inicial de la siguiente (misma línea) | 64 | 0,18 | 1,4 | 0,61 | 2/10 |
| Currier A | inicial de la 1.ª palabra → inicial de la 2.ª (misma línea) | 59 | −0,06 | −0,4 | 0,61 | 1/10 |
| Currier A | última letra de palabra → primera de la siguiente (misma línea) | 39 | −0,10 | −0,5 | 0,61 | 0/7 |
| Currier A | letra → letra siguiente dentro de la palabra | 57 | −0,13 | −0,9 | 0,61 | 0/10 |
| Currier B | inicial de palabra → inicial de la siguiente (misma línea) | 81 | 0,20 | 1,7 | 0,63 | 2/12 |
| Currier B | inicial de la 1.ª palabra → inicial de la 2.ª (misma línea) | 65 | 0,21 | 1,7 | 0,63 | 2/11 |
| Currier B | última letra de palabra → primera de la siguiente (misma línea) | 52 | −0,12 | −0,8 | 0,63 | 0/10 |
| Currier B | letra → letra siguiente dentro de la palabra | 75 | −0,06 | −0,5 | 0,63 | 0/12 |
| A frente a B | iniciales de líneas seguidas: A frente a B | 59 | 0,59 | 4,1 | — | 2/10 |

Sucesores preferidos:

- Currier A, inicial de palabra → inicial de la siguiente (misma línea): c→d, d→c, f→s, k→s, o→l, p→s, q→c, s→q, t→s, y→k
- Currier A, inicial de la 1.ª palabra → inicial de la 2.ª (misma línea): c→d, d→c, f→s, k→s, o→a, p→s, q→c, s→t, t→s, y→t
- Currier A, última letra de palabra → primera de la siguiente (misma línea): d→a, k→c, o→r, p→c, s→a, t→c, y→q
- Currier A, letra → letra siguiente dentro de la palabra: c→h, d→a, f→c, k→c, o→l, p→c, q→o, s→h, t→c, y→k
- Currier A, iniciales de líneas seguidas: c→o, d→t, f→o, k→d, o→q, p→d, q→c, s→q, t→o, y→o
- Currier B, inicial de palabra → inicial de la siguiente (misma línea): a→o, c→l, d→s, f→d, k→d, l→r, o→a, p→s, q→c, s→q, t→s, y→c
- Currier B, inicial de la 1.ª palabra → inicial de la 2.ª (misma línea): c→l, d→c, f→o, k→s, l→q, o→l, p→o, q→c, s→a, t→y, y→r
- Currier B, última letra de palabra → primera de la siguiente (misma línea): a→l, d→y, f→o, k→c, l→k, o→l, p→c, s→a, t→s, y→q
- Currier B, letra → letra siguiente dentro de la palabra: a→i, c→h, d→y, f→c, k→a, l→k, o→k, p→c, q→o, s→h, t→a, y→t
- Currier B, iniciales de líneas seguidas: a→d, c→t, d→q, f→d, k→o, l→t, o→q, p→o, q→c, s→p, t→p, y→d

La tabla del margen no es la gramática de dentro de las líneas (r ≤ 0,21, ninguna z por encima de 2, frente a un techo
de 0,6), pero la de A se parece a la de B (r 0,59, z 4,1). Es una regla aparte, común a las dos «lenguas».

## Pruebas 62 a 69: dónde vive la regla del margen (2026-12-20)

### Sexagésima segunda y tercera pruebas: copistas medievales y verso, con líneas reales

Script: [analisis/prueba_lineas_reales.py](analisis/prueba_lineas_reales.py). Semilla 20261262. Datos:
`resultados/prueba_lineas_reales.csv`.

Hasta ahora las lenguas se medían cortadas en líneas artificiales. Aquí, líneas reales: las de los manuscritos latinos de
CREMMA (siglos XII-XVI, transcritos línea a línea; 21 carpetas, de ellas 15 con 150 parejas o más) y siete textos en
verso con sus versos (estrofas como párrafos, 40 versos por página). Mismas medidas que en las pruebas 52-59, barajado
corregido. Control: la «rima» (el mismo cálculo con la última letra de cada línea, a una y a dos líneas).

| Texto | Líneas | Enlace (bits) | z | Misma inicial: real / esperado (%) | Rima a 1 / a 2 líneas (bits) |
|:--|:--:|:--:|:--:|:--:|:--:|
| Voynich, Currier A | 1557 | 0,164 | 19,9 | 6,0 / 14,3 | −0,003 / 0,004 |
| Voynich, Currier B | 2477 | 0,088 | 14,7 | 9,8 / 15,7 | 0,016 / 0,006 |
| Arras-861 | 350 | −0,004 | −0,1 | 6,1 / 5,7 | — |
| BIS-193 | 598 | −0,007 | −0,2 | 3,8 / 4,5 | — |
| CCCC-MSS-236 | 160 | −0,045 | −0,9 | 5,2 / 5,5 | — |
| CLM13027 | 609 | 0,035 | 1,1 | 3,7 / 4,4 | — |
| H318 | 414 | −0,034 | −0,8 | 5,7 / 5,0 | — |
| Latin16195 | 430 | 0,031 | 0,8 | 4,7 / 5,1 | — |
| Latin6395 | 622 | 0,009 | 0,3 | 7,3 / 5,8 | — |
| Latin8236 | 205 | −0,067 | −1,2 | 6,0 / 7,0 | — |
| LaurentianusPluteus33.31 | 201 | 0,020 | 0,4 | 8,7 / 7,3 | — |
| LaurentianusPluteus53.08 | 216 | 0,033 | 0,7 | 9,0 / 5,7 | — |
| Mazarine915 | 418 | −0,021 | −0,6 | 4,4 / 3,8 | — |
| PalLat373 | 432 | −0,008 | −0,3 | 5,2 / 6,2 | — |
| SBB_PK_Hdschr25 | 232 | −0,033 | −0,7 | 7,0 / 6,4 | — |
| UBL758 | 460 | −0,008 | −0,3 | 4,1 / 5,0 | — |
| WettF0015 | 380 | 0,051 | 1,6 | 2,4 / 4,1 | — |
| CREMMA, todos los manuscritos juntos | 6422 | 0,008 | 1,2 | 6,2 / 5,6 | −0,002 / 0,017 |
| Italiano antiguo (Dante) | 14259 | 0,010 | 4,9 | 5,6 / 8,0 | −0,005 / 1,954 |
| Alemán medio (Nibelungos) | 10044 | 0,004 | 1,7 | 19,5 / 18,9 | 0,922 / 0,029 |
| Occitano (trovadores, Lommatzsch) | 5743 | 0,019 | 4,4 | 10,3 / 10,4 | 0,255 / 0,177 |
| Occitano (Peire Raimon) | 932 | 0,035 | 2,0 | 11,2 / 10,3 | 0,484 / 0,285 |
| Persa (Hafez) | 9246 | 0,008 | 3,4 | 9,5 / 9,5 | −0,247 / 0,533 |
| Turco anatolio en verso | 2743 | 0,041 | 5,1 | 12,1 / 9,4 | 0,885 / 0,052 |
| Chagatai (gacelas de Atayi) | 214 | 0,018 | 0,4 | 12,0 / 8,9 | −0,154 / 0,607 |

Los copistas latinos no enlazan las iniciales (juntos, 0,008 bits, z 1,2; manuscrito a manuscrito, z de −1,2 a 1,6) ni
evitan la misma inicial. El verso tampoco: de 0,004 a 0,036 bits, de dos a cuarenta veces menos que el Voynich, y solo
Dante evita algo la misma inicial (−2,4 puntos). La medida sí ve el verso: la rima sale muy fuerte donde la hay
(Nibelungos 0,92 bits; *terza rima* de Dante a dos versos, 1,95). En el Voynich el final de línea no rima.

### Sexagésima cuarta prueba: ¿cruza la cadena los párrafos y las páginas?

Script: [analisis/prueba_cadena_margen.py](analisis/prueba_cadena_margen.py). Semilla 20261264. Datos:
`resultados/prueba_cadena_margen.csv`.

| Grupo | Parejas de líneas | Parejas | Enlace (bits) | z | Misma inicial: real / esperado (%) | Potencia (z > 2) |
|:--|:--|:--:|:--:|:--:|:--:|:--:|
| Currier A | Dentro del párrafo (barajado en la página) | 1299 | 0,164 | 20,8 | 6,0 / 14,3 | — |
| Currier A | Dentro del párrafo (barajado en lengua y sección) | 1299 | 0,177 | 24,4 | 6,0 / 13,8 | — |
| Currier A | Entre párrafos de la misma página | 144 | 0,016 | 0,3 | 3,5 / 6,8 | 85 % |
| Currier A | Entre páginas seguidas | 113 | −0,046 | −0,9 | 2,7 / 2,7 | 68 % |
| Currier B | Dentro del párrafo (barajado en la página) | 1980 | 0,088 | 12,3 | 9,8 / 15,6 | — |
| Currier B | Dentro del párrafo (barajado en lengua y sección) | 1980 | 0,098 | 15,2 | 9,8 / 13,7 | — |
| Currier B | Entre párrafos de la misma página | 414 | 0,021 | 0,9 | 5,1 / 5,4 | 100 % |
| Currier B | Entre páginas seguidas | 82 | −0,043 | −0,7 | 6,1 / 5,6 | 18 % |

La cadena se corta en cada párrafo: entre la última línea de un párrafo y la primera del siguiente no hay enlace, aunque
con ese número de parejas el enlace de dentro del párrafo se vería en el 85 % (A) y el 100 % (B) de las submuestras.
Entre páginas tampoco, pero con poca potencia (68 % y 18 %). Límite: la primera línea de párrafo empieza casi siempre
con una horca.

### Sexagésima quinta prueba: ¿se escribió aparte la columna de iniciales?

Script: [analisis/prueba_tinta_margen.py](analisis/prueba_tinta_margen.py). Semilla 20261265. Datos:
`resultados/prueba_tinta_margen.csv` (a partir de `resultados/prueba_tinta_palabras_detalle.csv`, prueba 49; 100
páginas).

Oscuridad de cada palabra, descontado en cada página un ajuste de grado 2 en la posición horizontal y vertical;
intervalos remuestreando páginas.

| Medida | Valor | IC 95 % | Parejas |
|:--|:--:|:--:|:--:|
| r_columna | 0,05 | −0,05 a 0,14 | 766 |
| r_vertical_2 | −0,07 | −0,15 a 0,02 | 766 |
| r_vertical_ultima | −0,07 | −0,18 a 0,03 | 766 |
| r_fila_1_2 | 0,27 | 0,13 a 0,39 | 866 |
| r_fila_2_3 | 0,05 | −0,11 a 0,21 | 866 |
| corte_1_2 | 7,45 | 6,89 a 8,03 | — |
| corte_2_3 | 7,63 | 6,97 a 8,40 | — |
| columna_menos_vertical_2 | 0,11 | −0,00 a 0,22 | — |
| columna_menos_vertical_ultima | 0,12 | −0,03 a 0,26 | — |
| columna_menos_fila_1_2 | −0,22 | −0,41 a −0,03 | — |
| corte_1_2_menos_2_3 | −0,18 | −0,85 a 0,48 | — |

No hay pasada aparte: la primera palabra se parece en tinta a la segunda de su línea (r 0,27) y apenas a la primera de la
línea siguiente (r 0,05), y el salto de tinta entre las palabras 1 y 2 no es mayor que entre la 2 y la 3.

### Sexagésima sexta prueba: etiquetas, radios y anillos

Script: [analisis/prueba_etiquetas_anillos.py](analisis/prueba_etiquetas_anillos.py). Semilla 20261266. Datos:
`resultados/prueba_etiquetas_anillos.csv`.

| Unidad | Páginas | Parejas | Enlace (bits) | z | Misma inicial: real / esperado (%) |
|:--|:--:|:--:|:--:|:--:|:--:|
| Etiquetas | 57 | 830 | 0,013 | 0,8 | 45,2 / 44,2 |
| Radios y sectores | 11 | 129 | −0,033 | −0,8 | 31,0 / 31,5 |
| Vueltas de anillo | 27 | 10 | −0,114 | −0,7 | 30,0 / 33,5 |
| Líneas de párrafo (en páginas con etiquetas o diagramas) | 45 | 715 | 0,095 | 6,8 | 8,4 / 16,9 |

La regla es de las líneas de párrafo: ni las etiquetas seguidas ni los radios enlazan sus iniciales, y en esas mismas
páginas las líneas de párrafo sí. Límite: el orden de las etiquetas es el de la transliteración; las vueltas de anillo
son solo 10 parejas.

### Sexagésima séptima prueba: ajuste fino de la regla combinada (predicción registrada)

Script: [analisis/prueba_ajuste_reglas.py](analisis/prueba_ajuste_reglas.py) (reutiliza sin cambios
`analisis/prueba_reglas_combinadas.py`, cuya huella se guarda con la predicción). Semilla 20261267. Predicción:
`resultados/prueba_ajuste_reglas_prediccion.json` (2026-12-20T21:21:16+01:00), con copia del script en
`resultados/prueba_ajuste_reglas_al_registrar.py.txt`. Datos: `resultados/prueba_ajuste_reglas_{calibracion,comprobacion,correlaciones,veredicto}.csv`.

Calibración con César, Dante, el occitano y los Nibelungos; rejilla q ∈ {0,05; 0,075; 0,1; 0,125} × p ∈ {0,5; 0,75};
tablas T2 (un sucesor) y T3 (los dos sucesores de más peso de T1). Elegidas: T2 q 0,075, p 0,50
(distancia 1,33); T3 q 0,100, p 0,50 (distancia 1,09).
Comprobación con cuatro textos que ninguna prueba de iniciales había usado: piamontés antiguo, hebreo (Nissim de Gerona),
árabe (Ibn Battuta) y turco anatolio (Dede Korkut).

| Variante | Predicción | Medida | Cumple | Valor |
|:--:|:--:|:--|:--:|:--|
| T2 | P1 | iniciales_bits | sí | 80 % dentro de [0,071; 0,155] |
| T2 | P1 | misma_inicial_dif | sí | 95 % dentro de [-7,704; -0,626] |
| T2 | P1 | sin_iguales_bits | sí | 85 % dentro de [0,052; 0,139] |
| T2 | P2 | iniciales_bits | sí | media 0,119; Voynich 0,096 a 0,170 |
| T2 | P2 | misma_inicial_dif | sí | media -5,097; Voynich -8,129 a -3,562 |
| T2 | P2 | sin_iguales_bits | sí | media 0,103; Voynich 0,094 a 0,116 |
| T2 | P3 | iniciales_a2_bits | sí | media 0,002 |
| T2 | P4 | r con escribas 2 y 3 | no | 0,29 (z 2,0); 0,47 (z 2,7); 0,40 (z 1,8) |
| T2 | P5 | rasgos dentro | sí | media 8,5 |
| T3 | P1 | iniciales_bits | sí | 90 % dentro de [0,068; 0,150] |
| T3 | P1 | misma_inicial_dif | sí | 90 % dentro de [-7,156; -1,908] |
| T3 | P1 | sin_iguales_bits | sí | 95 % dentro de [0,052; 0,153] |
| T3 | P2 | iniciales_bits | sí | media 0,110; Voynich 0,096 a 0,170 |
| T3 | P2 | misma_inicial_dif | sí | media -5,165; Voynich -8,129 a -3,562 |
| T3 | P2 | sin_iguales_bits | sí | media 0,104; Voynich 0,094 a 0,116 |
| T3 | P3 | iniciales_a2_bits | sí | media 0,000 |
| T3 | P4 | r con escribas 2 y 3 | no | 0,33 (z 2,3); 0,39 (z 2,5); 0,32 (z 1,3) |
| T3 | P5 | rasgos dentro | sí | media 8,2 |
| TA | Control | r con escribas 2 y 3 | sí | -0,17 (z -1,1); 0,12 (z 0,7); -0,15 (z -0,6) |

Cumple cuatro de cinco predicciones en las dos tablas; P4 falla por poco (un grupo, o dos en T2, con z ≤ 2). El control
TA no se parece a ningún escriba.

### Sexagésima octava prueba: ¿forma de los signos u orden de alfabeto?

Script: [analisis/prueba_forma_tabla.py](analisis/prueba_forma_tabla.py). Semilla 20261268. Datos:
`resultados/prueba_forma_tabla.csv` y `resultados/prueba_forma_tabla_ciclo.csv`.

Familias de forma definidas a mano antes de mirar: horcas (k, t, p, f), redondos (o, a, y, d), curvas abiertas (c, s, e),
trazos (i, r, l, n, m) y q; altura: altos (k, t, p, f, d, l) y bajos.

| Grupo | Rasgo | Casillas con el mismo rasgo | Diferencia de residuo | z | p (evitación) |
|:--|:--|:--:|:--:|:--:|:--:|
| Todas las líneas | familia de forma | 15 | −0,82 | −1,5 | 0,082 |
| Todas las líneas | altura | 38 | 0,58 | 1,4 | 0,940 |
| Currier A | familia de forma | 10 | −1,34 | −2,4 | 0,017 |
| Currier A | altura | 28 | 0,60 | 1,3 | 0,911 |
| Currier B | familia de forma | 13 | −0,51 | −1,1 | 0,142 |
| Currier B | altura | 34 | 0,36 | 0,9 | 0,839 |

Orden cíclico (búsqueda local; nulo útil: la tabla real con los sucesores reetiquetados):

| Grupo | Mejor orden cíclico | z sin enlace | z reetiquetado | p | Sucesores preferidos distintos |
|:--|:--|:--:|:--:|:--:|:--:|
| Todas las líneas | t → y → k → d → l → f → s → p → o → q → c → t | 13,2 | 0,8 | 0,22 | 7/11 |
| Currier A | s → t → y → o → q → c → p → k → d → s | 5,2 | 1,0 | 0,27 | 5/9 |
| Currier B | c → t → y → d → l → s → p → k → o → q → c | 9,8 | 1,2 | 0,09 | 6/10 |

Solo hay un indicio de evitar signos de la misma familia en A (p 0,017, que no resiste seis comparaciones). No hay orden
de alfabeto: el mejor ciclo no supera al reetiquetado y los sucesores preferidos se concentran en pocos signos.

### Sexagésima novena prueba: ¿es un mensaje la columna de iniciales?

Script: [analisis/prueba_columna_mensaje.py](analisis/prueba_columna_mensaje.py). Semilla 20261269. Datos:
`resultados/prueba_columna_mensaje.csv`.

Columna de iniciales (A: 1557 signos, 13 distintos; B: 2477, 15 distintos) descifrada por sustitución con trigramas de
letras de cada lengua, frente a 10 cadenas de Markov con las mismas parejas; control: un trozo de la lengua cifrado.

| Lengua | Letras | Columna A (z) | Columna B (z) | Control con mensaje (z) |
|:--|:--:|:--:|:--:|:--:|
| Latín (César) | 22 | −0,6 | −1,5 | 31,0 |
| Español (Quijote) | 23 | 0,2 | −0,6 | 18,4 |
| Italiano (Manzoni) | 23 | 0,3 | −0,2 | 9,4 |
| Alemán (Fontane) | 23 | −0,3 | −0,5 | 11,8 |
| Inglés (Austen) | 23 | 0,2 | −1,2 | 24,7 |
| Alemán temprano (Ackermann) | 23 | 0,5 | 1,9 | 2,6 |
| Alemán medio (Nibelungos) | 22 | −0,6 | −1,2 | 4,0 |
| Occitano (trovadores) | 23 | −0,9 | −5,4 | 15,3 |
| Italiano antiguo (Dante) | 23 | −0,1 | −0,6 | 2,7 |
| Italiano antiguo (Boccaccio) | 22 | −0,4 | −1,9 | 3,9 |
| Hebreo (Albo) | 21 | 1,3 | −1,5 | 20,1 |
| Hebreo (Nissim de Gerona) | 21 | 0,6 | −0,9 | 22,8 |
| Árabe (Ibn Battuta) | 22 | 0,2 | −1,0 | 8,5 |
| Árabe (Ibn al-Baytar) | 22 | −0,4 | −1,9 | 18,1 |
| Catalán (Muntaner) | 23 | −0,2 | −0,9 | 25,2 |
| Catalán (Curial e Güelfa) | 23 | −0,4 | −0,0 | 25,2 |
| Veneciano antiguo | 23 | −0,9 | −0,0 | −1,9 |
| Milanés antiguo | 23 | 0,5 | −0,5 | 2,9 |
| Piamontés antiguo | 23 | −0,5 | 0,5 | 24,0 |
| Alemánico (Justinger) | 23 | 0,3 | 0,3 | 30,5 |
| Romanche (Chiampel) | 23 | 1,0 | −2,0 | 6,4 |
| Turco anatolio (Dede Korkut) | 22 | −0,8 | −0,5 | 50,8 |
| Turco anatolio en verso | 22 | 0,6 | 0,5 | 23,6 |
| Persa (Saadi) | 22 | −0,4 | −0,9 | 25,3 |
| Persa (Hafez) | 22 | −0,3 | −0,0 | 16,9 |
| Chagatai (Sayf Sarayi) | 22 | 0,1 | 0,5 | 22,3 |

Ninguna lengua encaja mejor que las columnas falsas (z máxima 1,3 en A y 1,9 en B); el control se reconoce en 25 de 26
lenguas (falla el veneciano; débil, z de 2,6 a 4,0, en cinco textos).

## Pruebas 70 y 71: una sola tabla de parejas (2026-12-20)

### Septuagésima prueba: ¿tiene el escriba 2 en el herbario B otra tabla?

Script: [analisis/prueba_tabla_escriba2.py](analisis/prueba_tabla_escriba2.py). Semilla 20261270. Datos:
`resultados/prueba_tabla_escriba2_repartos.csv` y `resultados/prueba_tabla_escriba2_potencia.csv`.

Tabla de residuos de las pruebas 51 y 61, con el esperado exacto del barajado corregido (prueba 59). Repartos: se juntan
las páginas de dos grupos y se reparten al azar con el mismo número de páginas que los reales (1000 veces); p = parte de
repartos con r ≤ la real. Techo (dos mitades de las páginas): herbario A 0,54; farmacia A 0,38; estrellas B 0,48;
balneológica B 0,50; herbario B 0,20.

| Grupo | Frente a | Parejas | r real | r de los repartos | z | p |
|:--|:--|:--:|:--:|:--:|:--:|:--:|
| E1 herbario A | E1 farmacia A | 1022 / 180 | 0,67 | 0,54 ± 0,13 | 1,0 | 0,858 |
| E1 herbario A | E3 estrellas B | 1022 / 767 | 0,44 | 0,58 ± 0,10 | −1,4 | 0,097 |
| E1 herbario A | E2 balneológica B | 1022 / 650 | 0,45 | 0,57 ± 0,11 | −1,1 | 0,127 |
| E1 herbario A | E2 herbario B | 1022 / 211 | 0,41 | 0,52 ± 0,12 | −0,9 | 0,167 |
| E1 farmacia A | E3 estrellas B | 180 / 767 | 0,32 | 0,52 ± 0,09 | −2,1 | 0,021 |
| E1 farmacia A | E2 balneológica B | 180 / 650 | 0,61 | 0,59 ± 0,08 | 0,2 | 0,571 |
| E1 farmacia A | E2 herbario B | 180 / 211 | 0,52 | 0,43 ± 0,14 | 0,6 | 0,730 |
| E3 estrellas B | E2 balneológica B | 767 / 650 | 0,43 | 0,59 ± 0,07 | −2,3 | 0,015 |
| E3 estrellas B | E2 herbario B | 767 / 211 | 0,33 | 0,51 ± 0,09 | −1,9 | 0,034 |
| E2 balneológica B | E2 herbario B | 650 / 211 | 0,48 | 0,57 ± 0,08 | −1,1 | 0,142 |

Cada grupo frente a los otros cuatro juntos (añadido a posteriori): herbario A p 0,058; farmacia A 0,924; estrellas B
0,083; balneológica B 0,280; herbario B 0,248.

Potencia: 300 submuestras de páginas con tantas parejas como el herbario B, frente a la tabla del escriba 1 (sin las
páginas de la submuestra), z frente a 60 barajados.

| Origen | r con el escriba 1: mediana [p10; p90] | z mediana | z > 2 | Percentil del herbario B (r / z) |
|:--|:--:|:--:|:--:|:--:|
| E2 herbario B (real, 211 parejas) | 0,48 | 2,5 | — | — |
| E2 balneológica B | 0,48 [0,27; 0,61] | 2,2 | 63 % | 49 / 66 |
| E3 estrellas B | 0,37 [0,11; 0,56] | 1,9 | 44 % | 78 / 84 |
| E1 herbario A | 0,56 [0,41; 0,69] | 2,9 | 92 % | 22 / 26 |

El herbario B no tiene otra tabla: es lo esperable con 211 parejas. Las cuatro comparaciones con las estrellas salen algo
bajas (z de −2,3 a −1,4), pero ninguna resiste diez comparaciones y frente al resto da p 0,083.

### Septuagésima primera prueba: ¿son q, o y d una clase?

Script: [analisis/prueba_signos_embudo.py](analisis/prueba_signos_embudo.py). Semilla 20261271. Datos:
`resultados/prueba_signos_embudo_concentracion.csv` y `resultados/prueba_signos_embudo.csv`.

| Grupo | Sucesores preferidos distintos (barajado, p) | Preferidos en q, o, d (barajado, p) |
|:--|:--:|:--:|
| Currier A | 5/9 (6,1; 0,219) | 7 (3,8; 0,013) |
| Currier B | 7/10 (6,8; 0,791) | 5 (3,8; 0,302) |

Bits del enlace sobre el barajado (parejas de inicial distinta) con el sucesor reducido a dos clases:

| Grupo | Sucesor medido como | Bits | z | Parte del enlace |
|:--|:--|:--:|:--:|:--:|
| Currier A | exacto | 0,0752 | 10,6 | 100 % |
| Currier A | {q, o, d} frente al resto (puesto 25 de 35 tríos) | 0,0064 | 2,3 | 9 % |
| Currier A | mejor partición de A: {q, s, t} | 0,0505 | 17,8 | 67 % |
| Currier A | mejor partición de B: {c, q} (validación) | 0,0245 | 8,8 | 33 % |
| Currier A | alternancia 2 × 2 (clase arriba → clase abajo) | 0,0029 | 3,1 | 4 % |
| Currier B | exacto | 0,0633 | 11,7 | 100 % |
| Currier B | {q, o, d} frente al resto (puesto 60 de 84 tríos) | 0,0042 | 1,9 | 7 % |
| Currier B | mejor partición de B: {c, q} | 0,0271 | 12,1 | 43 % |
| Currier B | mejor partición de A: {q, s, t} (validación) | 0,0181 | 8,9 | 29 % |
| Currier B | alternancia 2 × 2 | 0,0004 | 0,7 | 1 % |

A posteriori, cada sucesor solo frente al resto: q recoge el 45 % (A) y el 34 % (B) del enlace; c, el 21 % y el 29 %;
d, 20 % y 12 %; o, 8 % y 18 %. Maqueta (líneas interiores): las que empiezan por q, o o d son +0,24 palabras más
largas en A (z 2,5) y no en B (z −0,2); la línea de arriba, sin diferencia (z 1,5 y −1,4).

q, o y d no son una clase: la regla es una tabla de parejas concretas, con «¿empieza la siguiente por q?» como pieza
mayor.

## Pruebas 72 a 79: el origen de la regla del margen y lo que queda abierto (2026-12-21)

Primera tanda escrita con la plantilla fija (antes de mirar, resultado, límite). Solo la prueba 72 tiene predicción
registrada y sellada; las demás son descriptivas y lo dicen. Repetidas el 2026-12-21 en una carpeta aparte, con otra
semilla de hash de Python (`verificar_resultados.py . repetir 72 … 79`): todos los archivos salen idénticos byte a byte,
salvo los dos de la 78, iguales hasta el último decimal (diferencia relativa ≤ 1e-12).

### Septuagésima segunda prueba: ¿tiene el escriba 3 una tabla propia? (predicción registrada)

Script: [analisis/prueba_tabla_estrellas.py](analisis/prueba_tabla_estrellas.py). Semilla 20261272. Datos:
`resultados/prueba_tabla_estrellas_prediccion.json`, `resultados/prueba_tabla_estrellas_calibracion.csv` y
`resultados/prueba_tabla_estrellas.csv`.

**Antes de mirar.**
- *Pregunta*: la tabla de las estrellas (escriba 3) salió algo distinta en la prueba 70. Si la diferencia es del
  escriba, su texto fuera de las estrellas seguirá mejor la tabla de las estrellas que la del resto de los grupos.
  Si es de la sección o ruido, no.
- *Datos apartados*, que no se usaron para hacer ninguna tabla:
  - escriba 3 fuera: 3SA, 3HB y 3H sin lengua, con 125 parejas en 9 páginas;
  - control: los grupos de los escribas 1, 2, 4 y 5 que no entran en las tablas, con 359 parejas en 25 páginas.
- *Medida*:
  - Δ = parecido a la tabla de las estrellas − parecido a la del resto, con los residuos tipificados de cada tabla;
  - G = Δ(escriba 3 fuera) − Δ(control);
  - p = parte de 2000 repartos de páginas entre los dos conjuntos con G ≥ el real.
- *Regla escrita antes*:
  - con potencia ≥ 0,5, p < 0,05 apoya una tabla del escriba 3 y p ≥ 0,05 apoya una sola tabla;
  - con potencia < 0,5, la prueba no es informativa, dé lo que dé.
- *Control positivo*: 300 simulaciones con páginas de las propias estrellas haciendo de «escriba 3 fuera». La potencia
  fue 0,28, así que la prueba quedó **declarada no informativa antes de comprobar**.
- *Lo ya visto*: la prueba 70.
- *Sello*: commit local `8b294ad`, 2026-12-21 01:34, antes de la fase de comprobación.

**Resultado.**

| Comparación | Parejas (páginas) | Δ escriba 3 | Δ control | G | z | p |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Registrada: escriba 3 fuera frente al control | 125 (9) / 359 (25) | −0,298 | −0,070 | −0,228 | −2,8 | 0,998 |
| Descriptiva: solo el herbario B del escriba 3 | 52 (7) / 359 (25) | −0,391 | −0,070 | −0,321 | −3,4 | 0,998 |
| Descriptiva: solo las estrellas en Currier A | 73 (2) / 359 (25) | −0,233 | −0,070 | −0,163 | −1,0 | 0,871 |

El veredicto registrado es «no informativa». Descriptivamente, el texto del escriba 3 fuera de las estrellas sigue la tabla del
resto **mejor** que la de las estrellas, y más que el control (G −0,23, z −2,8): lo contrario de una tabla propia del
escriba. Si las estrellas tienen algo distinto, sería de la sección.

**Límite.** Fuera de las estrellas el escriba 3 tiene solo 125 parejas; la potencia (0,28) no permite afirmar una
sola tabla, solo que no hay indicio de una tabla del escriba.

### Septuagésima tercera prueba: ¿depende la inicial del final de la línea anterior?

Script: [analisis/prueba_final_anterior.py](analisis/prueba_final_anterior.py). Semilla 20261273. Datos:
`resultados/prueba_final_anterior.csv`.

**Antes de mirar.**
- *Pregunta*: si la inicial dependiera del final de la línea de arriba (último signo F o última palabra W), la regla
  sería de contacto a través del salto de línea, no de margen.
- *Esperado*:
  - si es de margen, I(A;B|F) ≈ I(A;B) e I(F;B|A) ≈ 0;
  - si es de contacto, al revés.
- *Control positivo*: los manuscritos latinos de CREMMA (prueba 62), donde una palabra cortada en el salto de línea
  liga el final con la inicial.
- *Segunda parte*: repetición independiente de una observación de A. Bouchard (Round 7, 2026): en Currier B el
  último signo cambia según el párrafo siga o no. Está hecha con código propio, sin usar el suyo.
- *Nulos*:
  - 200 barajados corregidos de la prueba 59;
  - para el final de párrafo, 2000 repartos dentro de página × tramo de longitud.
- *Lo ya visto*: la prueba 54, que vio que la última letra no anuncia la inicial.
- Prueba descriptiva, sin predicción registrada.

**Resultado.** Exceso sobre el barajado, en bits (z):

| Texto | I(A;B) | I(F;B) | I(W;B) | I(F;B\|A) | I(A;B\|F) |
|:--|:--:|:--:|:--:|:--:|:--:|
| Voynich, Currier A | 0,165 (19,8) | −0,006 (−0,8) | −0,001 (−0,1) | −0,029 (−1,9) | 0,142 (8,9) |
| Voynich, Currier B | 0,087 (12,0) | −0,004 (−0,8) | −0,009 (−1,0) | −0,012 (−1,0) | 0,079 (6,3) |
| Latín, CREMMA (control) | 0,008 (1,1) | 0,083 (10,7) | 0,027 (4,7) | 0,035 (3,3) | −0,041 (−3,9) |

El último signo de la línea de arriba cambia según el párrafo siga o se cierre:

| Texto | Líneas (cierran) | Divergencia, exceso (z; p) | Signos con diferencia |
|:--|:--:|:--:|:--|
| Currier A | 1323 (255) | 0,004 (1,9; 0,043) | «d» 1,2 % frente a 4,1 % (z −2,8) |
| Currier B | 1989 (487) | 0,015 (5,0; 0,0005) | «y» 50,5 % frente a 39,5 % (z 4,2); «m» 8,2 % frente a 20,0 % (z −3,6) |
| Latín, CREMMA | 6396 (26) | −0,001 (−1,3; 0,92) | — |

El enlace sigue entero sabiendo el final de arriba (86 % en A, 91 % en B), y el final no añade nada. En latín ocurre lo
contrario: es el final de la línea el que anuncia la inicial siguiente. La regla es de margen. Se confirma, con
nuestras medidas, la observación de Bouchard: en Currier B la línea que cierra párrafo acaba más en «y» y menos en
«m». En A el efecto es pequeño.

**Límite.** Los nulos de la parte A son el barajado de la página; un efecto del final muy pequeño (< 0,01 bits) no se
vería. En CREMMA hay muy pocas líneas marcadas como fin de párrafo (26).

### Septuagésima cuarta prueba: ¿qué tienen en común las líneas que empiezan por q?

Script: [analisis/prueba_lineas_q.py](analisis/prueba_lineas_q.py). Semilla 20261274. Datos: `resultados/prueba_lineas_q.csv`.

**Antes de mirar.**
- *Pregunta*: «¿empieza la siguiente por q?» es la pieza mayor de la regla (prueba 71). ¿Son las líneas q un tipo de
  línea aparte, con otros rasgos?
- *Rasgos*: 9 en las líneas que no abren párrafo, comparados con los de las demás líneas de la misma página.
- *Nulo*: la marca «empieza por q» repartida al azar dentro de cada página, 2000 veces.
- *Corrección*: Bonferroni, 9 rasgos × 2 lenguas, p < 0,0028.
- *Dos preguntas más*: si las palabras con q que abren línea son las mismas que las de dentro de la línea, y si las
  líneas q que siguen a una línea con o, d o s difieren de las demás líneas q.
- *Lo ya visto*: la prueba 71, donde las líneas q, o y d eran algo más largas en A.
- Prueba descriptiva.

**Resultado.**
- Currier A, 190 líneas q de 1299: pasan la corrección dos diferencias pequeñas.
  - La línea de arriba es algo más larga que lo esperado dentro de la página (7,64 frente a 7,59 palabras; z 3,7).
  - Las palabras con q que abren línea no son las mismas que las de dentro de la línea (divergencia 0,078 frente a
    0,047; z 3,6; p 0,001). Abren más con qotchor, qotchy y qotor.
- Currier B, 295 líneas q de 1973: nada pasa la corrección.
- No difieren en ningún rasgo:
  - posición en el párrafo, cierre del párrafo, último signo e inicial de la segunda palabra;
  - palabras con q dentro de la línea;
  - el final de la línea de arriba.
- Añadido tras ver los datos: en A, las líneas q que siguen a o, d o s están más abajo en el párrafo (0,54 frente a
  0,35; z 2,8). No pasa la corrección.

Las líneas q no son un tipo de línea; son, ante todo, una inicial distinta.

**Límite.** Solo se miden rasgos de forma y lugar; el contenido de la línea queda fuera.

### Septuagésima quinta prueba: la segunda línea del párrafo y la longitud de la línea

Script: [analisis/prueba_segunda_linea.py](analisis/prueba_segunda_linea.py). Semilla 20261275. Datos:
`resultados/prueba_segunda_linea.csv`.

**Antes de mirar.**
- *Pregunta*: quedaban dos efectos pequeños sin explicar.
  - La inicial depende algo del lugar en el párrafo (prueba 58).
  - La inicial depende de la longitud de la línea (prueba 54).
- *Hipótesis*:
  - la preferencia de la 2.ª línea es la tabla aplicada a la primera línea, que empieza casi siempre por un signo de
    patas;
  - la longitud depende de la inicial porque la primera palabra de cada inicial tiene su propia longitud.
- *Refutación*: que quede información después de descontar la inicial de arriba (A2, A3) o la primera palabra (B2).
- *Nulo*: 2000 repartos dentro de los estratos indicados.
- Prueba descriptiva.

**Resultado.** Exceso en bits (z):

| Medida | Currier A | Currier B |
|:--|:--:|:--:|
| A1 2.ª línea frente a interiores | 0,015 (1,2) | 0,028 (2,4) |
| A2 … descontando la inicial de arriba | 0,008 (2,5) | 0,007 (1,3) |
| A3 … y la longitud | 0,002 (0,8) | 0,000 (−0,1) |
| B1 inicial y longitud de la línea | −0,027 (−2,7) | −0,011 (−1,1) |
| B2 inicial y longitud sin la primera palabra | −0,016 (−1,6) | −0,021 (−1,9) |
| B3 inicial y longitud de la primera palabra | 0,024 (1,7) | 0,096 (7,2) |

En la 2.ª línea hay más «d» (A, +17 puntos) u «o» (B, +15) y menos «q» (−13). Casi todo se va al descontar la
inicial de la línea de arriba y la longitud. Lo que la inicial dice de la longitud está en la primera palabra (B3 en
B); sin ella no queda nada. Los dos restos de las pruebas 54 y 58 quedan explicados.

**Límite.** Con tres tramos de longitud; un efecto fino de la longitud dentro de cada tramo no se mediría.

### Septuagésima sexta prueba: ¿cambia la tabla a lo largo del libro?

Script: [analisis/prueba_deriva_tabla.py](analisis/prueba_deriva_tabla.py). Semilla 20261276. Datos:
`resultados/prueba_deriva_tabla.csv`.

**Antes de mirar.**
- *Pregunta*: si la regla fuera un hábito que se va formando, las páginas cercanas tendrían tablas más parecidas que
  las lejanas.
- *Medida*:
  - las páginas de cada grupo, en orden del libro, se cortan en bloques seguidos (6, 4 y 4) y se calcula la
    correlación de las tablas de residuos entre bloques;
  - pendiente = cambio de r por bloque de distancia;
  - nulo: 1000 órdenes de páginas al azar;
  - deriva = pendiente negativa.
- *Control positivo*: la frecuencia de las iniciales, que cambia a lo largo del libro (prueba 58).
- *Comparaciones*: 3 grupos.
- Prueba descriptiva.

**Resultado.**

| Grupo | Medida | r vecinos | r más lejos | Pendiente (azar) | z | p |
|:--|:--|:--:|:--:|:--:|:--:|:--:|
| E1 herbario A (1022 parejas, 95 páginas) | tabla | 0,43 | 0,17 | −0,073 (−0,001) | −2,3 | 0,017 |
| E1 herbario A | frecuencias (control) | 0,86 | 0,76 | −0,021 (0,000) | −1,9 | 0,041 |
| E2 balneológica B (650, 19) | tabla | 0,40 | 0,38 | +0,012 (0,000) | 0,1 | 0,56 |
| E2 balneológica B | frecuencias | 0,91 | 0,98 | +0,029 (+0,002) | 0,7 | 0,79 |
| E3 estrellas B (767, 22) | tabla | 0,37 | 0,52 | +0,039 (−0,003) | 0,5 | 0,67 |
| E3 estrellas B | frecuencias | 0,82 | 0,98 | +0,058 (−0,001) | 1,6 | 0,97 |

En el herbario A, que ocupa varios cuadernillos, la tabla se aleja algo con la distancia (p 0,017; 0,05 tras corregir
por tres grupos), al mismo ritmo que la frecuencia de las iniciales. En las secciones B, que son cortas, no cambia. Se
ve una deriva lenta dentro del herbario A, no un hábito que se forme en todo el libro. Si un escriba vuelve a
empezar la regla en cada sección, no se puede distinguir.

**Límite.** Los bloques de las secciones B son pocas páginas seguidas: una deriva lenta no se vería en ellas.

### Septuagésima séptima prueba: el diccionario estricto en todas las lenguas

Scripts: [analisis/prueba_diccionario_estricto_todas.py](analisis/prueba_diccionario_estricto_todas.py), que resume, y
[analisis/prueba_aciertos_longitud.py](analisis/prueba_aciertos_longitud.py), que desglosa por longitud; los descifrados
se hacen con `analisis/prueba_alpino_diccionario_estricto.py <lengua>` sin cambios
(semilla 20261210, semilla 20261216 y semilla 20261217). Datos: `resultados/prueba_diccionario_estricto_todas.csv`, `resultados/prueba_diccionario_estricto_latín.csv`, `resultados/prueba_diccionario_estricto_italiano.csv`, `resultados/prueba_diccionario_estricto_alemán.csv`, `resultados/prueba_diccionario_estricto_alemán_medieval.csv`, `resultados/prueba_diccionario_estricto_occitano_medieval.csv`, `resultados/prueba_diccionario_estricto_italiano_medieval.csv`, `resultados/prueba_diccionario_estricto_hebreo_medieval.csv`, `resultados/prueba_diccionario_estricto_arabe_medieval.csv`, `resultados/prueba_diccionario_estricto_catalan_medieval.csv`, `resultados/prueba_diccionario_estricto_norte_italia_medieval.csv` y
`resultados/prueba_aciertos_longitud_<lengua>.csv` (con su `_palabras.json`) para el alemán medieval, el occitano
medieval, el italiano y el chagatai.

**Antes de mirar.**
- *Pregunta*: en el descifrado verboso, una palabra contaba como acierto si aparecía una sola vez en el texto de
  entrenamiento. En textos de OCR eso incluye restos que no son palabras. ¿Queda algún exceso del Voynich sobre los
  textos sin significado al contar solo las palabras vistas al menos dos veces?
- *Qué se hace*: las pruebas 14, 15 y 22 lo hicieron en cinco lenguas; aquí se completan las otras diez con el mismo
  script, sin cambios, y se resumen las quince.
- *Comparación*: frente al mejor de los ocho textos sin significado (cuatro Voynich falsos de Markov y cuatro
  autocopias G4) en la misma semilla. «Supera» = en las tres semillas.
- *Esperado*: si el exceso venía de restos de OCR, desaparece.
- *Control positivo*: el control cifrado se sigue descifrando con el diccionario estricto.
- Prueba descriptiva.

**Resultado.** Aciertos con el diccionario estricto (% de palabras, media de tres semillas; * = lengua nueva):

| Lengua | Control cifrado | Voynich A | Voynich B | Mejor texto sin significado | Semillas en que A / B lo superan |
|:--|:--:|:--:|:--:|:--:|:--:|
| Alemánico | 71,3 | 25,9 | 26,5 | 27,9 | 0 / 0 |
| Romanche | 57,8 | 26,6 | 29,6 | 34,7 | 0 / 1 |
| Turco anatolio | 57,1 | 21,4 | 24,7 | 22,4 | 0 / 3 |
| Persa | 67,6 | 41,4 | 38,0 | 42,6 | 0 / 0 |
| Chagatai | 52,2 | 15,0 | 13,3 | 13,0 | 3 / 2 |
| Latín * | 34,7 | 8,7 | 8,8 | 10,0 | 0 / 1 |
| Italiano * | 73,8 | 15,7 | 19,7 | 15,3 | 2 / 3 |
| Alemán * | 65,2 | 18,7 | 17,3 | 19,8 | 1 / 0 |
| Alemán medieval * | 72,8 | 32,0 | 36,4 | 30,9 | 3 / 3 |
| Occitano medieval * | 58,4 | 28,0 | 26,3 | 25,9 | 3 / 1 |
| Italiano antiguo * | 72,2 | 26,0 | 23,8 | 24,6 | 2 / 1 |
| Hebreo medieval * | 74,0 | 39,5 | 35,7 | 39,0 | 1 / 0 |
| Árabe medieval * | 38,1 | 45,7 | 45,4 | 46,1 | 0 / 2 |
| Catalán medieval * | 74,8 | 29,8 | 29,0 | 32,0 | 0 / 0 |
| Veneciano y milanés * | 49,2 | 19,5 | 19,6 | 25,2 | 0 / 0 |

El control se sigue descifrando en todas (35-75 %). El Voynich queda al nivel de los textos sin significado salvo en
cinco lenguas, donde los supera por pocos puntos en las tres semillas: alemán medieval (A y B), occitano medieval (A),
italiano (B), chagatai (A) y turco anatolio (B, ya visto en la prueba 15).

Añadido tras ver los datos: desglose por longitud con el código de la prueba 15 en las cuatro lenguas nuevas de esa
lista (el turco ya se desglosó en la prueba 15: cadenas de tres letras). El exceso está casi todo en palabras
de tres letras (y de cuatro en el alemán medieval B: 8,1 % frente a 3,4 % de los nulos). En palabras de cinco o más
letras:
- el Voynich B saca algo más que los nulos con el alemán medieval (0,53 % frente a ≤ 0,32 %) y con el italiano (1,23 %
  frente a ≤ 0,33 %);
- son unas pocas palabras repetidas que cambian de una semilla a otra («innen», «dinen»; «storto» y «torto» en una sola
  semilla);
- el control da 25,3 % y 44,1 %.

El descifrado no produce texto legible en ninguna lengua.

**Límite.** El diccionario estricto quita los restos de OCR, pero no las cadenas cortas que cualquier texto acierta
por azar; esa es la causa del exceso que queda.

### Septuagésima octava prueba: el generador sin significado completo, con la regla del margen

Script: [analisis/prueba_generador_completo.py](analisis/prueba_generador_completo.py). Semilla 20261278. Datos:
`resultados/prueba_generador_completo.csv` y `resultados/prueba_generador_completo_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: ¿llega a la vez a todos los rasgos medidos un generador sin significado que junta lo ya ajustado, sin
  ajustar nada nuevo?
  - Escriba: el candidato 1 de la búsqueda de la prueba 36.
  - Regla del margen: la de la prueba 67 con la tabla T3 (q 0,1, p 0,5).
  - Párrafos: cortados con las longitudes de Currier B.
- *Rasgos*: 19.
  - los 12 del tablero de la prueba 36;
  - los 4 de iniciales;
  - 3 nuevos: el final de arriba sabiendo la inicial (prueba 73), el último signo al cerrar párrafo (73) y la
    longitud de la primera palabra (75).
- *Bandas*: como en la prueba 36.
- *Textos*: César y Dante, más los cuatro textos nuevos de la prueba 67, con dos semillas cada uno.
- *Comparación*: el mismo escriba sin la regla.
- *Lo ya visto*: la prueba 67, donde P5 mantenía 8 de los 12 rasgos.
- Prueba descriptiva, sin predicción registrada.

**Resultado.** Rasgos dentro de la banda, media de 12 ejecuciones:

| Sistema | Tablero (12) | Iniciales (4) | Nuevos (3) | Total (19) | Mínimo-máximo |
|:--|:--:|:--:|:--:|:--:|:--:|
| Escriba + regla del margen | 8,2 | 3,7 | 2,7 | 14,5 | 13-17 |
| Escriba sin la regla | 8,4 | 0,8 | 2,4 | 11,7 | 10-14 |

La regla del margen añade las iniciales sin estropear el resto. Lo que más falla, con o sin regla, son tres rasgos:

| Rasgo | Ejecuciones fuera, de 12 | Generador | Banda |
|:--|:--:|:--:|:--:|
| Efecto de principio de línea | 11 | 0,19 | 0,25-0,58 |
| Parecido de palabras cercanas | 7 | 1,49 | 1,27-1,45 |
| Entropía h2 | 8 | 2,21 | 1,91-2,17 |

Ninguna ejecución entra en los 19 rasgos.

Añadido tras ver los datos: el efecto del cierre de párrafo en el último signo vale 0,0005 en el generador, que no
tiene ese gesto, y entra igual en la banda (−0,011 a 0,035), porque Currier A apenas lo tiene. Ese rasgo no distingue.

**Límite.**
- Un solo escriba, el de la prueba 36, sin reajustar.
- Las bandas mezclan A y B, que difieren en el efecto de cierre.
- El efecto de principio de línea sigue sin reproducirse: el generador no da a la primera palabra de la línea una
  forma propia.

### Septuagésima novena prueba: rasgos finos de las plantas y vocabulario de la página

Script: [analisis/prueba_plantas_finas.py](analisis/prueba_plantas_finas.py). Semilla 20261279. Datos:
`resultados/prueba_plantas_finas.csv` y `resultados/prueba_plantas_finas_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 23 no vio relación entre el dibujo y el texto con color y reparto de la pintura. ¿Aparece con
  la forma de la planta?
- *Rasgos*: 15, medidos en las imágenes de 2000 px ya descargadas.
  - raíz: lo pintado abajo y la anchura de la franja baja;
  - hojas: número, tamaño, borde y relleno;
  - flores: manchas no verdes en la mitad de arriba;
  - porte, simetría y centro de masas;
  - partes azul, roja-parda y amarilla.
- *Medida*: el contraste de la prueba 23, con parejas de la misma lengua de Currier y distinto cuadernillo y el nulo
  barajado dentro de lengua y escriba, 2000 veces.
- *Corrección*: Bonferroni ×3, por los tres juegos de rasgos: finos, los de la prueba 23 y los dos juntos.
- *Comprobación de que los rasgos ven algo*: el parecido dentro del cuadernillo.
- *Control positivo*: el de la prueba 23.
- *Lo ya visto*: la prueba 23, sin relación tras el control.
- Prueba descriptiva.

**Resultado.** Páginas: 119.

| Rasgos | Todas las parejas: ρ (p) | Misma lengua, distinto cuadernillo: ρ (nulo; p) | Dentro del cuadernillo (p) |
|:--|:--:|:--:|:--:|
| Finos | 0,016 (0,088) | 0,016 (0,008; 0,30) | +0,031 (0,021) |
| Prueba 23 | 0,065 (0,0005) | 0,028 (0,019; 0,29) | +0,030 (0,0015) |
| Finos + prueba 23 | 0,053 (0,0005) | 0,030 (0,019; 0,25) | +0,026 (0,0015) |

Control positivo con los rasgos finos: con el 2, el 5 y el 10 % de palabras ligadas al dibujo, se detectan las cinco
réplicas (ρ 0,05; 0,13; 0,20).

Los rasgos finos ven los cuadernillos, igual que los gruesos. Aun así, el texto no se parece más entre páginas con
plantas de forma parecida una vez controladas lengua, escriba y cuadernillo (p 0,30; 0,90 con Bonferroni). La
relación de la prueba 23 sin control (ρ 0,065) se debe a la cercanía en el libro; con la forma de la planta, ni eso.

**Límite.** Rasgos automáticos de la pintura, no una identificación botánica. Hojas sueltas de la página contigua en el
borde de la foto pueden colarse en algunos rasgos.

## Pruebas 80 y 81: el dibujo a resolución completa y el cierre de párrafo (2026-12-21)

La 80 usa las imágenes a resolución completa del herbario, descargadas para ella (ver `datos/PROCEDENCIA.md`), y tiene
predicción registrada y sellada. La 81 es descriptiva y no descarga nada. Repetidas el 2026-12-21 en una carpeta
aparte, con otra semilla de hash de Python (`verificar_resultados.py . repetir 80 81`): los ocho archivos salen idénticos
byte a byte.

### Octogésima prueba: detalle de las plantas a resolución completa (predicción registrada)

Script: [analisis/prueba_plantas_detalle.py](analisis/prueba_plantas_detalle.py). Semilla 20261280. Datos:
`resultados/prueba_plantas_detalle_prediccion.json`, `resultados/prueba_plantas_detalle_rasgos.csv`,
`resultados/prueba_plantas_detalle_calibracion.csv`, `resultados/prueba_plantas_detalle.csv` y
`resultados/prueba_plantas_detalle_resolucion.csv`. Imágenes: `datos/raw/beinecke/herbario_full/` (120 páginas, de 2601
a 3010 px de ancho, 284.770.685 bytes).

**Antes de mirar.**
- *Pregunta*: las pruebas 23 (color) y 79 (forma a 700 px) no vieron relación entre el dibujo y el texto de la página.
  ¿Aparece con el detalle que solo se ve a resolución completa?
- *Rasgos de detalle* (8), con todas las imágenes igualadas a 2600 px de ancho:
  - tinta: parte de trazo oscuro fino en la caja de la planta y parte de esa tinta en el tercio de abajo (raíces);
  - borde de las hojas: rugosidad del verde frente al verde suavizado y dimensión fractal del contorno;
  - nervios: parte del verde cruzada por trazos más oscuros que su entorno;
  - textura fina y detalle relativo (energía a 1,5 px frente a 6 px: lo que se pierde al reducir);
  - trazos finos sueltos en la mitad de abajo (pelos de raíz, zarcillos).
- *Juegos*: detalle, los 15 rasgos de la prueba 79 medidos a 2600 px (mismo código, sin reducir a 700) y los dos juntos.
- *Medida*: el contraste de la prueba 23 (parejas de la misma lengua de Currier y distinto cuadernillo, nulo barajando
  dentro de lengua y escriba, 2000 veces), con Bonferroni ×3.
- *Regla escrita antes*: si el control positivo detecta al menos 4 de 5 réplicas con un 5 % de palabras ligadas al
  dibujo, la prueba es informativa; p Bonferroni < 0,05 en alguno de los tres juegos refuta la predicción («sin
  relación»).
- *Control positivo*: el de la prueba 23, sobre **textos barajados entre páginas** de la misma lengua y escriba, para no
  mirar la relación real. Con el 2, 5 y 10 % de palabras ligadas, se detectan 3, 5 y 5 de 5 réplicas: informativa.
- *Comprobación de que los rasgos ven algo* (parecido dentro del cuadernillo menos fuera): detalle +0,020 (p 0,13);
  finos a 2600 px +0,032 (p 0,018); juntos +0,032 (p 0,013).
- *Lo ya visto*: las pruebas 23 y 79 en las mismas páginas.
- *Sello*: commit local `70da045`, 2026-12-21 08:44, antes de la fase de comprobación (predicción, copia del script y
  rasgos).

**Resultado.** Páginas: 119.

| Rasgos | Todas las parejas: ρ (p) | Misma lengua, distinto cuadernillo: ρ (nulo) | p | p Bonferroni |
|:--|:--:|:--:|:--:|:--:|
| Detalle | 0,038 (0,007) | 0,030 (0,025) | 0,37 | 1,00 |
| Finos a 2600 px | 0,025 (0,022) | 0,029 (0,014) | 0,14 | 0,43 |
| Detalle + finos a 2600 px | 0,054 (0,0005) | 0,045 (0,022) | 0,065 | 0,19 |

**Se cumple la predicción: sin relación.** Como en las pruebas 23 y 79, sin control hay una relación pequeña
(ρ 0,025-0,054), que es la de páginas cercanas en el libro; dentro de la misma lengua y fuera del cuadernillo
desaparece. Los 15 rasgos de la prueba 79 apenas cambian con la resolución: ordenan las páginas igual a 700 y a 2600 px
(Spearman de 0,89 a 0,998, mediana 0,96).

**Límite.** Los rasgos de tinta cuentan también el texto escrito dentro de la caja de la planta, y los de detalle solo
ven el cuadernillo con p 0,13: pueden ser en parte ruido. La resolución completa es 1,3-1,5 veces la de 2000 px; más
detalle no existe en las imágenes públicas.

### Octogésima primera prueba: el último signo de la línea que cierra párrafo, por escriba y sección

Script: [analisis/prueba_cierre_grupos.py](analisis/prueba_cierre_grupos.py). Semilla 20261281. Datos:
`resultados/prueba_cierre_grupos.csv` y `resultados/prueba_cierre_grupos_perfiles.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 73 repitió una observación de A. Bouchard: en Currier B la línea que cierra párrafo acaba más en
  «y» y menos en «m» (z 5,0); en A, apenas (z 1,9). ¿Es un hábito común a escribas y secciones, como la tabla de
  iniciales, o cosa de un grupo?
- *Medidas*:
  1. por grupo de escriba, sección y lengua con al menos 30 líneas que cierran párrafo (seis grupos): divergencia del
     último signo entre las líneas que cierran y las que siguen, con la marca de cierre barajada dentro de la página y
     del tramo de longitud (2000 veces), Bonferroni ×6;
  2. Currier B con y sin las estrellas del escriba 3, que aportan más de la mitad de sus cierres;
  3. perfil común: correlación media, entre parejas de grupos, del exceso cierra − sigue de cada signo sobre su nulo.
- Como en la 73, quedan fuera las líneas que abren párrafo.
- *Lo ya visto*: la prueba 73 (B y A enteros). Prueba descriptiva, sin predicción registrada.

**Resultado.**

| Grupo | Cierran / líneas | Exceso (bits) | z | p (Bonferroni) | «y» cierra / sigue | «m» cierra / sigue |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Escriba 3, estrellas, B | 272 / 767 | 0,040 | 5,3 | 0,0005 (0,003) | 45,6 / 30,3 % | 9,2 / 29,5 % |
| Escriba 1, herbario, A | 200 / 1046 | 0,003 | 1,3 | 0,10 (0,60) | 33,5 / 31,8 % | 10,5 / 9,6 % |
| Escriba 2, balneológica, B | 86 / 650 | 0,007 | 1,8 | 0,055 (0,33) | 62,8 / 50,5 % | 1,2 / 8,5 % |
| Escriba 1, farmacéutica, A | 44 / 180 | 0,012 | 1,1 | 0,14 (0,81) | 47,7 / 32,4 % | 11,4 / 18,4 % |
| Escriba 2, herbario, B | 43 / 212 | 0,030 | 2,1 | 0,031 (0,19) | 62,8 / 32,5 % | 7,0 / 25,4 % |
| Escriba 2, texto, B | 30 / 144 | −0,008 | −0,4 | 0,62 (1,00) | 56,7 / 33,3 % | 20,0 / 24,6 % |
| Currier B sin las estrellas | 202 / 1190 | 0,005 | 1,7 | 0,064 | 57,4 / 43,9 % | 7,4 / 15,4 % |
| Currier B, solo las estrellas | 285 / 799 | 0,038 | 5,1 | 0,0005 | 45,6 / 30,9 % | 8,8 / 29,0 % |

Perfil común: correlación media 0,17 entre los seis grupos (azar 0,00; p 0,095). Las estrellas, la balneológica, el
herbario B y la farmacéutica se parecen entre sí (r de 0,51 a 0,94); el herbario A y la sección de texto, no.

**El efecto del cierre de párrafo es sobre todo de las estrellas.** Solo el escriba 3 en las estrellas resiste la
corrección (z 5,3). En el resto de Currier B va en la misma dirección (más «y», menos «m») pero sin significación
(z 1,7), y en el herbario A no aparece. A diferencia de la tabla de iniciales, no se puede afirmar que sea un hábito
compartido: puede ser una forma de terminar las entradas cortas de las estrellas, cuyos párrafos tienen de dos a
cuatro líneas en el 83 % de los casos (en el herbario A, en el 33 %; recuento añadido tras ver los datos).

**Límite.** Los grupos pequeños (30-86 cierres) tienen poca potencia; que no resistan la corrección no prueba que no
tengan el efecto. En las estrellas, cerrar párrafo y cerrar entrada son lo mismo.

## Prueba 82: los pliegos del herbario (2026-12-21)

**Propuesta: Astra_6.3** (`Codex_contribution/2026-12-21_09-14_tres_experimentos.md`, experimento 1). Los cambios de
diseño y la ejecución son de Claude y se detallan en el apartado. Es la versión automática: la de observadores humanos
que pedía la propuesta no se ha hecho.

### Octogésima segunda prueba: ¿se reconocen los pliegos solo por los dibujos? (predicción registrada)

Scripts: [analisis/prueba_pliegos.py](analisis/prueba_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_pliegos_adicional.py](analisis/prueba_pliegos_adicional.py). Semilla 20261282. Datos:
`resultados/prueba_pliegos_prediccion.json`, `resultados/prueba_pliegos_rasgos.csv`,
`resultados/prueba_pliegos_calibracion.csv`, `resultados/prueba_pliegos.csv` y `resultados/prueba_pliegos_detalle.csv`.
Imágenes: las de la prueba 80.

**Antes de mirar.**
- *Pregunta*: un pliego doblado da dos hojas. Dadas las hojas ya separadas por cuadernillo y mano, ¿se parecen más las
  plantas de las dos hojas de un mismo pliego que las de las demás parejas posibles?
- *Qué cambia frente a la propuesta*: se añaden los cuadernillos A, B y C (de una sola mano), con lo que hay 23 pliegos
  en vez de 12 (1.004.653.125 soluciones; 4,94 aciertos por azar). La medida principal es el parecido medio de las
  parejas verdaderas, más sensible que contar aciertos, que también se dan. Se controlan los pliegos centrales, cuyas
  hojas se tocan, y se comparan las páginas de la misma cara de la piel con las de caras opuestas. Quedan fuera la hoja
  13 (falta la 12) y los pliegos 26-31, 41-48, 43-46 y 50-55, que se deducen solo por la mano.
- *Dibujo*: a 1000 px se separa la planta del texto, del pergamino y de los **calcos** de pintura de otras páginas, que en
  un pliego central delatarían la pareja. Rasgos sin color ni tamaño: silueta, estructura (orientación de bordes,
  grosores, piezas) y formas locales del borde. El color de la pintura se mide aparte.
- *Regla escrita antes*: hay señal de pliego si p < 0,05 en el contorno, si sigue con p < 0,05 sin los pliegos centrales
  y si al quitar cada cuadernillo p no pasa de 0,10. Si solo se cumple lo primero, «indicio sin confirmar». Lo demás es
  secundario y no decide. *Predicción*: sin señal (p ≥ 0,05).
- *Control positivo*, con pliegos **falsos** para no mirar los verdaderos: se sortea un emparejamiento y en una parte de
  las parejas una página se cambia por una copia deformada de otra (girada, estirada, reflejada, con trozos que
  faltan). Se detecta el 54 % de las veces con un 20 % de parejas copiadas, el 86 % con un 30 % y el 99,8 % con un
  50 %; sin copias, el 6,5 %. Informativa. Con un parecido la mitad de fuerte, el 56 % con un 30 % de parejas. El
  parecido entre dos hojas es el de su mejor pareja de páginas, elegido aquí por su potencia.
- *Los rasgos ven algo*: las páginas de la misma mano se parecen más que las de manos distintas del mismo cuadernillo
  (p 0,021, pliegos distintos), y el recto y el verso de una hoja, más que los de hojas distintas (p 0,001).
- *Lo ya visto*: al ajustar el recorte se vieron páginas de las dos hojas de siete pliegos (11-14, 17-24, 20-21, 27-30,
  42-47, 49-56 y 52-53), sin medir su parecido ni usarlo para ajustar nada. Layfield y Davis (2026) ya citan 10v-15r y
  33v-40r como parejas visuales.
- *Sello*: commit local `ade5620`, 2026-12-21 11:26, antes de la fase de comprobación.

**Resultado.**

| Medida | Pliegos | Valor (azar) | p |
|:--|:--:|:--:|:--:|
| **Principal: parecido de contorno** | 23 | 0,270 (0,212) | 0,027 |
| Condición: sin los pliegos centrales | 15 | 0,248 (0,205) | 0,082 |
| Condición: quitando un cuadernillo cada vez | 19-21 | — | 0,006 a 0,088 |
| Secundaria: solo los 12 pliegos de la propuesta | 12 | 0,290 (0,229) | 0,055 |
| Secundaria: aciertos de la mejor solución | 23 | 8 (4,95) | 0,15 |
| Secundaria: aciertos en los 12 de la propuesta | 12 | 5 (3,20) | 0,25 |
| Secundaria: contorno sin el efecto de la distancia | 23 | 0,059 (0,005) | 0,036 |
| Secundaria: misma cara menos caras opuestas | 23 | −0,026 (−0,014) | 0,64 |
| Secundaria: parecido de color | 23 | 0,423 (0,281) | 0,006 |

**Indicio sin confirmar en el contorno.** La medida principal va contra la predicción (p 0,027), pero falla la condición
de los pliegos centrales (p 0,082). No basta para reconstruir el libro: la mejor solución acierta 8 pliegos de 23, algo que
el azar iguala el 15 % de las veces.

*Añadido tras ver los datos* (`resultados/prueba_pliegos_adicional.csv` y `prueba_pliegos_adicional_paginas.csv`):
- El indicio de contorno depende de un pliego. Sin el 20-21, que es central y tiene dos matas de hoja menuda (20r y 21r,
  parecido 0,80), p sube a 0,13. El parecido se ve también en las imágenes: no es un fallo del recorte.
- El **color** es más estable: p 0,0015 sin los pliegos centrales, y como mucho 0,021 al quitar cualquier cuadernillo. Era
  una de las seis medidas secundarias; con Bonferroni ×6, p 0,034.

Lo más compatible con esto es que las hojas de un pliego se **pintaran** en la misma tanda, más que un plan de dibujo
por pliegos. La propuesta ya preveía ese caso. Coincide con la idea de Layfield y Davis de que los pliegos se decoraron
antes de encajarlos, pero no la demuestra, y no dice nada del orden de encuadernación.

**Límite.** El color no decidía la prueba y pide una confirmación propia. Las dos hojas de un pliego son la misma piel: un
envejecimiento parecido del pigmento o del pergamino podría dar parte del parecido, aunque el color se mide respecto al
fondo de cada página. El control positivo usa copias deformadas de la misma planta; un aire de familia más débil se
detectaría peor. Los rasgos automáticos no ven lo que vería una persona. La atribución de manos y pliegos es la de ZL3b.

## Recuento previo: la farmacia como índice del herbario (2026-12-21)

**Propuesta: Astra_6.3** (experimento 2 de `Codex_contribution/2026-12-21_09-14_tres_experimentos.md`). Es una
comprobación de viabilidad, **no una prueba numerada**: no lleva número. Script:
[analisis/recuento_farmacia.py](analisis/recuento_farmacia.py), semilla 20261283. Datos:
`resultados/recuento_farmacia_correspondencias.csv`, `recuento_farmacia_resumen.csv` y `recuento_farmacia_potencia.csv`.

*Pregunta*: la propuesta mide si los fragmentos de una misma fila de la farmacia remiten a plantas de un mismo pliego del
herbario. ¿Hay correspondencias bastantes para verlo? Se cuentan las publicadas por R. Zandbergen (voynich.nu, con la
numeración de Th. Petersen y las de J. Stolfi) y se contrastan con los comentarios de ZL3b, que recogen los nueve casos
de «misma planta».

| Correspondencias | Número (de 239 fragmentos) | Parejas en la misma fila | Del mismo pliego (azar) | p | Potencia si la mitad viene del pliego de su fila |
|:--|:--:|:--:|:--:|:--:|:--:|
| Misma planta | 9 | 3 | 1 (0,33) | 0,33 | 0 % |
| Misma planta o cierto parecido | 30 | 5 | 1 (0,37) | 0,33 | 11 % |
| Todas, con las que solo da Petersen | 34 | 8 | 1 (0,50) | 0,44 | 27 % |

El azar baraja los destinos dentro de cada página farmacéutica, como pide la propuesta.

**No es viable tal como está planteada.**
- La propuesta excluye las correspondencias publicadas. Son 34 de 239 fragmentos, y seguras solo nueve: lo que quedara
  por encontrar sería más dudoso que lo ya publicado.
- Aun usándolas todas, solo hay ocho parejas en la misma fila. Con las nueve seguras, ningún resultado puede llegar a
  p < 0,05.
- Haría falta unas 80 correspondencias correctas para detectar el efecto con seguridad (99 % si la mitad de los fragmentos
  viene del pliego de su fila; 40 % si además la mitad de las correspondencias son erróneas). Con 40 correctas, el
  52 %. El cálculo es optimista: supone que un pliego, con cuatro páginas, puede surtir una fila de hasta diez fragmentos.
- Reservar un pliego tampoco es posible: hay tres farmacéuticos, y en el 100-101 no hay ninguna correspondencia segura.

*Descriptivo*: la única pareja que cumple la hipótesis es 18v y 23r, contiguas en la última fila de 102r2 y en la misma cara
de un mismo pliego. Zandbergen ya lo señala. Una sola pareja es compatible con el azar.

**Límite.** Las páginas web se leyeron con una herramienta automática, dos veces por separado y con el mismo resultado; solo
los nueve casos seguros tienen además el contraste de ZL3b. La lista de M. Knowles, que Zandbergen describe como amplia y
con muchos casos dudosos, no se ha encontrado enlazada y no está contada. No se ha descargado ninguna imagen.

## Antecedentes del enlace de iniciales (búsqueda del 2026-12-21)

Hasta hoy este informe y los README llamaban «hallazgo nuevo» al enlace entre iniciales de línea (prueba 39) sin haber
buscado antecedentes. **No es nuevo.** tavie lo presentó en el Voynich Day de 2024 y lo resumió en el foro voynich.ninja el
8 de agosto de 2024 ([hilo 4343](https://www.voynich.ninja/thread-4343.html), leído directamente), con el nombre de
«Vertical Impact Effect».

| Fecha | Quién | Qué describe |
|:--:|:--|:--|
| 08-08-2024 | tavie, voynich.ninja, hilo 4343 | El primer signo de una línea depende del de la línea de arriba. Escriba 1 (herbario A): casi no hay o-o (una, frente a más de 40 esperadas), sobran o-q e y-o, faltan q-q. Escriba 2 (balneológica): faltan q-q, sobran d-q. En los dos sobran q-ch y q-sh. s-s no se evita |
| 01-10-2026 | takrobat, voynich.ninja, hilo 6139 | Ciclo d → q → y → d (319 pasos frente a 191 al revés); solo cuenta la línea anterior; en A y B. Atribuye el efecto a tavie y a MarcoP |
| 20-12-2026 | A. Bouchard, GitHub, incidencia 32 | Recuento en ZL3b e IT2a: la repetición es 1,5-1,6 veces menor que por azar; sobran o→q y q→ch. Cita a tavie |

Lo que se midió aquí de forma independiente coincide: evitar la repetición, o→q, d→q y q→c, y que no llega a dos líneas. En
las fuentes consultadas **no se ha encontrado descrito** lo siguiente, que no prueba que sea nuevo: que la cadena se corta en
cada párrafo (prueba 64) y no está en las etiquetas (66); que la tabla es común a los escribas y la de uno predice a otros
con la predicción registrada (51, 55, 67); que no es la gramática de dentro de la línea (61); y que no aparece en 25 lenguas,
ni en copistas latinos ni en poesía con sus líneas reales (39, 62, 63).

**Límite.** Muchas respuestas del foro solo se ven con cuenta y no se han leído. Un participante recuerda un hilo anterior
sobre la secuencia de primeros signos, sin enlace ni fecha. Los hilos 6139 y la incidencia 32 los leyó una herramienta
automática. No se han revisado listas de correo antiguas. Se ha quitado «hallazgo nuevo» del informe y de los README.

## Pruebas 83 y 84: el gesto de principio de línea y el texto por pliegos (2026-12-21)

### Octogésima tercera prueba: el generador con un gesto propio al empezar la línea (predicción registrada)

Scripts: [analisis/prueba_gesto_inicio.py](analisis/prueba_gesto_inicio.py) y, añadido tras ver el resultado,
[analisis/prueba_gesto_inicio_adicional.py](analisis/prueba_gesto_inicio_adicional.py). Semilla 20261283. Datos:
`resultados/prueba_gesto_inicio_prediccion.json`, `resultados/prueba_gesto_inicio_calibracion.csv`,
`resultados/prueba_gesto_inicio.csv`, `resultados/prueba_gesto_inicio_rasgos.csv`,
`resultados/prueba_gesto_inicio_perfil.csv` y `resultados/prueba_gesto_inicio_veredicto.csv`.

**Antes de mirar.**
- *Pregunta*: al generador sin significado de la prueba 78 le falla sobre todo el principio de línea. ¿Se arregla, sin
  estropear lo demás, si el escriba marca la primera palabra de algunas líneas con un signo de principio de línea?
- *Gesto*: con probabilidad e, un signo sacado de una lista fija de pesos: lo que sobra de cada signo al abrir línea, medido
  solo en el escriba 1 (y, t, p, q, o, f). D, la principal, lo pone delante de la palabra; C, secundaria, cambia la primera
  letra. Después actúa la regla del margen, sin cambios.
- *Ajuste*: un solo número. e = 0,6 en las dos, elegido con cuatro textos mirando solo el efecto de principio de línea. La
  primera rejilla acababa en 0,5 y se amplió, antes de sellar, porque el mejor valor caía en el borde.
- *Predicciones para D*, con seis textos sin usar en pruebas de iniciales ni del generador, dos semillas cada uno:
  - P1: el efecto de principio de línea, en su banda en 10 de 12 ejecuciones o más.
  - P2: la media de rasgos dentro sube 0,7 o más frente a las mismas ejecuciones sin gesto.
  - P3: los otros 18 rasgos no bajan más de 0,5.
  - P4: el perfil por signos se parece al de los escribas 2 y 3 (r > 0,5; p < 0,05 con Bonferroni ×2).
  - P5: la primera palabra es más larga que las demás en la medida del Voynich, en 10 de 12 o más.
  - P6: ninguna ejecución llega a los 19 rasgos.
- *Regla*: el gesto se da por bueno si se cumplen P1 a P4.
- *Lo ya visto*: los rasgos sin gesto (prueba 78) y, en la calibración, que D alarga la primera palabra: P5 estaba medio vista.
- *Sello*: commit local `4d23f25`, antes de comprobar.

**Resultado.**

| Predicción | D: signo delante | C: cambia la letra (secundaria) |
|:--|:--:|:--:|
| P1: principio de línea en su banda | 12 de 12, **sí** | 12 de 12, sí |
| P2: rasgos dentro, frente a 14,8 sin gesto | 13,4, **no** | 13,8, no |
| P3: los otros 18 rasgos | −2,3, **no** | −1,9, no |
| P4: perfil de los escribas 2 y 3 | r 0,66 y 0,58, **sí** | r 0,68 y 0,61, sí |
| P5: primera palabra más larga | 10 de 12, **sí** | 1 de 12, no |
| P6: nadie llega a 19 | máximo 16, **sí** | máximo 16, sí |

**No se da por bueno: arregla el principio de línea y estropea el resto.** Los rasgos que se pierden, en ejecuciones dentro
de la banda (de 12):

| Rasgo | Sin gesto | D | C |
|:--|:--:|:--:|:--:|
| Efecto de principio de línea | 1 | 12 | 12 |
| Vocabulario | 8 | 2 | 4 |
| Entropía h2 | 3 | 0 | 0 |
| Longitud media de palabra | 4 | 2 | 5 |
| Inicial y longitud de la primera palabra | 11 | 3 | 0 |

*Añadido tras ver los datos* (`resultados/prueba_gesto_inicio_adicional.csv`): el gesto inventa demasiadas palabras. Porcentaje
de palabras que también aparecen en otra parte de la muestra, entre las que empiezan por un signo de la lista:

| Palabras | Voynich | D |
|:--|:--:|:--:|
| Primera de la línea, entera | 63 % | 47 % |
| Primera de la línea, sin su primer signo | 82 % | 76 % |
| Centro de la línea, entera | 85 % | 83 % |
| Centro de la línea, sin su primer signo | 88 % | 65 % |

En el Voynich, la primera palabra es más a menudo una palabra corriente si se le quita el primer signo que si se deja entera.
En el centro de la línea esa ventaja casi no existe. Eso apoya la idea de un signo añadido al empezar, que tavie ya planteó en
2024, pero en menos líneas que el 60 % del ajuste: el resto del efecto vendría de **elegir** palabras corrientes con esas
iniciales.

**Límite.** Un solo escriba y un solo gesto. Las bandas mezclan A y B. El análisis añadido no estaba previsto y pide su
propia prueba, con un gesto que combine añadir y elegir.

### Octogésima cuarta prueba: ¿cambia el texto por pliegos o por páginas seguidas? (predicción registrada)

Scripts: [analisis/prueba_texto_pliegos.py](analisis/prueba_texto_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_texto_pliegos_adicional.py](analisis/prueba_texto_pliegos_adicional.py). Semilla 20261284. Datos:
`resultados/prueba_texto_pliegos_prediccion.json`, `resultados/prueba_texto_pliegos_calibracion.csv`,
`resultados/prueba_texto_pliegos.csv` y `resultados/prueba_texto_pliegos_detalle.csv`.

**Antes de mirar.**
- *Pregunta*: si se escribió pliego a pliego, las dos hojas de un pliego deberían parecerse más en el texto que dos hojas
  cualesquiera. Si el orden actual es el de escritura, deberían parecerse más las hojas seguidas.
- *Antecedente*: Layfield y Davis (2026, *Digital Medievalist* 19, doi 10.4000/16k0a) dan un parecido medio mayor entre hojas
  conjugadas (0,433) que entre páginas enfrentadas (0,298). En lo leído de su artículo no constan controles de escriba, lengua ni
  cuadernillo. Aquí todo se compara dentro del mismo cuadernillo, escriba y lengua de Currier.
- *Medida*: parecido entre hojas con las palabras y las parejas de signos a la vez. Se eligió porque es la que mejor reconoce
  que el recto y el verso son de la misma hoja (z 8,8), sin mirar los pliegos.
- *A, pliego*: 37 parejas conjugadas de 12 grupos, descontada la distancia en hojas, frente a 20.000 emparejamientos al azar.
- *B, orden*: 45 parejas de hojas seguidas que no son conjugadas, frente a 20.000 reordenaciones de los pliegos enteros.
- *Regla*: umbral 0,025 en cada una. Para A, además, p < 0,05 sin los pliegos centrales y p ≤ 0,10 quitando cada cuadernillo.
- *Control positivo*, con pliegos y órdenes falsos: con un 5 % de palabras compartidas se detecta el 100 % (A) y el 99 % (B) de
  las veces; sin ellas, el 1 % y el 3,5 %. Informativas las dos.
- *Predicción*: señal de pliego y no de orden.
- *Sello*: commit local `06e4c9f`, antes de comprobar.

**Resultado.**

| Medida | Parejas | Valor (azar) | z | p |
|:--|:--:|:--:|:--:|:--:|
| **A: pliego** | 37 | 0,80 (0,08) | 6,7 | 0,00005 |
| A sin los pliegos centrales | 24 | 0,80 (0,06) | 5,4 | 0,00005 |
| A sin descontar la distancia | 37 | 0,68 (−0,01) | 6,5 | 0,00005 |
| A quitando un cuadernillo cada vez | 32-35 | — | 5,8 a 6,9 | 0,00005 |
| **B: hojas seguidas de distinto pliego** | 45 | 0,09 (−0,13) | 1,9 | 0,028 |
| Caras interiores menos exteriores (secundaria) | 36 | 0,009 (0,000) | 0,8 | 0,21 |

**El texto cambia por pliegos.** Se cumplen las dos predicciones: señal de pliego, con todas las condiciones (p 0,00005 es el
mínimo que permiten 20.000 sorteos), y sin señal de orden, aunque por poco (0,028 frente a 0,025).

*Añadido tras ver los datos* (`resultados/prueba_texto_pliegos_adicional.csv`): una señal tan clara obliga a buscar qué podría
falsearla.

| Comprobación | A: pliego, z (p) | B: orden, z (p) |
|:--|:--:|:--:|
| Descontando la longitud de las hojas | 6,3 (0,00005) | 1,5 (0,065) |
| Separando también por sección | 6,0 (0,00005) | 1,0 (0,17) |
| 120 palabras por hoja | 5,8 (0,00005) | 1,5 (0,072) |
| Transliteración de Takahashi | 6,9 (0,00005) | 2,0 (0,022) |
| Transliteración de Claston | 6,0 (0,00005) | 2,0 (0,019) |

Parecido medio entre páginas (0 es la media de su grupo), con intervalo del 95 % remuestreando pliegos:

| Páginas | Parecido |
|:--|:--:|
| De la misma hoja | 0,78 [0,54; 1,02] |
| Del mismo pliego, en la otra hoja | 0,42 [0,19; 0,64] |
| De hojas seguidas, de distinto pliego | −0,08 [−0,27; 0,11] |
| Resto del grupo | −0,18 [−0,37; 0,00] |

Lo más sencillo es que el escriba trabajara pliego a pliego. Va en la misma dirección que el color de la prueba 82 y confirma,
con controles, lo que Layfield y Davis ya habían medido en el texto. No dice nada del significado: un texto con contenido que
cambia de tema por pliegos y un texto sin significado copiado del pliego que se tiene delante darían lo mismo.

**Límite.** No demuestra que los pliegos circularan sueltos ni en qué orden iban; B queda sin resolver, cerca del umbral y
cambiante según la comprobación. El control positivo comparte palabras exactas y es más fácil de detectar que un aire
común. Se sabe de otro análisis que dice que las hojas conjugadas no se parecen más (p 0,60; academia.edu 180128705), pero
la página no se pudo leer. Pliegos, manos y lenguas son los de ZL3b.

## Pruebas 85 a 87: el montaje de los pliegos, la primera palabra y la pintura (2026-12-21)

### Octogésima quinta prueba: ¿cómo estaban montados los pliegos al escribir? (predicción registrada)

Scripts: [analisis/prueba_montaje_pliegos.py](analisis/prueba_montaje_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_montaje_pliegos_adicional.py](analisis/prueba_montaje_pliegos_adicional.py). Semilla 20261285. Datos:
`resultados/prueba_montaje_pliegos_prediccion.json`, `resultados/prueba_montaje_pliegos_libros.csv`,
`resultados/prueba_montaje_pliegos_calibracion.csv`, `resultados/prueba_montaje_pliegos_medidas.csv` y
`resultados/prueba_montaje_pliegos.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 84 vio que el texto se parece por pliegos. ¿Qué forma de montar y escribir los pliegos lo reproduce?
- *Método*: 36 textos (26 con significado y 10 sin él) repartidos en las páginas del Voynich, con sus mismas longitudes, según
  seis montajes. **C**: cuadernillo en el orden actual. **CD**: cuadernillo cuyos pliegos se desordenaron después. **BD**:
  cuadernillos de dos pliegos, desordenados. **S**: pliegos sueltos, en el orden actual. **SD**: sueltos y desordenados.
  **SP**: sueltos, cada uno con un pasaje de otra parte del texto. Son 8.640 libros, con hasta un 90 % de palabras mezcladas.
- *Medida*: cinco parecidos (misma hoja, pliego sin centrales, pliego central, hojas seguidas y pliegos vecinos). El
  montaje es el más frecuente entre los 100 libros más cercanos.
- *Control positivo*, con textos no usados para comparar y un parecido de hoja como el del Voynich: acierta C el 96 % de las
  veces, CD el 80 %, BD el 57 %, S el 73 %, SD el 50 % y SP el 67 %. Da por sueltos, como mucho, el 6 % de los cuadernillos y
  reconoce el 75 % de los sueltos.
- *Regla*: pliegos sueltos si S, SD y SP suman al menos 0,80; el montaje concreto, solo si uno llega él solo a 0,80.
- *Lo ya visto*: las medidas de la prueba 84, así que se esperaba este resultado. SP se añadió al ver que los otros montajes daban
  poco parecido dentro del pliego, antes de clasificar nada.
- *Predicción*: sueltos; el más votado no es S; ningún montaje llega a 0,80; el ganador encaja (percentil de 97,5 o menos).
- *Sello*: commit local `7d35373` (22:52:23), antes de comprobar. Ese commit se rehízo a las 22:56 como `1662d7c`, ya comprobada
  la prueba, para corregir la línea de coautoría. Los archivos son idénticos (mismo árbol de git) y el original se conserva en
  la etiqueta local `sello-85-original`.

**Resultado.** Proporción de los 100 libros más cercanos:

| Análisis | S | SD | SP | Sueltos | Percentil de encaje |
|:--|:--:|:--:|:--:|:--:|:--:|
| **Principal** | 0,17 | 0,31 | 0,52 | 1,00 | 94,2 |
| Solo textos con significado | 0,13 | 0,23 | 0,64 | 1,00 | 95,3 |
| Solo textos sin significado | 0,21 | 0,44 | 0,35 | 1,00 | 98,9 |
| Mitad del herbario (A-G) | 0,05 | 0,37 | 0,58 | 1,00 | 83,6 |
| Otra mitad (M-T) | 0,54 | 0,15 | 0,27 | 0,96 | 98,9 |

**Pliegos sueltos, no cuadernillos.** Se cumplen las cuatro predicciones. Un texto que sigue de página en página por un
cuadernillo hace que las dos hojas de un pliego no central se parezcan *menos* que las demás; en el Voynich se parecen más:

| Fuente | Misma hoja | Pliego (sin centrales) | Pliego central | Hojas seguidas |
|:--|:--:|:--:|:--:|:--:|
| **Voynich** | 0,79 | 0,36 | 0,57 | −0,07 |
| C, cuadernillo | 0,75 | −0,32 | 0,53 | 0,16 |
| CD, desordenado | 0,75 | −0,24 | 0,38 | −0,07 |
| BD, de dos pliegos | 0,75 | −0,13 | 0,43 | −0,08 |
| S, sueltos | 0,76 | 0,02 | 0,54 | −0,07 |
| SD, sueltos y desordenados | 0,75 | 0,01 | 0,56 | −0,12 |
| SP, sueltos y de otros pasajes | 0,75 | 0,10 | 0,61 | −0,13 |

El encaje es justo, y con los textos sin significado y en la mitad M-T pasa del límite de 97,5: ahí ni el montaje ganador
encaja bien. El 0,36 del Voynich supera incluso el intervalo del 95 % de SP (−0,15 a 0,31). Dentro del pliego hay más
unidad de la que da escribir seguido en pliegos sueltos.

*Añadido tras ver los datos* (`resultados/prueba_montaje_pliegos_adicional.csv`): una copiadora sin significado que solo copia del
pliego que tiene delante tampoco llega (0,11 [−0,05; 0,33]). Las páginas de la misma cara de la piel se parecen algo más
que las de caras opuestas (diferencia 0,12, p 0,03, n 36): indicio sin corregir.

**Límite.** La respuesta sale de seis montajes elegidos aquí; otro no probado podría encajar mejor. Las simulaciones no incluyen
nada propio de cada pliego (otra sesión, otro tema elegido a propósito), y eso explicaría el parecido que falta. No dice cuál era
el orden original ni si el texto tiene significado.

### Octogésima sexta prueba: ¿cómo se elige la primera palabra de cada línea? (predicción registrada)

Script: [analisis/prueba_eleccion_inicio.py](analisis/prueba_eleccion_inicio.py). Semilla 20261286. Datos:
`resultados/prueba_eleccion_inicio_prediccion.json`, `resultados/prueba_eleccion_inicio_calibracion.csv`,
`resultados/prueba_eleccion_inicio.csv`, `resultados/prueba_eleccion_inicio_rasgos.csv`,
`resultados/prueba_eleccion_inicio_perfil.csv` y `resultados/prueba_eleccion_inicio_veredicto.csv`.

**Antes de mirar.**
- *Pregunta*: poner un signo delante de la primera palabra (prueba 83) arregla el principio de línea, pero inventa palabras.
  ¿Y si el escriba casi siempre *elige* una palabra corriente con inicial de margen y solo a veces *añade* un signo?
- *Gesto EA*: al empezar la línea, con probabilidad s escribe una palabra ya usada que empiece por un signo de margen; en las
  demás líneas, con probabilidad e, pone un signo delante. *E*: solo elegir. *D*: el gesto de la prueba 83. Y sin gesto.
- *Ajuste*, con César, Dante, occitano y Nibelungos, mirando solo tres medidas de la primera palabra: EA con s 0,5 y e 0,6; E con
  s 1,0. La primera rejilla se amplió porque el mejor valor caía en el borde.
- *Comprobación*, con seis textos no usados antes en el generador: Hafez, turco en verso, *Quijote*, Manzoni, Fontane y Austen (los
  cuatro últimos, modernos, solo hacen de texto llano). Dos semillas cada uno, 12 ejecuciones.
- *Regla*: el gesto vale si se cumplen P1 a P4. P1 y P5 estaban medio vistas, porque entran en el ajuste.
- *Sello*: commit local `ed46bd3`, antes de comprobar.

**Resultado.**

| Predicción | EA: elegir y añadir | E: solo elegir | D: solo añadir |
|:--|:--:|:--:|:--:|
| P1: principio de línea en su banda (≥ 10 de 12) | 12 · sí | 12 · sí | 12 · sí |
| P2: sube ≥ 0,7 rasgos frente a sin gesto (14,33) | 14,75 (+0,42) · **no** | 14,67 (+0,33) · no | 14,00 (−0,33) · no |
| P3: los otros 18 rasgos no bajan más de 0,5 | −0,50 · sí, en el límite | −0,58 · no | −1,25 · no |
| P4: perfil de signos como el de los escribas 2 y 3 | r 0,61 y 0,61 · sí | r 0,52 y 0,49 · no | r 0,65 y 0,61 · sí |
| P5: primera palabra más larga, en su banda (≥ 10) | 12 · sí | 2 · no | 10 · sí |
| P6: ninguna ejecución llega a 19 rasgos | máximo 16 · sí | máximo 16 · sí | máximo 16 · sí |
| P7: ≥ 0,5 rasgos más que D | +0,75 · sí | +0,67 · sí | — |

**Mejora el gesto de la 83, pero no basta.** Falla P2, así que el gesto no se da por bueno. Además, la idea de partida queda
corregida: para acercarse al Voynich hay que elegir la palabra en unas cuatro de cada diez líneas y añadir un signo en más de
la mitad de las demás. Elegir siempre deja primeras palabras demasiado corrientes (el 96 % de las que empiezan por un signo
de margen ya son conocidas, frente al 63 % del Voynich; EA, 62 %) y no más largas que el resto (0,07 frente a 0,44; EA, 0,45).

Lo que falla ya no está en el principio de línea. Con cualquier gesto, y también sin él, el generador hace palabras algo
largas (dentro en 1 de 12 con EA), con demasiada variedad de letras (h2, 1 de 12) y demasiado agrupadas por parecido (2 de 12). EA estropea
además la inicial de la primera palabra (2 de 12 frente a 9 sin gesto).

**Límite.** Con 12 ejecuciones por gesto, +0,42 rasgos es poca diferencia. El ajuste usa las medidas del Voynich, así que P1 y P5
dicen que el gesto es posible, no que ocurriera. Otra forma de elegir palabras podría dar otra cosa.

### Octogésima séptima prueba: ¿se pintó el herbario pliego a pliego? (predicción registrada)

Scripts: [analisis/prueba_color_pliegos.py](analisis/prueba_color_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_color_pliegos_adicional.py](analisis/prueba_color_pliegos_adicional.py). Semilla 20261287. Datos:
`resultados/prueba_color_pliegos_prediccion.json`, `resultados/prueba_color_pliegos_rasgos.csv`,
`resultados/prueba_color_pliegos_calibracion.csv` y `resultados/prueba_color_pliegos.csv`.

**Antes de mirar.**
- *Pregunta*: en la prueba 82 el color se parecía más dentro del pliego, como medida secundaria. ¿Se mantiene como medida
  principal y separando la pintura del pergamino, que es la misma piel en las dos hojas?
- *Medida*: el tono del verde (claridad, dos ejes de color y dispersión) en el interior de las manchas, respecto al pergamino que lo
  rodea y descontando lo que el color del pergamino predice. El verde está en las 109 páginas; los demás faltan en muchas.
- *Comparación*: 23 pliegos frente a emparejamientos al azar en el mismo cuadernillo y mano.
- *Control positivo*: el verde reconoce que recto y verso son de la misma hoja (z 3,2). Si todos los pliegos compartieran un
  30 % del color, se detectaría el 86,5 % de las veces; sin nada en común, el 5 %.
- *Cambios durante la calibración, sin mirar pliegos*: primero se probaron los cuatro pigmentos y la paleta juntos, que no
  reconocían la hoja (z 1,1). El primer criterio de potencia pedía 0,80 con la mitad de los pliegos y daba 0,76; se cambió a
  todos los pliegos, que es lo que dice la hipótesis.
- *Regla*: p < 0,05 en el total, sin los pliegos centrales y descontando la distancia; y p ≤ 0,10 quitando cada cuadernillo.
- *Predicción*: se cumple todo, y el pergamino solo también se parece dentro del pliego.
- *Sello*: commit local `b3350b7`, antes de comprobar.

**Resultado.**

| Medida | Pliegos | z | p |
|:--|:--:|:--:|:--:|
| **Verde, sin pergamino** | 23 | 2,7 | 0,0055 |
| Sin los pliegos centrales | 15 | 3,2 | 0,0008 |
| Descontando la distancia entre hojas | 23 | 2,8 | 0,0041 |
| Quitando un cuadernillo cada vez | 19-21 | 1,8 a 3,2 | 0,0012 a 0,047 |
| Color de la prueba 82, sin pergamino (secundaria) | 23 | 1,9 | 0,036 |
| Paleta: qué colores y cuánto (secundaria) | 23 | 1,0 | 0,16 |
| Pergamino solo (control) | 23 | 0,8 | 0,21 |

**El verde va por pliegos.** Se cumplen la medida principal y todas las condiciones. Falla la tercera predicción: el pergamino
solo no se parece más dentro del pliego, así que es difícil que la señal venga de la piel. Lo compartido es el tono del verde, no qué
colores se usan. Lo más sencillo es que cada pliego se pintara de una vez, con la misma mezcla.

*Añadido tras ver los datos* (`resultados/prueba_color_pliegos_adicional.csv`), sin corregir por comparaciones:
- la señal sigue al descontar también cuánta pintura y cuánto verde tiene la página (z 2,8, p 0,004);
- el parecido entre las dos hojas de un pliego (0,27 [−0,03; 0,56]) es casi el de las dos caras de una hoja (0,32 [0,00; 0,60]);
- las hojas seguidas de distinto pliego dan un indicio (0,04; p 0,027), así que no se excluye algo de parecido por cercanía.

**Límite.** Son las mismas páginas de la prueba 82: es una comprobación más estricta, no una confirmación independiente. Se mide
el color en fotografías, no el pigmento. La humedad o el envejecimiento de cada pliego también podrían cambiar su verde. No dice
si se pintó al escribir o mucho después.

## Pruebas 88 y 89: qué une cada pliego, y si texto y pintura van juntos (2026-12-21)

### Octogésima octava prueba: ¿qué une el texto de cada pliego? (predicción registrada)

Scripts: [analisis/prueba_union_pliegos.py](analisis/prueba_union_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_union_pliegos_adicional.py](analisis/prueba_union_pliegos_adicional.py). Semilla 20261288. Datos:
`resultados/prueba_union_pliegos_prediccion.json`, `resultados/prueba_union_pliegos_libros.csv`,
`resultados/prueba_union_pliegos_calibracion.csv`, `resultados/prueba_union_pliegos_medidas.csv`,
`resultados/prueba_union_pliegos_azar.csv` y `resultados/prueba_union_pliegos.csv`.

**Antes de mirar.**
- *Pregunta*: las dos hojas de un pliego se parecen más de lo que explica escribirlas sueltas (prueba 85). ¿Las une un vocabulario
  propio, como cuando cambia el asunto, o una costumbre en la forma de las palabras?
- *Método*: 4.160 libros con las páginas del Voynich y una unidad de pliego conocida. **PALABRAS**: cada pliego, un pasaje distinto
  de un texto real. **COSTUMBRE**: palabras al azar, pero cada pliego prefiere unas parejas de signos. **COPIA**: palabras al azar,
  y una parte copiada de lo ya escrito en el pliego. **MIXTA**: costumbre más una de las otras. La mitad usa las palabras del
  Voynich y la otra mitad las de 26 textos reales.
- *Medidas*, entre las dos hojas de un pliego: palabras raras, palabras frecuentes, forma (parejas de signos de las palabras que las
  páginas no comparten) y variantes (palabras a un signo de distancia).
- *Control positivo*: ve costumbre de forma en el 98-100 % de los libros de COSTUMBRE y, por error, en el 1 % de los de PALABRAS y
  COPIA. Ve vocabulario propio en el 98-100 % de estos dos y en el 0,3 % de los de COSTUMBRE. En los de MIXTA reconoce solo la mitad.
- *Cambios durante la calibración, sin mirar el Voynich*: el primer diseño acertaba por la fuerza de la señal y no por su clase; en el
  segundo, PALABRAS no tenía variación de hoja. Se añadió MIXTA y se renunció a separar siempre asunto y copia.
- *Regla*: hay costumbre de forma si COSTUMBRE y MIXTA suman al menos 0,80; hay vocabulario propio si PALABRAS, COPIA y MIXTA suman
  al menos 0,80, y no lo hay si suman 0,20 o menos.
- *Lo ya visto*: en la prueba 84, los signos solos daban más señal (z 7,0) que las palabras solas (z 3,5).
- *Predicción*: hay costumbre de forma; el vocabulario propio no llega a 0,80; gana COSTUMBRE; el ganador encaja.
- *Sello*: commit local `4f37a38`, antes de comprobar.

**Resultado.** Proporción de los 100 libros más cercanos:

| Análisis | PALABRAS | COSTUMBRE | COPIA | MIXTA | Percentil de encaje |
|:--|:--:|:--:|:--:|:--:|:--:|
| **Principal** | 0,00 | 0,83 | 0,00 | 0,17 | 91,6 |
| Solo libros con palabras del Voynich | 0,00 | 0,82 | 0,00 | 0,18 | 94,8 |
| Solo libros con palabras de textos reales | 0,00 | 0,85 | 0,00 | 0,15 | 97,1 |

Según la regla, **hay costumbre de forma y no hay vocabulario propio**. Se cumplen las cuatro predicciones. En libros con una unidad de
pliego como la del Voynich:

| Fuente | Raras | Frecuentes | Forma | Variantes |
|:--|:--:|:--:|:--:|:--:|
| **Voynich** | 0,24 | 0,30 | 0,62 | 0,35 |
| COSTUMBRE | 0,26-0,27 | 0,43-0,50 | 0,54-0,58 | 0,17-0,26 |
| PALABRAS | 0,82-0,89 | 0,44-0,96 | −0,38 a 0,18 | −0,01 a 0,03 |
| COPIA | 0,90-0,97 | 0,33 | 0,00-0,12 | 0,14-0,16 |

Las cuatro medidas superan al azar en el Voynich (z 3,5 las raras; 4,5 las frecuentes; 7,2 la forma; 6,2 las variantes).

*Añadido tras ver los datos* (`resultados/prueba_union_pliegos_adicional.csv` y `resultados/prueba_union_pliegos_miscelanea.csv`). Los
libros de PALABRAS se fabricaron sorteando palabras de un pasaje. ¿Pasa lo mismo con pasajes reales tal cual, de una obra o de varias
obras de la misma lengua o de dialectos vecinos?

| Libros con sentido | Libros | Forma (media) | «Costumbre de forma» | Como el Voynich: forma sí, vocabulario no |
|:--|:--:|:--:|:--:|:--:|
| Una sola obra | 320 | 0,19 | 56 % | 1 % |
| Varias obras de la misma lengua o dialectos vecinos | 320 | 0,43 | 86 % | 19 % |
| De ellos, dialectos del norte de Italia | 40 | 0,72 | 100 % | 55 % |

**Esto corrige la calibración**: la mitad de los libros de una sola obra también se clasifican como «costumbre de forma», no el 1 %. Lo que
una sola obra casi nunca da es el resultado completo del Voynich, ni una forma tan marcada (0,6 % de los libros). En cambio, un libro que
reúna textos de dialectos u ortografías distintas sí puede darlo.

El resultado se repite con Takahashi y Claston, sin los pliegos centrales y en las dos mitades del libro (forma 1,00 y vocabulario de 0,12
a 0,14 en todos). De 66 parejas de signos, 42 varían por pliegos con p < 0,05 y 8 resisten Bonferroni; las que más, «ey», «ok» y las
iniciales «c» y «d».

**Límite.** Los pliegos se distinguen por cómo son las palabras más que por de qué hablan, pero eso no demuestra que falte significado. Lo
explicarían una costumbre que cambia de una sesión a otra, una clave que cambia por pliego o fuentes con ortografías distintas. Las mezclas de
costumbre y vocabulario se reconocen mal, así que puede quedar una parte de vocabulario propio.

### Octogésima novena prueba: ¿van juntos el texto y la pintura de los pliegos? (predicción registrada)

Script: [analisis/prueba_texto_color.py](analisis/prueba_texto_color.py). Semilla 20261289. Datos:
`resultados/prueba_texto_color_prediccion.json`, `resultados/prueba_texto_color_calibracion.csv` y
`resultados/prueba_texto_color.csv`.

**Antes de mirar.**
- *Pregunta*: el texto y el verde van cada uno por pliegos (pruebas 84 y 87). Si cada pliego se escribió y se pintó en la misma tanda,
  los de texto parecido deberían tener verdes parecidos.
- *Medida*: correlación entre el parecido del texto y el del verde en las 210 parejas de 21 pliegos del herbario (lengua A, mano 1),
  sin la media de su cuadernillo y descontando la longitud. Nulo: 50.000 repartos de los pliegos dentro de su cuadernillo.
- *Control positivo*, con tandas falsas: si comparten el 40 % de las palabras y el 70 % del verde, se detecta el 92-97 % de las veces;
  con el 20 % y el 50 %, solo el 54-57 %; sin nada en común, el 5 %.
- *Regla*: van juntos si p < 0,05 y p ≤ 0,10 quitando cada cuadernillo. Un resultado negativo solo descarta un vínculo fuerte.
- *Predicción*: sin señal, por la poca potencia ante un vínculo moderado.
- *Sello*: commit local `0a18bee`, antes de comprobar.

**Resultado.**

| Medida | Pliegos | Correlación (azar) | z | p |
|:--|:--:|:--:|:--:|:--:|
| **Texto y verde** | 21 | 0,05 (−0,01) | 1,1 | 0,14 |
| Quitando un cuadernillo cada vez | 17-19 | −0,03 a 0,14 | −0,2 a 1,5 | 0,071 a 0,54 |
| Solo parejas del mismo cuadernillo (secundaria) | 21 | −0,08 (−0,07) | −0,4 | 0,65 |
| Texto y color de la prueba 82 (secundaria) | 21 | 0,08 (0,00) | 1,5 | 0,077 |
| Texto y pergamino (control) | 21 | −0,03 (−0,02) | −0,1 | 0,50 |

**Sin señal**, como se había previsto. No parece que las mismas tandas marquen con fuerza el texto y la pintura.

**Límite.** Con 21 pliegos, un vínculo moderado se habría escapado casi la mitad de las veces: la prueba no demuestra que se pintara en otro
momento.

## Prueba 90: ¿cómo cambia la costumbre de un pliego a otro? (2026-12-21)

### Nonagésima prueba: ¿la forma cambia poco a poco o a saltos? (predicción registrada)

Scripts: [analisis/prueba_cambio_forma.py](analisis/prueba_cambio_forma.py) y, añadido tras ver el resultado,
[analisis/prueba_cambio_forma_adicional.py](analisis/prueba_cambio_forma_adicional.py). Semilla 20261290. Datos:
`resultados/prueba_cambio_forma_prediccion.json`, `resultados/prueba_cambio_forma_libros.csv`,
`resultados/prueba_cambio_forma_calibracion.csv`, `resultados/prueba_cambio_forma_parecidos.csv` y
`resultados/prueba_cambio_forma.csv`.

**Antes de mirar.**
- *Pregunta*: a cada pliego lo une la forma de sus palabras (prueba 88). ¿Esa costumbre evoluciona poco a poco, como una mano que cambia,
  o son pocas costumbres que se repiten, como unas pocas claves, fuentes o dialectos?
- *Datos*: los 23 pliegos completos del herbario en lengua A y mano 1 (cuadernillos A a G, O y Q). Es el único grupo con bastantes
  pliegos de la misma mano, lengua y sección; el resultado vale solo para él.
- *Medida*: parecido entre pliegos en parejas de signos, multiplicando solo hojas distintas para que el ruido no cuente.
- *Dos preguntas*:
  - **pocas costumbres**: un clasificador da una nota de 0 a 1, tras aprender con 3.000 libros fabricados y 1.440 de textos reales
    (pliegos de 2 o 3 obras, una obra que se convierte en otra, o mezclas propias de cada pliego);
  - **orden**: ¿se parecen más los pliegos de cuadernillos cercanos? Nulo: 20.000 repartos de los pliegos entre los sitios.
- *Control positivo*: con libros nuevos o de lenguas no vistas, reconoce las pocas costumbres el 57-63 % de las veces, con un 5 % de
  error. En el hebreo no las ve (2 %). El orden de un libro que cambia poco a poco se ve el 91 % de las veces, y por error el 4 %.
- *Cambios durante la calibración, sin mirar del Voynich más que la fuerza de la señal*: el primer diseño aprendía solo de libros
  fabricados y fallaba con textos reales. Tampoco se distinguían «poco a poco» y «cada pliego lo suyo» sin usar el orden, y se juntaron.
- *Regla*: pocas costumbres, sí si la nota llega a 0,675 y no si no pasa de 0,147. Orden, sí si p < 0,05 y p ≤ 0,10 sin cada cuadernillo.
- *Lo ya visto*: en las pruebas 58 y 76, las iniciales del herbario A cambian algo con la distancia (p 0,041 y 0,017).
- *Predicción*: el parecido sigue el orden del libro; no sale un sí a pocas costumbres; el Voynich encaja entre los libros.
- *Sello*: commit local `77a4735`, antes de comprobar.

**Resultado.**

| Análisis | Pliegos | Nota de «pocas costumbres» (sí desde 0,675) | Orden: z | Orden: p |
|:--|:--:|:--:|:--:|:--:|
| **Principal** | 23 | 0,678 | 2,1 | 0,039 |
| Sin cada cuadernillo | 19-22 | | 0,4 a 3,9 | 0,005 a 0,28 |
| Solo cuadernillos A a G | 21 | | −0,5 | 0,65 |
| Sin el primer signo de cada palabra | 23 | 0,558 | 2,5 | 0,027 |
| Takahashi | 23 | 0,645 | 2,3 | 0,031 |
| Claston | 23 | 0,754 | 2,8 | 0,016 |

**Fallan dos de las tres predicciones.** El orden no resiste: depende de los pliegos O y Q, los más alejados. Y la nota da un «sí» a pocas
costumbres por tres milésimas. El encaje es bueno (percentil 48).

*Añadido tras ver los datos* (`resultados/prueba_cambio_forma_adicional.csv` y `resultados/prueba_cambio_forma_pliegos.csv`):
- **El «sí» no se sostiene.** Con otras cinco semillas del clasificador, la nota (0,63-0,66) queda por debajo del corte en las cinco. Lo
  prudente es dejarlo **sin decidir**. Queda un indicio: llegan a esa nota el 62-63 % de los libros con pocas costumbres y el 5-6 % de
  los demás.
- **La ausencia de cambio gradual sí es informativa.** La regla del orden no se había calibrado entera. Un libro fabricado que cambia
  poco a poco la supera el 87 % de las veces, y en los cuadernillos A a G solos se ve el 92 %.
- Los pliegos A f3-f6, C f17-f24, G f51-f54, G f52-f53, O f87-f90 y Q f93-f96 forman el grupo más separado, igual en las tres
  transliteraciones. Es una descripción, no una prueba de que sean una clase aparte.

**Límite.** Son 23 pliegos de una sola sección. Se descarta un cambio poco a poco en el orden actual y tan marcado como el de los libros
fabricados; podría ser más débil, o seguir otro orden si los pliegos se escribieron sueltos (prueba 85). La prueba no separa una clave de
una fuente ni de un dialecto.

## Prueba 91: la tinta de los pliegos (2026-12-22)

### Nonagésima primera prueba: ¿cambia la tinta de un pliego a otro, y va con el texto? (predicción registrada)

Scripts: [analisis/prueba_tinta_pliegos.py](analisis/prueba_tinta_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_tinta_pliegos_adicional.py](analisis/prueba_tinta_pliegos_adicional.py). Semilla 20261291. Datos:
`resultados/prueba_tinta_pliegos_prediccion.json`, `resultados/prueba_tinta_pliegos_rasgos.csv`,
`resultados/prueba_tinta_pliegos_calibracion.csv`, `resultados/prueba_tinta_pliegos.csv` y
`resultados/prueba_tinta_pliegos_adicional.csv`.

**Antes de mirar.**
- *Preguntas*: si cada pliego se escribió en una sesión, su tinta debería parecerse más dentro del pliego (**pliegos**). Y si la sesión
  es lo que cambia la forma de las palabras (prueba 88), los pliegos de texto parecido tendrían tintas parecidas (**texto**).
- *Medida*: en las 109 páginas del herbario de las pruebas 82 y 87, solo la escritura, sin dibujo, contornos ni calcos. Tono del centro
  del trazo (claridad, a y b) respecto al pergamino de al lado, a 2000 px. Se descuenta lo que predicen el color del pergamino y, en la
  primera pregunta, los signos de cada página.
- *Nulos*: para los pliegos, otros emparejamientos de hojas del mismo cuadernillo y mano; para el texto, los pliegos barajados dentro
  de su cuadernillo (21 pliegos, lengua A y mano 1).
- *Control positivo*: el tono reconoce que recto y verso son de la misma hoja (z 2,4; 3,3 sin descontar los signos). Con la regla
  entera, pliegos falsos que comparten el 40 % de la tinta se detectan el 84 % de las veces; sin nada en común, el 2 %. En la pregunta
  del texto, un vínculo fuerte se vería solo el 35-55 %: **ahí un resultado negativo no es informativo**.
- *Cambio durante la calibración, sin mirar pliegos*: se quitó la dispersión de la claridad, que no reconocía la misma hoja (z −0,3).
- *Regla*: cada pregunta, p < 0,025. Pliegos: además p < 0,05 sin los centrales y descontando la distancia, y p ≤ 0,10 sin cada
  cuadernillo. Texto: p ≤ 0,10 sin cada cuadernillo.
- *Lo ya visto*: texto y verde van por pliegos (84, 85, 87 y 88). La tinta (43, 49 y 65) solo se había medido dentro de la página.
- *Predicción*: la tinta va por pliegos; no se ve vínculo con el texto.
- *Sello*: commit local `87893f9`, antes de comprobar.

**Resultado.**

| Pregunta | Medida | Pliegos | z | p |
|:--|:--|:--:|:--:|:--:|
| **Pliegos** | **Tono de la tinta** | 23 | 3,1 | 0,0016 |
| Pliegos | Sin los pliegos centrales | 15 | 2,9 | 0,0048 |
| Pliegos | Descontando la distancia | 23 | 3,2 | 0,0013 |
| Pliegos | Sin cada cuadernillo | 19-21 | 1,7 a 3,5 | 0,0006 a 0,046 |
| **Texto** | **Parejas de signos y tinta** | 21 | 1,9 | 0,0535 |
| Texto | Sin cada cuadernillo | 17-19 | 1,0 a 2,2 | 0,035 a 0,17 |
| Texto | Verde (87) y tinta (secundaria) | 21 | 0,9 | 0,19 |

**La tinta va por pliegos**, con todas las condiciones cumplidas. Con el texto no llega a verse vínculo; apunta en ese sentido, pero no
pasa el corte. Se cumplen las dos predicciones.

*Añadido tras ver los datos*: ¿sesiones, o la misma piel? Parecido de la tinta entre páginas, menos el medio de su grupo:

| Páginas que se comparan | Parejas | Parecido | z | p |
|:--|:--:|:--:|:--:|:--:|
| Recto y verso de la misma hoja | 54 | 0,13 | 2,4 | 0,007 |
| Las dos hojas del pliego, misma cara de la piel | 46 | 0,16 | 2,7 | 0,007 |
| Las dos hojas del pliego, caras opuestas | 46 | 0,20 | 3,2 | 0,001 |
| Páginas enfrentadas en el libro, de pliegos distintos | 24 | −0,17 | −1,7 | 0,96 |

- Las dos hojas de un pliego se parecen en la tinta tanto como las dos caras de una hoja. Las páginas que hoy están enfrentadas, no.
- Compartir la cara de la piel no añade parecido (p 0,83), y el color del pergamino tampoco iba por pliegos (prueba 87, p 0,21).
- De los rasgos sueltos, los que más van por pliegos son la claridad de la tinta (z 3,5) y el grosor del trazo (z 3,1). Pueden ser lo
  mismo: una tinta más oscura se ve más gruesa.

**Límite.** Es la misma sección y son casi las mismas páginas de las pruebas 82 y 87. Encaja con pliegos escritos cada uno de una vez, pero no
descarta que una piel absorba la tinta de otra manera en toda su superficie. No dice nada del significado, y no aclara si la costumbre de la
prueba 88 cambia con la sesión: para eso harían falta más pliegos.

## Prueba 92: calcos entre las caras interiores de los pliegos (2026-12-22)

**Propuesta: Astra_6.3** (`Codex_contribution/2026-12-22_00-12_plan_fabricacion_voynich.md`, propuesta 1). Diseño acotado y ejecución: Claude.

### Nonagésima segunda prueba: ¿estuvieron en contacto las dos caras interiores de cada pliego? (predicción registrada)

Scripts: [analisis/prueba_calcos_pliegos.py](analisis/prueba_calcos_pliegos.py) y, añadido tras ver el resultado,
[analisis/prueba_calcos_pliegos_adicional.py](analisis/prueba_calcos_pliegos_adicional.py). Semilla 20261292. Datos:
`resultados/prueba_calcos_pliegos_prediccion.json`, `resultados/prueba_calcos_pliegos_calibracion.csv`,
`resultados/prueba_calcos_pliegos.csv`, `resultados/prueba_calcos_pliegos_parejas.csv` y
`resultados/prueba_calcos_pliegos_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: un pliego suelto y doblado tiene en contacto sus dos caras interiores (en el primero, 1v y 8r). En el libro de hoy solo se
  tocan las del pliego central de cada cuadernillo. Si los demás pasaron tiempo sueltos, la pintura de una cara pudo dejar un calco en la otra.
- *Qué cambia frente a la propuesta*: pedía buscar en todo el libro. Aquí hay una sola candidata por página: 21 parejas, tres por
  cuadernillo de A a G.
- *Medida*: en el pergamino libre de cada página, el tono sin sus cambios suaves, descontando el reverso, que se transparenta, y el halo del
  propio dibujo. La nota dice cuánto encaja con la pintura de la otra página, en espejo, frente a páginas a más de ocho hojas (fondo: 0).
- *Control positivo*: las páginas que hoy se tocan dan 2,02, y el 80 % supera el percentil 95 del fondo. Sin espejo, 0,10. Las
  que están cerca pero no se tocan, 0,00. El detector mide contacto, no cercanía.
- *Regla*: sí si p < 0,05 frente a otros repartos dentro del cuadernillo, p < 0,05 frente a páginas lejanas, p ≤ 0,10 sin cada cuadernillo
  y p ≥ 0,05 sin espejo. Con calcos como los de hoy en la mitad de los pliegos se cumple el 87 % de las veces (el 42 % si son uno de cada
  cinco); sin ninguno, el 1 %.
- *Lo ya visto*: los calcos entre páginas que hoy se tocan, usados para ajustar el detector y ya descritos a ojo por J. Stolfi y N. Pelling.
  Un primer sondeo, a menos resolución, casi no los veía.
- *Predicción*: sin señal en las caras interiores, ni en las exteriores, ni en las demás parejas del cuadernillo.
- *Sello*: commit local `f99575f`, antes de comprobar.

**Resultado.**

| Parejas de páginas | Parejas | Nota | p |
|:--|:--:|:--:|:--:|
| **Caras interiores del pliego, frente a otros repartos** | 21 | 0,02 | 0,15 |
| Caras interiores, frente a páginas lejanas | 21 | 0,02 | 0,41 |
| Caras interiores, sin cada cuadernillo | 18 | −0,05 a 0,13 | 0,035 a 0,42 |
| Caras exteriores del pliego (secundaria) | 26 | 0,18 | 0,041 |
| Otras parejas del cuadernillo que no se tocan (secundaria) | 302 | 0,00 | 0,43 |
| Páginas que hoy se tocan (referencia) | 55 | 2,02 | < 0,0001 |

**Sin señal en las caras interiores.** Los calcos que se ven son los del orden actual, también entre un cuadernillo y el siguiente (2,63 en
siete cambios). Se cumplen dos de las tres predicciones; falla la de las caras exteriores.

*Añadido tras ver los datos*:
- **Cuánto cabe todavía.** El exceso de nota de las caras interiores es el 1 % del de las páginas que se tocan, con un límite superior del 95 %
  en el 13 %.
- **Las caras exteriores quedan en indicio débil.** No están corregidas por comparaciones. La pareja que más pesaba, 44r-45v, no resiste un
  detector más estricto, que solo admite el desplazamiento vertical que muestran los contactos reales (nota 0,06). El conjunto se queda en
  0,20 (p 0,022), menos de una décima parte de un contacto de hoy (2,37). Sin los pliegos centrales, p 0,066.
- **Candidatas sueltas.** Con ese detector, las mejores son 50v-55r (interior, p 0,0018) y 27r-30v (exterior, p 0,0005). Salen de elegir
  la mejor de 21 y de 26 tras ver los datos: sirven para mirarlas, no como prueba.
- La hoja 12 falta, y por eso hoy se tocan 11v y 13r. Su nota es baja (0,39; solo el 11 % de las páginas que se tocan la tiene igual o
  menor). Encaja con que los calcos se formaran cuando la hoja 12 seguía ahí, pero es un solo caso.

**Límite.** No demuestra que los pliegos no estuvieran sueltos. Pudieron estarlo sin dejar marca, por poco tiempo, en seco o antes de pintarse.
Lo que dice es que el contacto que dejó huella fue el del libro ya ordenado como hoy. No contradice la prueba 85, que habla de cómo se
escribió. Solo mide pintura, en el herbario y con fotos.

## Prueba 93: orden de dibujo, escritura y pintura, piloto (2026-12-22)

**Propuesta: Astra_6.3** (`Codex_contribution/2026-12-22_00-12_plan_fabricacion_voynich.md`, propuesta 2). Piloto y ejecución: Claude.

### Nonagésima tercera prueba: ¿se ve en las fotos qué se hizo primero? (piloto, sin predicción sellada)

Script: [analisis/prueba_orden_trazos.py](analisis/prueba_orden_trazos.py). Semilla 20261293. Datos: `resultados/prueba_orden_trazos.csv`,
`resultados/prueba_orden_trazos_cruces.csv` y `resultados/prueba_orden_trazos_paginas.csv` (incluye la lectura a ojo).

**Antes de mirar.**
- *Pregunta*: la propuesta pide clasificar cruces de trazos, letras y pintura para saber qué se hizo primero. El piloto pregunta algo previo:
  si las fotos permiten distinguirlo y si hay encuentros suficientes.
- *Material*: 120 páginas del herbario a resolución completa, unos 17 píxeles por milímetro.
- *Medida*: en los trazos que entran en línea recta desde el pergamino en la pintura, el contraste de dentro entre el de fuera. Pintura
  opaca encima del trazo: cerca de 0. Pintura transparente, o tinta encima: cerca de 1.
- *Controles*: los mismos trazos con la pintura de otra página como plantilla, donde no hay ninguna capa; y «tinta encima» simulada,
  multiplicando el pergamino por el color de esa pintura.
- *Lo que falta*: un control positivo de orden conocido. La propuesta pedía muestras modernas y no las hay.
- *Lo ya visto*: la medida se ajustó mirando recortes de estas mismas páginas, y el criterio de viabilidad se escribió después. Es un piloto
  exploratorio: no hay predicción ni sello. Una primera versión confundía «tinta encima» con «pintura encima» (0,47 y 0,41) y se descartó.
  También se probó un control con la pintura del reverso, que solo daba 11 cruces.

**Resultado.**

| Cruces de trazo y pintura | Cruces | Páginas | Contraste dentro / fuera (mediana) | 5 % a 95 % |
|:--|:--:|:--:|:--:|:--:|
| Trazos que entran en la pintura | 11 | 11 | 0,38 | 0,09 a 1,28 |
| Control: sin ninguna capa | 485 | 110 | 0,94 | 0,31 a 1,63 |
| Control: tinta encima, simulada | 28 | 25 | 0,82 | 0,10 a 1,73 |

**No es viable con estas fotos.** Tres razones:
- **Hay muy pocos cruces.** La pintura rellena hasta el contorno y rara vez lo pasa: 11 cruces limpios en 120 páginas.
- **El error es demasiado grande.** La tinta cambia de tono dentro de un mismo trazo. Para notar una capa en un cruce suelto, tendría que tapar
  más de dos tercios del contraste (69 %). En la simulación con tinta encima, 5 de 28 cruces dan un valor igual de bajo sin que nada los tape.
- **Mirados uno a uno, no resuelven el orden.** Los valores bajos son sobre todo trazos que acaban en el borde de la pintura. Donde el trazo
  sigue dentro (54r, 87r, 39r), se ve casi igual de oscuro, y eso vale para los dos órdenes.

**Letras y pintura.** De 366 sitios donde un trazo del tamaño de una letra toca pintura, casi todos son partes del dibujo. A ojo quedan 25
páginas con letras que tocan o casi tocan color:

| Lo que se ve | Páginas |
|:--|:--:|
| La pintura parece tapar una letra (4r, 49r) | 2 |
| Se solapan, pero no se sabe qué va encima | 7 |
| Solo se rozan | 16 |

En 4r es un goterón azul, no el relleno de un dibujo. En 49r, el trazo cortado puede ser del contorno de la flor.

**La escritura esquiva la pintura.** Caen sobre ella 331 trazos con tamaño de letra. Al desplazar la pintura de 10 a 29 mm caerían 2.017
de media: la sexta parte (0,16; intervalo del 95 % por pliegos u hojas, 0,13 a 0,21), y pasa en 117 de 120 páginas. Texto y dibujo están
encajados uno con otro, pero la medida no dice cuál se adaptó a cuál.

**Límite.** No dice que no haya un orden, sino que estas fotos no lo muestran. La lectura a ojo es de un solo lector, sin cegar. El cociente de
la esquiva puede ser algo mayor, porque una letra pegada a un contorno se cuenta como dibujo; y menor, porque entre las 331 hay detalles
del dibujo. Harían falta microscopio, luz rasante o imágenes multiespectrales.

## Pruebas 94 a 96: signos equivalentes, relleno copiado y el Naibbe al revés (2026-12-22)

Tres intentos de avanzar en el descifrado con lo que ya se tiene, sin descargas ni el manuscrito delante. Cada uno con su control
positivo (un texto real escondido de esa manera, que el método debe recuperar) y su predicción sellada antes de mirar el Voynich.

### Nonagésima cuarta prueba: ¿hay signos equivalentes que se eligen por hoja o por pliego? (predicción registrada)

Script: [analisis/prueba_signos_equivalentes.py](analisis/prueba_signos_equivalentes.py). Semilla 20261294. Datos:
`resultados/prueba_signos_equivalentes_prediccion.json`, `resultados/prueba_signos_equivalentes_calibracion.csv`,
`resultados/prueba_signos_equivalentes_calibracion_resumen.csv`, `resultados/prueba_signos_equivalentes.csv` y
`resultados/prueba_signos_equivalentes_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: el texto cambia de pliego en pliego sobre todo en la forma de las palabras (pruebas 84 y 88). ¿Lo explican unos pocos signos
  que serían dos maneras de escribir lo mismo (homófonos), elegidos por costumbre o por una clave que cambia en cada sesión?
- *Medida*: para cada pareja de signos (ch, sh y las «gallows» con pedestal cuentan como uno; 19 signos con al menos el 0,5 %), los
  *marcos* son palabras con un hueco donde caben los dos y dan dos palabras que existen. Cada aparición es una elección; se le resta la
  proporción de su marco en su grupo (cuadernillo, escriba y lengua). Los marcos se parten en dos mitades al azar y se mide si la hoja que
  prefiere un signo en unas palabras lo prefiere también en las otras (correlación entre hojas del mismo grupo; cuatro repartos; nulo, 2.000
  permutaciones de hojas dentro del grupo). Equivalente si p < 0,05 / parejas medidas, con 300 elecciones y 20 hojas como mínimo.
- *Rondas*: la pareja más fuerte se une y se vuelve a medir, hasta que no quede ninguna (como mucho ocho). Hace falta porque, en el piloto,
  cualquier letra emparejada con un gemelo heredaba su costumbre.
- *Control positivo*: cinco textos reales (Dante, Boccaccio, Muntaner, Curial e Güelfa y los Nibelungos) en las mismas hojas, grupos y
  pliegos del Voynich, con el mismo número de palabras por hoja. Tres letras frecuentes reciben un signo gemelo, con una costumbre por
  pliego. Encuentra 15 de 15 con costumbre fuerte, Beta(2, 2), 14 de 15 con costumbre débil, Beta(5, 5), y 15 de 15 si la costumbre es de
  cada hoja. Al unirlos, el exceso de parecido de pliego de la prueba 84 baja un 74 % de media (55 % a 91 %); con uniones al azar, un 8 % a
  un 19 %.
- *Control negativo*: los mismos textos sin gemelos dan 3 parejas en 5 libros (Boccaccio c/s y s/t; Curial d/t).
- *Regla*: informativa si encuentra el 80 % de los gemelos fuertes y como mucho una pareja falsa por libro; se cumple. Unir las parejas
  «explica» el parecido de pliego si su exceso baja al menos a la mitad y más que con uniones al azar.
- *Lo ya visto*: en la 88, 42 de 66 parejas de signos variaban por pliegos (8 tras Bonferroni). k y t, p y f, ch y sh se han propuesto como
  variantes (NO VERIFICADO aquí). En la calibración se cambió una cosa antes de sellar: la bajada del parecido se mide sobre su exceso
  respecto al nulo, porque sobre el valor bruto ni los controles pasaban del 45 %.
- *Predicción*: al menos una pareja equivalente; entre ellas, k/t; unirlas no explica el parecido de pliego (baja menos de la mitad).
- *Sello*: commit local `15267ff`, antes de comprobar.

**Resultado.**

| Libro | Parejas unidas | ¿Se detiene? | Bajada del parecido de pliego al unirlas |
|:--|:--:|:--:|:--:|
| **Voynich** | **8** | **No: llega al tope de ocho rondas** | **18 %** (al azar, 0,4 %; p 0,024) |
| Textos con gemelos, Beta(2, 2) (5) | 3 a 4 | Sí | 55 % a 91 % (al azar, 8 % a 19 %) |
| Textos sin gemelos (5) | 0 a 2 | Sí | — |

En la primera ronda, el Voynich tiene 10 parejas equivalentes de 123 medidas.

Uniones, por orden: ch/d, ch/e, ch/r, a/o, ch/k, ch/l, ch/a y ch/sh. Comparten la costumbre las dos hojas del pliego en ch/d (p 0,0015),
a/o (0,007), ch/a (0,0015) y ch/sh (0,031); en las demás, no.

**No son unos pocos homófonos.** Se cumplen la primera y la tercera predicción. La segunda, según la regla, no: k/t es equivalente en la
primera ronda (z 4,0) y en la segunda (3,7), pero no llega a unirse porque antes la k se une a ch. Lo importante es lo que no se predijo:
el Voynich no se parece a ningún control. Un texto con homófonos da tantas parejas como homófonos tiene y se detiene; uno sin ellos da
cero, una o dos. El Voynich da diez en la primera ronda y sigue dando parejas tras ocho uniones, casi todas con ch. Cada hoja tiene una
costumbre que mueve a la vez muchos signos, y unir ocho parejas explica solo el 18 % del parecido de pliego.

*Añadido tras ver los datos*: la cadena de uniones con ch es efecto de unir de una en una: cuando una pareja ya unida tiene costumbre, el
signo resultante la hereda. Las parejas fuertes de la primera ronda son ch/d, ckh/q, ch/sh, k/t, d/e, r/s, a/o y n/r.

**Límite.** Mide la costumbre por hoja dentro de cuadernillo, escriba y lengua, no qué letra representa cada signo. Un texto real con la
ortografía de varias manos o de varias épocas también daría parejas (los negativos dan alguna). Con ocho rondas como tope no se sabe dónde
pararía.

### Nonagésima quinta prueba: ¿aparece una lengua al quitar las palabras que parecen copiadas? (predicción registrada)

Script: [analisis/prueba_quitar_relleno.py](analisis/prueba_quitar_relleno.py). Semilla 20261295. Datos:
`resultados/prueba_quitar_relleno_prediccion.json`, `resultados/prueba_quitar_relleno_calibracion.csv` y
`resultados/prueba_quitar_relleno.csv`.

**Antes de mirar.**
- *Pregunta*: los cifrados que más se acercaban al Voynich (pruebas 7 y 32-36) mezclan el mensaje con nulas copiadas de lo ya escrito.
  Si se quita lo que parece copiado, ¿queda un orden de palabras de lengua?
- *Filtro*: se quita una palabra de cuatro signos o más que sea igual, o a un signo, de otra de la línea anterior o de lo que va de la
  suya. El mínimo de cuatro signos se eligió en el piloto, con lenguas y controles: sin él, el filtro se llevaba palabras cortas que una
  lengua repite de verdad.
- *Medida*: orden de palabras más allá del contacto. Información mutua entre palabras vecinas (sin la primera ni la última de la línea ni
  parejas casi iguales) frente a barajados que solo cambian de sitio palabras con la misma primera y última letra, en bloques de unas 1.000
  palabras: las letras de contacto no cambian. En 7.000 palabras antes y después del filtro. Una primera versión (información mutua
  condicionada al contacto) daba negativa en todas las lenguas por el sesgo de la estimación y se descartó en el piloto.
- *Controles*: ocho textos reales (latín, italiano antiguo dos veces, occitano, catalán dos veces, alemán medio, hebreo) tal cual, y con un
  40 % de nulas copiadas de dos maneras: como el escriba de la prueba 32 (casi todas de lejos) o todas de la línea anterior. Sin significado:
  la autocopia G4, tres veces.
- *Calibración*: tal cual, las lenguas dan de 0,036 (occitano) a 0,273 (hebreo); la autocopia, de 0,003 a 0,016. Techo sin significado
  (la autocopia después del filtro, más 0,02): 0,038. Después del filtro pasan el techo el 62 % de las lenguas con nulas de la línea
  anterior y el 25 % con las del escriba: el relleno que se copia de lejos no se puede quitar, y para ese caso la prueba no es informativa.
- *Regla*: aparece orden de lengua si, después del filtro, el orden más allá del contacto pasa el techo.
- *Lo ya visto*: el orden del Voynich es débil y casi todo de contacto (pruebas 16, 17 y 24). No se había medido esta cantidad en el Voynich.
- *Predicción*: ni en A ni en B aparece orden de lengua después del filtro; antes del filtro, los dos por debajo del techo; el filtro quita
  en el Voynich más que en cualquier lengua.
- *Sello*: commit local `cc60803`, antes de comprobar.

**Resultado.**

| Texto | Palabras quitadas | Orden más allá del contacto, antes | Después del filtro | Contacto (antes → después) |
|:--|:--:|:--:|:--:|:--:|
| **Voynich B** | **27 %** | **0,078** | **0,039** | 0,213 → 0,133 |
| **Voynich A** | **20 %** | **0,023** | **−0,015** | 0,111 → 0,098 |
| Lenguas tal cual (8) | 2 % a 8 % | 0,036 a 0,273 | 0,033 a 0,231 | — |
| Lenguas con nulas de la línea anterior (8) | 17 % a 30 % | 0,005 a 0,107 | 0,009 a 0,145 | — |
| Autocopia G4 (3) | 21 % | 0,003 a 0,016 | −0,010 a 0,018 | — |

Techo sin significado: 0,038.

**Quitar el relleno no saca una lengua; el Voynich B ya tenía algo de orden.** Por la letra de la regla, el Voynich B «pasa» después del
filtro (0,039 frente a 0,038), pero por una milésima y bajando: el filtro le quita la mitad del orden que tenía, al revés de lo que haría
con una lengua escondida bajo nulas. El A queda por debajo antes y después. Se cumple la tercera predicción (el filtro quita del 20 % al
27 %, frente a un 8 % como mucho en las lenguas), falla la segunda en B, y la primera se cumple en A y en B falla por la letra de la regla.

*Añadido tras ver los datos*: lo nuevo es que el Voynich B tiene orden de palabras más allá de las letras de contacto (0,078), por encima
de la autocopia y al nivel del latín de César (0,089) o del Boccaccio (0,085). La mitad desaparece al quitar las
palabras que repiten, casi igual, una de la línea anterior o de la misma; en las lenguas, el filtro quita mucho menos y el orden apenas baja.

**Límite.** Con una sola ventana de cada lengua de Currier, el ruido de la medida es de unos ±0,03 bits. El filtro solo ve copias cercanas:
si el relleno se copió de lejos, esta prueba no puede quitarlo (potencia del 25 %).

### Nonagésima sexta prueba: ¿se rompe el Voynich si se ataca como un Naibbe? (predicción registrada)

Script: [analisis/prueba_naibbe_inverso.py](analisis/prueba_naibbe_inverso.py). Semilla 20261296. Datos:
`resultados/prueba_naibbe_inverso_prediccion.json`, `resultados/prueba_naibbe_inverso_calibracion.csv`,
`resultados/prueba_naibbe_inverso.csv` y `resultados/prueba_naibbe_inverso_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: el Naibbe (prueba 28) cifra cada letra con un trozo de palabra: un principio o un final, sacados de unas tablas. Reproduce
  la forma de las palabras del Voynich. Si el Voynich fuera un cifrado de ese tipo, ¿se podría romper sin conocer las tablas?
- *Ataque*: sin saber nada de la clave, se parten las palabras en piezas (las que aparecen 12 veces o más, enteras; el resto, en principio y final,
  con un inventario lo más corto posible). Después se busca con recocido simulado (1,5 millones de pasos, doce arranques) la clave que
  asigna una letra a cada pieza y hace el texto más probable en latín (César y Plinio) o en italiano antiguo (Dante), con un modelo de
  cuatro letras y una penalización si las frecuencias de las letras se alejan de las de la lengua.
- *Medida*: lo bien que encaja la mejor clave con el orden real de las palabras, menos lo bien que encaja con las palabras barajadas, en
  bits por letra. Una lengua cifrada encaja mucho mejor en su orden; un texto sin significado, igual.
- *Control positivo*: un Naibbe de Descartes (latín) y otro del Decamerón (italiano), cifrados aquí, se rompen: el 92 % y el 94 % de las
  palabras exactas, con diferencias de 0,30 y 0,60 bits. *Negativo*: la autocopia G4 da −0,015 (latín) y −0,153 (italiano). Umbral:
  0,148 bits.
- *Ajuste antes de sellar*: en la primera calibración, con seis arranques, el control latino se rompió en uno solo; se subió a doce y se
  quitó la condición de que coincidieran los dos mejores arranques. El Voynich no se había atacado.
- *Lo ya visto*: el Naibbe reproduce la forma de las palabras del Voynich pero no su secuencia (prueba 28); ni la sustitución simple ni el
  cifrado verboso descifran el Voynich (pruebas 1, 2 y 7).
- *Predicción*: los controles se rompen; ni el Voynich B ni el A se rompen con latín ni con italiano; la diferencia del Voynich no pasa en
  más de 0,05 bits la de la autocopia con la misma lengua.
- *Sello*: commit local `7244f15`, antes de comprobar.

**Resultado.**

| Texto (10.000 palabras) | Lengua | Orden real | Barajado | Diferencia (bits por letra) |
|:--|:--:|:--:|:--:|:--:|
| **Voynich B** | latín | −3,702 | −3,760 | **0,058** |
| **Voynich B** | italiano | −3,841 | −3,893 | **0,052** |
| **Voynich A** | latín | −3,649 | −3,651 | **0,002** |
| **Voynich A** | italiano | −3,771 | −3,766 | **−0,005** |
| Naibbe de Descartes (control) | latín | −3,295 | −3,592 | 0,297 |
| Naibbe del Decamerón (control) | italiano | −3,211 | −3,808 | 0,597 |
| Autocopia G4 (sin significado) | latín / italiano | — | — | −0,015 / −0,153 |

Umbral para romperse: 0,148.

**No se rompe.** Se cumplen las tres primeras predicciones: ni el A ni el B llegan al umbral con ninguna de las dos lenguas, y lo que sale
no se lee («pitetitubicietquirificieae…»). La cuarta falla en tres de los cuatro casos: el Voynich B da 0,05-0,06 con las dos lenguas, más
que la autocopia con latín (−0,015 + 0,05); y el valor de la autocopia con italiano (−0,153) sale de un solo arranque con suerte en el
barajado, y por eso deja fuera también al Voynich A con italiano.

*Añadido tras ver los datos*: el Voynich B encaja algo mejor en su orden real que barajado con las dos lenguas, lo mismo que la prueba 95
encontró por otro camino (orden de palabras más allá de las letras de contacto). Es una quinta o una décima parte de lo que da un texto
de verdad cifrado así, y no hace legible nada.

**Límite.** Solo latín e italiano antiguo, y solo el cifrado de tipo Naibbe con una letra por pieza. Si el Voynich usara otra lengua,
abreviaturas, o piezas que valen más de una letra, este ataque no lo vería. Con 10.000 palabras, la búsqueda tiene ruido (la autocopia
con italiano pasó de −0,033 a −0,153 al cambiar los arranques).

## Pruebas 97 a 101: el orden de las palabras, más lenguas, la costumbre de la hoja y las etiquetas (2026-12-22)

Cinco preguntas que dejaron abiertas las pruebas 6, 91 y 94 a 96, sin descargas. Cada una con controles y predicción sellada antes de
mirar el Voynich. El sello de la 101 es anterior a los de la 99 y la 100 porque se terminó antes.

### Nonagésima séptima prueba: ¿reproduce un generador sin significado el orden de palabras del Voynich B? (predicción registrada)

Script: [analisis/prueba_orden_generador.py](analisis/prueba_orden_generador.py) y, añadido después,
[analisis/prueba_orden_generador_adicional.py](analisis/prueba_orden_generador_adicional.py). Semilla 20261297. Datos:
`resultados/prueba_orden_generador_prediccion.json`, `prueba_orden_generador_calibracion.csv`, `prueba_orden_generador.csv`,
`prueba_orden_generador_resumen.csv` y `prueba_orden_generador_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 95 vio que el Voynich B tiene algo de orden entre palabras vecinas más allá de las letras que se tocan. ¿Lo da
  también un texto sin mensaje?
- *Medida*: la de la 95, en ventanas de 7.000 palabras: información entre parejas de palabras vecinas del interior de la línea, sin
  las casi iguales, menos la de 50 barajados que solo cambian entre sí palabras con la misma primera y última letra en bloques de
  unas 1.000.
- *Generadores*, 48 ventanas de cada uno: la autocopia (prueba 5), la copiadora por línea (prueba 21), el escriba de la prueba 78 con
  mensaje y el mismo escriba con el mensaje barajado.
- *Control positivo*: ocho lenguas reales. Dan de 0,043 a 0,271 bits (mediana 0,129), y siete de las ocho pasan el techo de los
  generadores (0,062 bits, el mayor de los cuatro percentiles 95): la prueba es informativa.
- *Regla*: un generador reproduce el orden si al menos el 5 % de las medias de dos ventanas suyas llegan al valor del Voynich B.
- *Lo ya visto*: la ventana 1 del B y la del A (prueba 95). Por eso el dato principal son las ventanas 2 y 3 del B.
- *Predicción*: el B queda por encima del techo; el A, dentro de lo que dan los generadores; el B, por debajo de la mediana de las lenguas.
- *Sello*: commit local `0e61f2d`, antes de comprobar.

**Resultado.**

| Texto | Orden (bits) | Autocopia | Copiadora | Escriba con mensaje | Escriba sin mensaje |
|:--|:--:|:--:|:--:|:--:|:--:|
| Generadores: media (percentil 95) | — | 0,013 (0,026) | 0,015 (0,037) | 0,036 (0,062) | 0,031 (0,049) |
| **Voynich B, ventanas 2 y 3** | **0,062** | 0 % | 0 % | 4,3 % | 0 % |
| Voynich B, ventana 1 (ya vista) | 0,070 | 0 % | 0 % | 6,2 % | 0 % |
| Voynich A, ventana 1 (ya vista) | 0,022 | 27 % | 33 % | 73 % | 67 % |

Los porcentajes son la parte de los textos del generador que llega al valor del Voynich.

**Ninguno lo reproduce, pero por muy poco.** Se cumplen las tres predicciones. El Voynich B pasa el techo por menos de 0,001 bits, que es
menos que el ruido del barajado, y el escriba se queda a siete décimas del 5 %. Con la ventana 1, ya
vista, el escriba con mensaje sí llega a la regla (6,2 %).

*Añadido tras ver los datos* (1.000 barajados y 200 ventanas nuevas de cada generador): el B da 0,076, 0,053 y 0,071.
- Con las ventanas 2 y 3 llegan el 3,6 % de los textos del escriba con mensaje y el 4,1 % de los del escriba sin él. Con las tres
  ventanas, el 0,3 % y el 0,6 %, aunque la primera ya se había visto.
- En todo el B, lo que se ordena no son solo las palabras: también las longitudes (0,013 bits; z 10), la penúltima letra con la
  segunda de la siguiente (0,034; z 17) y las «gallows» (0,0007; z 6).
- Parejas más frecuentes de lo esperado: «or aiin» (40 frente a 24), «ol shedy» (22 frente a 13), «chedy qokeey» (19 frente a 9).

**Límite.** El B tiene la mitad del orden de una lengua típica. Un escriba sin mensaje ya da la mitad del orden del B sin haberse ajustado para
ello, así que una variante podría alcanzarlo. Esto no demuestra que haya una lengua: dice que ninguno de estos cuatro generadores basta.

### Nonagésima octava prueba: ¿dónde está ese orden? (predicción registrada)

Script: [analisis/prueba_orden_origen.py](analisis/prueba_orden_origen.py). Semilla 20261298. Datos:
`resultados/prueba_orden_origen_prediccion.json`, `prueba_orden_origen_calibracion.csv`, `prueba_orden_origen.csv` y
`prueba_orden_origen_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: ¿el orden del Voynich B viene del vocabulario de cada página, del sitio en la línea, de una sección, o de la propia
  sucesión de palabras?
- *Medida*: la de la 97, en cuatro ventanas de 5.000 palabras del B (dos de estrellas, balneológica y resto), con barajados cada vez más
  estrictos: por bloque, dentro de la página, y dentro de la página y del sitio (abre párrafo, segunda, penúltima u otra). Si el orden
  viene de algo que el barajado respeta, desaparece.
- *Controles*: ocho lenguas; 40 textos sin mensaje, para el techo; y seis mezclas con vocabulario propio de cada página y sin orden, que
  no pasan ningún techo (como mucho, 0,027).
- *Quitado antes de sellar*: un cuarto barajado, que respeta las dos letras de cada extremo, no es informativo (0 de 8 lenguas pasan su
  techo). Se da solo como descripción.
- *Predicción*: el B pasa el techo con el barajado de bloque; con el de página conserva una parte menor que cualquier lengua; ninguna
  sección se separa de las otras.
- *Sello*: commit local `89caebf`, antes de comprobar.

**Resultado.**

| Barajado | Voynich B (bits) | Techo sin mensaje | ¿Pasa? | Parte que queda | Mínimo en las lenguas |
|:--|:--:|:--:|:--:|:--:|:--:|
| Por bloque | 0,053 | 0,046 | Sí | 1 | 1 |
| Dentro de la página | 0,047 | 0,042 | Sí | 0,88 | 0,73 |
| Página y sitio en la línea | 0,049 | 0,037 | Sí | 0,93 | 0,61 |
| Dos letras de cada extremo (no informativo) | 0,028 | 0,034 | No | 0,53 | — |

Por secciones, con el barajado de bloque: estrellas 0,032 y 0,079 (dos ventanas), balneológica 0,053, resto 0,049.

**Está en la propia sucesión de palabras y repartido por todo el B.** Se cumplen la primera predicción y la tercera (|z| ≤ 0,16 entre
secciones). La segunda falla: al respetar la página o el sitio queda casi todo el orden, como en las lenguas.

**Límite.** Las dos ventanas de estrellas difieren entre sí (0,032 y 0,079) más que las secciones: con este tamaño solo se vería una sección
muy distinta. No se han medido por separado los escribas ni cada posición de la línea. En B, la sección de estrellas es del escriba 3 y la
balneológica del 2, así que escriba y sección van juntos.

### Nonagésima novena prueba: ¿encaja con otras lenguas, o con piezas que valgan una sílaba? (predicción registrada)

Script: [analisis/prueba_piezas_lenguas.py](analisis/prueba_piezas_lenguas.py) (usa numba). Semilla 20261299. Datos:
`resultados/prueba_piezas_lenguas_prediccion.json`, `prueba_piezas_lenguas_calibracion.csv`,
`prueba_piezas_lenguas_calibracion_resumen.csv`, `prueba_piezas_lenguas.csv` y `prueba_piezas_lenguas_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 96 ajustó al Voynich una sustitución por piezas de palabra con latín e italiano antiguo, una letra por pieza.
  ¿Cambia algo con occitano, catalán, alemán medio o hebreo, o si cada pieza vale una sílaba?
- *Medida*: la de la 96: lo bien que encaja la mejor clave con el orden real de las palabras menos lo bien que encaja con las palabras
  barajadas, en bits por letra (o por sílaba). Diez arranques de 2 millones de pasos con letras; cuatro de 8 millones con sílabas (las 300
  más frecuentes).
- *Control positivo*: un texto de cada lengua cifrado igual, que el modelo no ha visto. *Negativos*: la autocopia y dos textos del escriba de
  la 78 sin mensaje.
- *Regla*: encaja si llega a la mitad de la diferencia del control y supera en 0,05 bits al mayor negativo. Un modelo es informativo si su
  control supera al mayor negativo en 0,1 bits.
- *Lo ya visto*: en la 96, el B da 0,05-0,06 bits y el A, 0,00. El piloto, solo con textos cifrados aquí, ya mostró que ni el hebreo
  ni las sílabas se recuperan, ni con diez veces más pasos.
- *Predicción*: ni el B ni el A encajan con ningún modelo informativo; el B da más que el A en la mayoría de los modelos de letras.
- *Sello*: commit local `7401c39`, antes de comprobar.

**Resultado.**

| Modelo | Control: palabras recuperadas | Control (bits) | Mayor negativo | Umbral | Voynich B | Voynich A |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Occitano, letras | 94 % | 0,554 | 0,034 | 0,277 | **0,082** | **0,024** |
| Catalán, letras | 90 % | 0,516 | 0,049 | 0,258 | **0,087** | **0,029** |
| Alemán medio, letras | 92 % | 1,093 | 0,044 | 0,546 | **0,069** | **0,034** |
| Italiano, sílabas (se recupera mal) | 38 % | 0,279 | 0,085 | 0,140 | 0,051 | 0,032 |
| Hebreo, letras (no informativo) | 4 % | 0,006 | 0,009 | 0,059 | 0,030 | 0,003 |
| Latín, sílabas (no informativo) | 11 % | 0,116 | 0,061 | 0,111 | 0,096 | 0,008 |

**No encaja con ninguna de las tres lenguas que se podían comprobar.** Se cumplen las tres predicciones. En occitano, catalán y alemán
medio los controles se recuperan casi enteros, y el Voynich B se queda entre la octava parte y la tercera parte del umbral. El B da más que
el A en los cuatro modelos de letras y supera al mayor negativo por poco (0,02-0,05 bits), lo que cuadra con el resto de orden de las pruebas 95 a 98.

**Límite.** El hebreo y las sílabas quedan **sin comprobar**: el método no recupera sus propios controles, así que no dice nada del Voynich. El
italiano por sílabas cumple la regla de informativo, pero su control solo se lee en un 38 %, y no se cuenta como descarte. Sigue fuera
cualquier cifrado con abreviaturas o con palabras nulas. El hebreo ya se había probado con otro método (prueba 10).

### Centésima prueba: ¿es una sola cosa la costumbre de cada hoja, y va con la tinta? (predicción registrada)

Script: [analisis/prueba_costumbre_hoja.py](analisis/prueba_costumbre_hoja.py) y, añadido después,
[analisis/prueba_costumbre_hoja_adicional.py](analisis/prueba_costumbre_hoja_adicional.py). Semilla 20261300. Datos:
`resultados/prueba_costumbre_hoja_prediccion.json`, `prueba_costumbre_hoja_calibracion.csv`, `prueba_costumbre_hoja.csv` y
`prueba_costumbre_hoja_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la prueba 94 vio que cada hoja prefiere unos signos a otros en muchas parejas a la vez. ¿Se mueven todas juntas, como si
  hubiera un solo estado de fondo, o cada una por su lado?
- *Medida*: cinco parejas de la 94 sin signos repetidos (ch/d, k/t, r/s, a/o y cth/e). Se compara la preferencia de cada hoja en el recto con
  la del verso, que son textos distintos, dentro de cada grupo de cuadernillo, escriba y lengua. *Q* vale 1 si las cinco siguen una sola
  costumbre y 0 si son independientes.
- *Controles*: cinco textos reales en las mismas hojas, con cinco letras duplicadas que dependen de un solo número por pliego (Q de 0,81 a
  1,30) o de cinco números independientes (Q de −0,01 a 0,10). Se distinguen siempre.
- *Corregido antes de sellar*: al principio se barajaban hojas sueltas y el control de costumbres independientes daba falsos positivos
  (del 25 % al 58 %), porque las dos hojas de un pliego comparten costumbre. Se pasó a mover pliegos enteros: del 0 % al 3 %.
- *Tinta*: en los 23 pliegos del herbario con tinta medida (prueba 91), relación entre las cinco preferencias y el tono. Solo tiene
  potencia para relaciones fuertes (82 % con correlación 0,7; 30 % con 0,5).
- *Regla*: una sola costumbre si Q ≥ 0,87 y p < 0,05; independientes si Q ≤ 0,08 y p ≥ 0,05; en otro caso, relacionadas pero más de una.
- *Predicción*: están relacionadas; son más de una; la tinta no muestra relación.
- *Sello*: commit local `f0f70f0`, antes de comprobar.

**Resultado.**

| Medida | Valor | p | Lectura |
|:--|:--:|:--:|:--|
| Q entre las cinco parejas | −0,19 | 0,98 | Independientes |
| Relación con la tinta (suma de r²) | 1,18 | 0,0045 | Hay relación, sin corregir los signos |

**No es una sola costumbre: son varias, y van por libre.** Las cinco parejas tienen costumbre propia (recto y verso van en el mismo sentido en todas), pero
ninguna predice a las demás. Fallan la primera predicción y la tercera; la segunda se cumple.

**La relación con la tinta queda sin resolver.** La prueba registrada la da (p 0,0045), pero usó el tono sin corregir, y la 91 ya advertía
de que unos signos dejan más tinta que otros. *Añadido tras ver los datos*:

| Tono de la tinta | Las dos caras | Costumbre de una cara y tinta de la otra | Sin la posición en el cuadernillo |
|:--|:--:|:--:|:--:|
| Tal cual | p 0,0045 | p 0,003 | p 0,004 |
| Sin el pergamino | p 0,003 | p 0,002 | p 0,001 |
| Sin el pergamino ni los signos de la página | p 0,30 | p 0,30 | p 0,03 |

No la explican el pergamino ni la posición. Desaparece al descontar los signos de la página, y eso admite dos lecturas: que era un efecto
de los signos sobre la medida, o que la corrección quita también la señal, porque la costumbre consiste precisamente en usar unos signos más
que otros. Con estos datos no se separan.

**Límite.** Que las costumbres sean independientes no excluye una causa común que mueva cada pareja en un sentido distinto cada vez (por
ejemplo, copiar de páginas distintas). Cinco parejas de signos, y tinta solo en 23 pliegos del herbario.

### Centésima primera prueba: ¿son nombres de plantas las etiquetas de la farmacia? (predicción registrada)

Script: [analisis/prueba_nombres_plantas.py](analisis/prueba_nombres_plantas.py). Semilla 20261301. Datos:
`resultados/prueba_nombres_plantas_prediccion.json`, `prueba_nombres_plantas_potencia.csv`, `prueba_nombres_plantas.csv` y
`prueba_nombres_plantas_correspondencias.csv`.

**Antes de mirar.**
- *Cambio sobre lo propuesto*: la idea era comparar las etiquetas de las plantas con las primeras palabras de su página. El herbario
  casi no tiene etiquetas y la farmacia ya se había comparado con su texto en la prueba 6. Se compara la farmacia con el herbario.
- *Pregunta*: si la etiqueta de un fragmento de planta de la farmacia fuera su nombre, y la primera palabra de una página del herbario el
  nombre de la suya, deberían coincidir. Tres preguntas, cada una con p < 0,0167:
  1. *Misma planta*: en 31 correspondencias publicadas entre un fragmento y una planta del herbario (R. Zandbergen, Th. Petersen y J. Stolfi),
     ¿se parece la etiqueta a la primera palabra de esa página más que a la de otras?
  2. *Herbario*: ¿coinciden las primeras palabras de las 128 páginas del herbario, sin la «gallow» inicial, con alguna etiqueta, más que
     otras palabras de la página y más que con palabras sueltas del texto de la farmacia?
  3. *Su página*: ¿empiezan los párrafos de la farmacia con una etiqueta de su misma página más que con las de otra?
- *Control positivo*: con nombres puestos a propósito, la mitad con un signo cambiado, cada pregunta los detecta al menos el 80 % de las veces
  si son el 20 % (1 y 3) o el 30 % (2) de los casos. Sin nombres, los falsos positivos son del 0 % al 1,5 %.
- *Lo ya visto*: las etiquetas de la farmacia no salen en su página más que en otra (prueba 6). Unas 20 etiquetas, sin comparar con nada.
- *Predicción*: sin relación en las tres.
- *Sello*: commit local `f3591f4`, antes de comprobar.

**Resultado.**

| Pregunta | Casos | Valor | Al azar | p |
|:--|:--:|:--:|:--:|:--:|
| 1. Misma planta: parecido con la primera palabra | 31 | 0,33 | 0,35 | 0,75 |
| 2. Herbario: páginas que empiezan como una etiqueta | 128 | 38 % | 35 % y 48 % | 0,99 |
| 3. Farmacia: párrafos que empiezan como una etiqueta de su página | 41 | 0 % | 5 % | 1 |
| 1, secundaria: cualquier palabra de la página | 31 | 0,70 | 0,71 | 0,66 |
| 1, secundaria: solo las nueve «misma planta» seguras | 9 | 0,23 | 0,24 | 0,70 |

**No hay señal de que sean nombres compartidos.** Se cumple la predicción en las tres. En la segunda, el primer azar cambia la primera
palabra por otra de su página y el segundo cambia las etiquetas por palabras del texto de la farmacia: las etiquetas se parecen a las
primeras palabras menos que un texto cualquiera.

**Límite.** Solo se descarta que coincidan en el 20-30 % de los casos o más. Las etiquetas podrían nombrar la parte usada, la preparación o la planta en
otra forma, y la primera palabra del herbario podría no ser el nombre. En 16 de las 31 correspondencias no se sabe a qué fila corresponde
la etiqueta y se usan todas las de la página, y las correspondencias son parecidos entre dibujos, seguros solo en nueve.

## Prueba 102: ajustar el generador al orden del Voynich B (2026-12-22)

### Centésima segunda prueba: ¿alcanza un escriba sin mensaje el orden de palabras del Voynich B? (predicción registrada)

Script: [analisis/prueba_ajuste_orden.py](analisis/prueba_ajuste_orden.py) y, añadido después,
[analisis/prueba_ajuste_orden_adicional.py](analisis/prueba_ajuste_orden_adicional.py). Semilla 20261302. Datos:
`resultados/prueba_ajuste_orden_prediccion.json`, `prueba_ajuste_orden_calibracion.csv`, `prueba_ajuste_orden.csv`,
`prueba_ajuste_orden_resumen.csv` y `prueba_ajuste_orden_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: en la prueba 97 el escriba de la 78 se quedó a las puertas del orden del Voynich B sin haberse ajustado para ello. ¿Lo alcanza con
  un gesto más, sin estropear lo demás?
- *Gesto*, con un solo parámetro *p*: cuando va a copiar una palabra de relleno, con probabilidad *p* copia la que ya siguió, en lo escrito, a una
  palabra como la que acaba de poner. Cuatro variantes: «como» es la misma palabra o una con las mismas dos últimas letras; y se busca cerca (las
  últimas 50 palabras) o en todo lo escrito. El texto llano son letras barajadas: no hay mensaje.
- *Ajuste*: *p* se elige para llegar a la media de las tres ventanas del B (0,067 bits), ya conocida. Nada más se ajusta.
- *Regla*, con 24 textos por variante hechos sobre seis textos que el ajuste no usa. Una variante explica el orden si cumple las tres:
  1. *orden*: el valor del B está en su intervalo de predicción del 90 %;
  2. *rasgos*: de los 19 de la prueba 78 conserva, de media, como mucho uno menos que el escriba sin el gesto;
  3. *cerca y lejos*: cuántas veces más de lo esperado se repite una pareja de palabras vecinas en el mismo bloque de 1.000 palabras y en
     bloques alejados. Los dos valores del B, en sus intervalos del 95 %. No se usa en el ajuste ni se había medido en el Voynich.
- *Controles*: tratada como si fuera el Voynich, cada variante se reconoce a sí misma entre el 86 % y el 93 % de las veces en la condición 3. De
  las ocho lenguas, la condición 3 rechaza las ocho con «misma palabra, cerca», seis con las dos de «dos últimas letras» y solo dos con «misma palabra, en todo lo
  escrito».
- *Corregido antes de sellar*: la primera banda, de percentiles, era demasiado estrecha (se reconocía a sí misma del 52 % al 78 %).
- *Lo ya visto*: el orden del B, los 19 rasgos, y que copiar parejas exactas da orden pero repite demasiadas en la página (prueba 26, con otro
  generador).
- *Predicción*: las cuatro alcanzan el orden; ninguna de las que miran cerca lo explica; al menos una de las que miran todo lo escrito, sí.
- *Sello*: commit local `2b73168`, antes de comprobar.

**Resultado.**

| Texto | *p* | Orden (bits) | Cerca | Lejos | Rasgos (de 19) | ¿Explica? |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| **Voynich B** | — | **0,067** | **1,49** | **1,46** | — | — |
| Escriba sin el gesto | 0 | 0,034 | 1,65 | 1,60 | 14,3 | No llega al orden |
| Misma palabra, cerca | 0,15 | 0,064 | 3,31 | 1,56 | 14,1 | No |
| Misma palabra, en todo lo escrito | 0,10 | 0,080 | 2,60 | 1,94 | 15,1 | No |
| Dos últimas letras, cerca | 0,30 | 0,066 | 2,62 | 1,59 | 14,5 | No |
| **Dos últimas letras, en todo lo escrito** | 0,40 | 0,074 | 1,87 | 1,68 | 15,0 | **Sí** |

**Sí: un escriba sin mensaje puede dar tanto orden como el Voynich B.** Se cumplen las tres predicciones. Lo consigue la variante que, según cómo
acaba una palabra, escribe otra que ya siguió a una terminación igual. Conserva, de media, tantos rasgos como
sin el gesto (15,0 y 14,3 de 19). Copiar parejas de palabras
enteras no sirve: las repite demasiado cerca, y en el Voynich B se repiten igual cerca que lejos. Pasa la condición de «cerca» por poco (el
mínimo era 1,46).

Por tanto, la cantidad de orden del B deja de ser un argumento a favor de una lengua. Tampoco lo es en contra.

*Añadido tras ver los datos* (72 ventanas nuevas por variante):
- La variante se mantiene en cerca y lejos: 1,50 y 1,48 en el B, dentro de 1,41-2,22 y 1,36-2,04.
- También da la relación entre la penúltima letra y la segunda de la palabra siguiente (0,047 bits; B, 0,052).
- **No da la relación entre las longitudes de dos palabras vecinas.** En el B vale 0,017 bits y en las variantes, 0,001-0,002. Además, su signo es
  raro:

| Texto | Correlación entre las longitudes de dos palabras vecinas |
|:--|:--:|
| **Voynich B** | **+0,08**: largas con largas, cortas con cortas |
| Seis de las ocho lenguas (italiano, occitano, catalán, alemán medio) | de −0,09 a −0,05: largas con cortas |
| Hebreo (Albo) y latín (César) | +0,02 y +0,01 |
| Escriba sin mensaje, las cinco versiones | de 0,00 a +0,01 |

**Límite.** Son cuatro intentos a favor del generador, con un parámetro ajustado al propio valor del B, y uno pasa por poco. Que un mecanismo pueda dar ese orden
no demuestra que se usara. El escriba sigue fallando en lo de siempre: el efecto de principio de línea, la longitud de las palabras y la
variedad de letras. Lo de las longitudes se ha visto después y en ocho textos: hace falta una prueba propia con predicción sellada, y no se han
buscado antecedentes.

## Prueba 103: por qué las palabras largas van con largas (2026-12-22)

### Centésima tercera prueba: ¿por qué en el Voynich las palabras largas van con largas? (predicción registrada)

Script: [analisis/prueba_longitudes_vecinas.py](analisis/prueba_longitudes_vecinas.py) y, añadido después,
[analisis/prueba_longitudes_vecinas_adicional.py](analisis/prueba_longitudes_vecinas_adicional.py). Semilla 20261303. Datos:
`resultados/prueba_longitudes_vecinas_prediccion.json`, `prueba_longitudes_vecinas_calibracion.csv`, `prueba_longitudes_vecinas.csv`,
`prueba_longitudes_vecinas_resumen.csv` y `prueba_longitudes_vecinas_adicional.csv`.

**Antecedentes.** El signo ya estaba publicado. Gaskell y Bowern (2022) encuentran que las longitudes seguidas se parecen en el Voynich y en
muchos galimatías escritos por personas, y que en la mayoría de las lenguas ocurre lo contrario; citan un trabajo anterior (Matlach, Janečková y Dostál, 2022;
no lo hemos leído). Usan el índice de Moran sobre el texto seguido, que no separa si el parecido viene de la página, de la línea o de la palabra de al
lado. En un foro (Voynich Ninja, «Word length autocorrelation», septiembre de 2025) se discute un valor negativo, −0,07, al calcular línea a línea.
Lo nuevo aquí es separar las causas.

**Antes de mirar.**
- *Medida*: correlación entre las longitudes de dos palabras seguidas de la línea, sin la primera ni la última y sin parejas casi iguales, menos
  la media de barajar las palabras. Cuatro niveles, cada vez más estrictos:
  1. *bloque*: se baraja dentro de unas 1.000 palabras;
  2. *página*: se baraja dentro de la página. Lo que queda ya no es que unas páginas tengan palabras más largas;
  3. *línea*: se baraja dentro de la línea, descontando el sitio en ella. Lo que queda es de las palabras vecinas;
  4. *línea y letras*: además se descuentan la primera y la última letra de cada palabra.
- *Regla*: la causa es «vecinas» si pasa el nivel de línea (p < 0,01); si no, «línea» o «página», según el último nivel que pase.
- *Controles*: 160 textos del escriba sin mensaje, con una sola causa plantada o con ninguna. Se clasifican bien 155 (en el tamaño del Voynich B, 78 de
  80). Referencias: 26 textos reales, seis de ellos también sin vocales y con las partículas cortas pegadas a la palabra siguiente, los
  generadores y el galimatías humano.
- *Lo ya visto*: el valor del B en bloques (prueba 102), que la relación pasaba el barajado de página (prueba 97) y el signo publicado.
- *Predicción*: en el B la causa son las vecinas; el A pasa al menos el nivel de página; las cuatro secciones del B dan positivo; y en el
  nivel de línea el B supera a las 22 lenguas que no son hebreo ni árabe.
- *Qué la refutaría*: que el B no pasara el nivel de línea.
- *Sello*: commit local `ec0f049`, antes de comprobar.

**Resultado.**

| Texto | Página | Línea | Línea y letras | Causa |
|:--|:--:|:--:|:--:|:--:|
| **Voynich B** | **+0,15** | **+0,11** | **+0,03** | **Vecinas** |
| Voynich B, por secciones (cuatro) | de +0,12 a +0,17 | de +0,08 a +0,12 | de +0,02 a +0,05 | Vecinas en las cuatro |
| **Voynich A** | **+0,09** | **+0,06** | **+0,03** | **Vecinas** |
| Hebreo y árabe (cuatro textos) | de +0,02 a +0,05 | de 0,00 a +0,03 | de +0,01 a +0,02 | Vecinas en los dos hebreos |
| Las otras 22 lenguas | de −0,21 a +0,02 | de −0,17 a +0,03 | de −0,07 a +0,02 | Vecinas solo en latín |
| Seis de ellas con las partículas pegadas | de −0,01 a +0,05 | de −0,01 a +0,03 | de −0,01 a +0,03 | Vecinas en tres |
| Generadores sin significado (cuatro) | de −0,01 a +0,02 | de −0,01 a +0,02 | de −0,01 a +0,01 | Ninguno en vecinas |
| Galimatías humano (38 textos) | 0,00 | −0,01 | 0,00 | Página: cada mano escribe palabras de un largo |

**Es la palabra de al lado, y en todo el manuscrito.** Se cumplen las cuatro predicciones. En el B el efecto es más del triple que en cualquier texto real medido.
A dos palabras de distancia casi desaparece (+0,01 en el nivel de página; p = 0,06). Sale igual con la transliteración de Takahashi, con la de
Claston y contando signos trazados en vez de letras.

**Las lenguas dan negativo por sus palabras cortas.** Artículos y preposiciones se alternan con palabras largas. Al pegarlos a la palabra
siguiente, el catalán de Muntaner pasa de −0,21 a +0,05 en el nivel de página. El hebreo y el árabe los escriben ya pegados y dan positivo. Así que el
signo positivo no excluye una lengua; lo que no da ninguna es el tamaño.

**El valor negativo del foro es un efecto del cálculo.** Con líneas tan cortas, hacer la correlación de cada línea y promediar da negativo aunque
no haya nada. Con esa cuenta el B da −0,06, pero con las palabras de cada línea barajadas da −0,16: el orden real sigue siendo positivo.

**En el galimatías humano no vemos ese efecto entre vecinas.** Los 38 textos juntos dan +0,07 en bloques y nada dentro de cada página: la diferencia está entre
personas. Gaskell y Bowern lo miden texto a texto y de otra manera, así que esto matiza su comparación, no la desmiente.

*Añadido tras ver los datos*:
- **La mitad va con las letras que se tocan.** Si solo se cambian de sitio palabras con la misma primera y última letra, el B baja de +0,15 a +0,07 en el nivel de
  página, y el A de +0,09 a +0,05.
- Lo que más se aparta de lo esperado es que se evita juntar cortas y largas: corta seguida de larga aparece 0,69 veces lo esperado, y larga seguida
  de corta, 0,83. Corta con corta, 1,29; larga con larga, 1,10.
- **Partir palabras no basta.** Si al copiar se metieran espacios de más, quedarían trozos cortos juntos. Partir al azar entre el 10 % y el
  40 % de las palabras del escriba sin mensaje da como mucho +0,06 en el nivel de línea, la mitad que el B. En el propio Voynich B, unir
  los espacios dudosos lo baja de +0,11 a +0,07: una parte puede venir de ahí.

**Límite.** Dice dónde está el efecto, no quién lo produce. Las dos causas añadidas se han probado por separado y después de ver los datos; juntas podrían
explicar mucho más. Pegar partículas es una imitación tosca de cómo escriben otras lenguas. Los textos reales están cortados en líneas como las del Voynich, no como en sus
manuscritos. Del foro solo se ha podido leer la parte abierta.

## Pruebas 104 a 108: un texto sin mensaje más completo, los pliegos y las estrellas (2026-12-22)

### Centésima cuarta prueba: letras de contacto y espacios de más, juntos, ¿juntan largas con largas? (predicción registrada)

Script: [analisis/prueba_dos_causas.py](analisis/prueba_dos_causas.py), con el generador de [analisis/escriba_completo.py](analisis/escriba_completo.py). Semilla
20261304. Datos: `resultados/prueba_dos_causas_prediccion.json`, `prueba_dos_causas_calibracion.csv`, `prueba_dos_causas.csv` y
`prueba_dos_causas_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: la 103 dejó dos explicaciones sencillas para que las palabras largas vayan con largas: que las letras que se tocan se elijan, y que haya
  espacios de más. Por separado no bastaban. ¿Y juntas?
- *Método*: se añaden al escriba sin mensaje de la 78 dos mandos. *Contacto*: piensa seis palabras y prefiere la que empieza como suele empezar en el
  Voynich B tras esa última letra. *Espacios*: parte en dos algunas palabras. Se ajustan solo con las letras de contacto y el largo medio de
  palabra del B, sin mirar las longitudes vecinas, y se comprueba con seis textos nuevos (24 ejecuciones de 10.000 palabras por sistema).
- *Regla*: explica el rasgo si el B cae en su intervalo de predicción del 95 %, en los niveles de página y de línea, sin perder más de uno de los 19
  rasgos de la 78.
- *Control positivo*: el mismo escriba con un gesto puesto a propósito, preferir palabras de largo parecido a la anterior («inercia»). Tiene que alcanzar al B.
- *Lo ya visto*: los valores del B (prueba 103). En un piloto, la rejilla de ajuste daba como mucho +0,07 y +0,05.
- *Predicción*: juntas dan más que por separado; juntas dan menos de la mitad del B en el nivel de línea; y tampoco basta el punto de la rejilla que más da.
- *Qué la refutaría*: que el B cayera en el intervalo de «las dos».
- *Sello*: commit local `cc8cb22`, antes de comprobar.

**Resultado.**

| Sistema | Página | Línea | Letras de contacto (bits) | Largo medio | Rasgos (de 19) | ¿Alcanza al B? |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| **Voynich B** | **+0,14** | **+0,11** | **0,26** | **5,07** | – | – |
| Sin causas | 0,00 | 0,00 | 0,15 | 5,36 | 14,1 | No |
| Solo contacto | +0,01 | 0,00 | 0,27 | 5,36 | 14,2 | No |
| Solo espacios (3 %) | +0,03 | +0,02 | 0,16 | 5,15 | 15,0 | No |
| **Las dos** | **+0,03** | **+0,03** | **0,29** | **5,15** | **14,6** | **No** |
| El punto que más da (contacto doble, 12 % de espacios) | +0,06 | +0,04 | 0,53 | 4,65 | 13,7 | No |
| Control: inercia | +0,17 | +0,12 | 0,15 | 5,38 | 13,4 | Sí |

**No bastan ni juntas.** Se cumplen las tres predicciones. Ajustadas al Voynich, las dos causas dan una cuarta parte de su efecto en el nivel de línea.
Forzadas al máximo dan dos quintas partes, y entonces el texto ya no se parece: el doble de letras de contacto y palabras demasiado cortas. Casi
todo lo que aportan viene de los espacios; elegir la letra de contacto, por sí sola, no junta largas con largas.

**Sí basta con un gesto dirigido al largo.** Si el escriba prefiere palabras de largo parecido a la que acaba de escribir, alcanza al B. Eso muestra que un texto sin
mensaje puede tener el rasgo, así que por sí solo **no distingue una lengua de un texto sin significado**. Queda sin saber por qué alguien escribiría así.

**Límite.** Vale para estas dos causas tal como están puestas. El control se reconoce a sí mismo el 89 % de las veces, algo por debajo del 95 %. La inercia es un
gesto hecho a medida: demuestra que se puede, no que ocurriera.


### Centésima quinta prueba: ¿puede un escriba sin mensaje imitar todos los rasgos a la vez? (predicción registrada)

Script: [analisis/prueba_generador_afinado.py](analisis/prueba_generador_afinado.py), con el generador de
[analisis/escriba_completo.py](analisis/escriba_completo.py). Semilla 20261305. Datos: `resultados/prueba_generador_afinado_prediccion.json`,
`prueba_generador_afinado_calibracion.csv`, `prueba_generador_afinado.csv`, `prueba_generador_afinado_rasgos.csv` y
`prueba_generador_afinado_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: el escriba de la 78 falla en el largo de las palabras, la variedad de letras y el parecido entre palabras cercanas. ¿Se arregla afinando todos sus
  mandos a la vez?
- *Método*: 14 mandos (contacto, espacios, seguir, elegir y añadir al principio de línea, inercia, copia, retoque…) se buscan con cuatro textos para meter
  **24 rasgos** en las bandas del Voynich: los 19 de la 78 y cinco de las pruebas 97, 102 y 103. Se prueban 300 ajustes al azar y 210 cercanos a los mejores.
- *El examen de verdad son ocho rasgos reservados* que la búsqueda no mira. Con tantos mandos se puede acertar por fuerza lo que se está mirando.
- *Referencia*: 40 muestras de páginas del propio Voynich B. El corte es lo que supera el 95 % de ellas: 22 de los 24 y 7 de los 8.
- *Regla*: solo si llega a los dos cortes con textos nuevos se dirá que imita al Voynich en todo lo medido aquí.
- *Lo ya visto*: en los textos de ajuste, el elegido mete 20,9 de los 24. Los ocho reservados no se habían mirado en él.
- *Predicción*: gana al menos dos rasgos al de la 78; no llega al corte de los 24; no llega al de los reservados.
- *Qué la refutaría*: que llegara a cualquiera de los dos cortes.
- *Sello*: commit local `3c54956`, antes de comprobar.

**Resultado** (24 ejecuciones con seis textos nuevos).

| Sistema | De los 24 que se afinan | De los 8 reservados |
|:--|:--:|:--:|
| Corte | 22 | 7 |
| Muestras del Voynich B | 23,6 | 7,9 |
| **Escriba afinado** | **21,5** | **3,8** |
| Escriba de la 78 | 17,0 | 3,5 |

**Afinar arregla lo que se mira y casi nada de lo que no se mira.** Se cumplen las tres predicciones. El afinado gana 4,5 rasgos en los 24 y se queda a medio rasgo del corte; una de sus
24 ejecuciones los acierta todos. Pero en los reservados está como antes de afinar. Es la señal de que se ajusta a la lista, no de que se parezca más al Voynich.

| Rasgo que falla | Banda del Voynich | Afinado | Escriba de la 78 | Aciertos del afinado |
|:--|:--:|:--:|:--:|:--:|
| Palabras que salen una sola vez (% del vocabulario), reservado | de 66,4 a 70,6 | 47,9 | 55,8 | 0 de 24 |
| Variación del largo de las palabras (letras), reservado | de 1,71 a 1,81 | 1,65 | 1,62 | 3 de 24 |
| Penúltima letra con la segunda de la siguiente (bits), reservado | de 0,027 a 0,069 | 0,019 | 0,027 | 4 de 24 |
| Variedad de letras sabiendo las dos anteriores (bits), reservado | de 1,30 a 1,45 | 1,49 | 1,45 | 5 de 24 |
| Variedad de letras sabiendo la anterior (bits) | de 1,91 a 2,17 | 2,24 | 2,18 | 4 de 24 |
| Inicial de línea con la primera de dentro (bits) | de 0,057 a 0,126 | 0,041 | 0,092 | 6 de 24 |

**El fallo más grande es el de las palabras únicas.** Dos de cada tres palabras distintas del Voynich salen una sola vez; en el generador, menos de la mitad, y afinar lo empeora. Copiar
de lo ya escrito, que es lo que da a este escriba casi todo su parecido, repite demasiado las palabras raras.

Lo que sí mejora con textos nuevos: el largo de las palabras (5,04), el parecido entre palabras cercanas, el principio de línea y las longitudes vecinas. Quitar un gesto cuesta entre 0,7 y 2,0
rasgos; el que más, la inercia.

**Límite.** Vale para este generador y esta búsqueda; otro mecanismo podría hacerlo mejor. Que falle **no prueba que el Voynich tenga mensaje**. Las bandas se hacen en parte con las
mismas 40 muestras del Voynich, así que su 7,9 sale alto por construcción. Los rasgos reservados quedan ya vistos: otra prueba necesitará otros.

### Centésima sexta prueba: ¿usa el herbario A unas pocas costumbres de escritura que se repiten? (predicción registrada)

Script: [analisis/prueba_pocas_costumbres.py](analisis/prueba_pocas_costumbres.py), con los libros de
[analisis/pliegos_fabricados.py](analisis/pliegos_fabricados.py). Semilla 20261306. Datos: `resultados/pliegos_fabricados_libros.csv`,
`prueba_pocas_costumbres_prediccion.json`, `prueba_pocas_costumbres_calibracion.csv` y `prueba_pocas_costumbres.csv`.

**Antes de mirar.**
- *Pregunta*: la 90 no pudo decidir si los 23 pliegos del herbario A usan unas pocas costumbres que se repiten. ¿Se puede con una medida mejor?
- *Medida*: a los rasgos de la 90 se añaden otros pensados para ver montones: si el centro de un montón predice hojas que no ha visto y si varias nubes explican los
  pliegos mejor que una. Un clasificador aprende con 3.600 libros fabricados y 960 de textos reales, y da una nota.
- *Regla*: cortes con un 5 % de error a cada lado, examinados con libros nuevos y con lenguas que no ha visto. Entre los dos cortes, «sin decidir». Un sí necesita
  además otra transliteración.
- *Lo que ya decía la calibración*: la medida nueva **no es más potente**. Reconoce las pocas costumbres en el 63 % de los libros fabricados y el
  73 % de los reales; la de la 90, con los mismos libros, en el 64 % y el 69 %. Con 92 pliegos, cuatro veces más, el sí apenas mejoraría
  (73 % de los fabricados); el no, mucho (del 20-42 % al 58-96 %).
- *Lo ya visto*: el resultado de la 90, casi en el corte. Aquí, del Voynich solo se miró la fuerza de la unidad de pliego.
- *Predicción*: no sale un sí.
- *Sello*: commit local `2c9b281`, antes de comprobar.

**Resultado.**

| Versión del texto | Nota | Dice |
|:--|:--:|:--:|
| **ZL (EVA), la principal** | **0,46** | **Sin decidir** |
| ZL sin el primer signo de cada palabra | 0,28 | Sin decidir |
| Takahashi (EVA) | 0,43 | Sin decidir |
| Claston (v101) | 0,56 | Sí, por muy poco |

Cortes: sí desde 0,55; no hasta 0,09.

**Sigue sin decidirse.** Se cumple la predicción, pero dice poco. Dos medidas distintas llegan al mismo tope, así que **el límite parece estar en los datos**, no en la
medida: 23 pliegos, y diferencias de forma pequeñas entre ellos. La nota queda en la zona donde caen tanto libros con pocas costumbres como sin ellas.

**Límite.** Los aciertos dependen de cómo se fabrican los libros: con más parte propia en cada pliego bajarían. Con 92 pliegos solo se ha
probado con libros fabricados. No conviene repetir esta pregunta sin datos de otro tipo, como la tinta o el pergamino.

### Centésima séptima prueba: ¿se parecen unos pliegos a otros siguiendo algún orden? (predicción registrada)

Script: [analisis/prueba_orden_pliegos.py](analisis/prueba_orden_pliegos.py), con los mismos libros que la 106. Semilla 20261307. Datos:
`resultados/prueba_orden_pliegos_prediccion.json`, `prueba_orden_pliegos_calibracion.csv`, `prueba_orden_pliegos.csv` y
`prueba_orden_pliegos_seriacion.csv`.

**Antes de mirar.**
- *Pregunta*: si la costumbre de escribir cambió poco a poco, los pliegos forman una cadena. ¿Se ve, aunque el orden no sea el de hoy?
- *Control: ¿se recupera un orden conocido?* En libros de textos reales donde una obra se va convirtiendo en otra, el orden recuperado se parece al verdadero
  (correlación media 0,78; al azar, 0,17). Si es una sola obra copiada seguida, solo 0,39.
- *Pero saber si ese orden existe es otra cosa.* El clasificador reconoce una cadena solo el 15-17 % de las veces. Hay una razón: unos pliegos repartidos al azar
  entre dos costumbres y otros escritos mientras se pasaba de una a otra dejan los mismos parecidos.
- *De A hacia B*: según una idea conocida, la escritura fue del tipo A al tipo B. Entonces las diferencias entre estos pliegos irían en la dirección que
  separa el herbario A del B. Se compara con 300 libros con diferencias en direcciones al azar. Si hasta un 40 % de las palabras fueran cambiando a las de
  B se vería el 59 % de las veces; con un 20 %, el 18 %.
- *Regla*: si la cadena no sale, no se dirá que no hay orden, porque la prueba falla la mayoría de las veces.
- *Predicción*: no sale un sí a la cadena, ni la dirección de A hacia B destaca.
- *Sello*: commit local `59630d4`, antes de comprobar.

**Resultado.**

| Pregunta | Valor | Corte | Dice |
|:--|:--:|:--:|:--:|
| ¿Forman una cadena? (nota) | 0,47 | sí desde 0,62; no hasta 0,24 | Sin decidir |
| Lo mismo, en otras tres versiones del texto | de 0,45 a 0,52 | los mismos | Sin decidir |
| ¿Van sus diferencias de A hacia B? (parte de la variación) | 3,9 % | 6,9 % | No (p = 0,17) |
| ¿Se parece el orden recuperado al de hoy? (correlación) | 0,32 | – | No (p = 0,13) |

**No se puede saber solo con el texto.** Se cumplen las dos predicciones. El método ordenaría bien los pliegos si supiéramos que hay un orden, pero no puede
demostrar que lo haya. Por eso no se propone ningún orden de escritura: el que sale está guardado en `prueba_orden_pliegos_seriacion.csv` solo para poder
compararlo con pistas ajenas al texto, como la tinta o las manchas.

**Tampoco se ve que el herbario A vaya acercándose al B**, aunque un cambio pequeño se escaparía casi siempre.

**Límite.** Solo 23 pliegos de una mano y una sección. La dirección de A hacia B se mide con parejas de signos; un cambio de vocabulario sin cambio de
forma no se vería.

### Centésima octava prueba: los finales de las estrellas, ¿son la fórmula de una lista de entradas? (predicción registrada)

Script: [analisis/prueba_cierre_estrellas.py](analisis/prueba_cierre_estrellas.py) y, añadido después,
[analisis/prueba_cierre_estrellas_adicional.py](analisis/prueba_cierre_estrellas_adicional.py). Semilla 20261308. Datos:
`resultados/prueba_cierre_estrellas_prediccion.json`, `prueba_cierre_estrellas_calibracion.csv`, `prueba_cierre_estrellas.csv`,
`prueba_cierre_estrellas_resumen.csv` y `prueba_cierre_estrellas_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la 81 vio que en las estrellas la última línea de cada párrafo acaba más en «y» y menos en «m» que las demás. ¿Es una fórmula de cierre, o es que
  esas líneas no llegan al margen?
- *Medida*: la última palabra de los 236 cierres cortos (menos del 85 % del ancho normal) se compara con palabras de en medio de línea que están en el
  mismo sitio de la misma página: último signo, primer signo y largo. También, si se parecen más a las etiquetas del libro, y si la «m» final va con el ancho.
- *Potencia*: una fórmula en uno de cada cinco cierres se vería el 80 % de las veces; sin fórmula, salta el 3-6 %.
- *Predicción*: no hay fórmula; la «m» va con el ancho; no se parecen más a las etiquetas.
- *Qué la refutaría*: que alguna de las tres medidas diera p < 0,0167.
- *Sello*: commit local `3bba887`, antes de comprobar.

**Resultado. Las tres predicciones fallan.**

| Última palabra de los párrafos | Estrellas | Resto del B | Currier A |
|:--|:--:|:--:|:--:|
| Cierres cortos comparados | 236 | 152 | 183 |
| Último signo distinto al de en medio (p) | 0,0001 | 0,0001 | 0,0001 |
| Primer signo distinto (p) | 0,0001 | 0,0012 | 0,0001 |
| Largo distinto (p) | 0,0001 | 0,10 | 0,0001 |
| Más parecida a las etiquetas (p) | 0,0002 | 0,0012 | 0,0002 |
| «m» final más frecuente si la línea llega al margen (p) | 0,08 | 0,01 | 0,19 |

La predicción era solo para las estrellas; las otras dos columnas son descriptivas.

**La palabra que cierra un párrafo es distinta, pero en todo el libro.** No es cosa de las estrellas, así que **no sirve como prueba de que esa sección sea una lista
de entradas**. El margen no lo explica: la diferencia está también en las líneas que acaban lejos de él.

**La «y» de la prueba 81 sí queda explicada.** En los cierres más cortos (menos del 60 % del ancho) acaban en «y» el 40,2 % de las palabras, igual que en medio de la
línea (39,7 %). Lo raro son los finales de las líneas que siguen, donde baja al 31,2 %. La «m» no se explica así: es el 8,7 % en esos cierres y el 0,5 % en medio.

*Añadido tras ver los datos* (cierres cortos de las estrellas; en las otras dos partes va en el mismo sentido):
- La palabra de cierre es **más rara y más larga**: el 22 % no aparece en ningún otro sitio del libro (en medio, el 9 %) y mide 5,7 letras (en medio, 5,2).
- Empieza mucho menos por «q»: 8 % frente a 20 %.
- El parecido con las etiquetas no viene de que sean palabras raras: se mantiene al comparar con palabras igual de frecuentes. Pero tampoco es propio de los cierres:
  los finales de las líneas que siguen se parecen aún más a las etiquetas.

**Límite.** No se ha medido si en un texto real la última palabra de los párrafos también es más larga y más rara; sin eso no se puede decir si apunta a una lengua. Solo 36
cierres de las estrellas llegan al margen, pocos para la pregunta de la «m».

## Pruebas 109 a 113: finales de párrafo, palabras raras, verso y tinta (2026-12-22)

### Centésima novena prueba: en textos reales, ¿la última palabra del párrafo también es más rara y más larga? (predicción registrada)

Script: [analisis/prueba_cierre_lenguas.py](analisis/prueba_cierre_lenguas.py) y, añadido después,
[analisis/prueba_cierre_lenguas_adicional.py](analisis/prueba_cierre_lenguas_adicional.py). Semilla 20261309. Datos: `resultados/prueba_cierre_lenguas_prediccion.json`,
`prueba_cierre_lenguas_calibracion.csv`, `prueba_cierre_lenguas.csv`, `prueba_cierre_lenguas_resumen.csv` y `prueba_cierre_lenguas_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la 108 vio que la palabra que cierra el párrafo es más rara y más larga que las de en medio de línea. ¿Pasa eso en una lengua? ¿Y en un texto sin mensaje?
- *Medida*: la de la 108, en catorce textos reales que conservan sus párrafos, cortados en líneas como las del Voynich, y en los escribas sin mensaje de las pruebas 78 y 105. Rara: parte de
  palabras que salen una sola vez en la muestra. Larga: letras. Se compara con palabras de en medio de línea, del mismo sitio y página; cuenta p < 0,01.
- *Controles*: con el último lugar ocupado por una palabra cualquiera, saltan del 0 al 4 % de las veces. Con dos de cada diez cierres cambiados por palabras únicas, «rara» se ve del 85 al 100 % en
  los doce textos con 80 cierres o más. Ackermann (31 cierres) y Curial (24) se dan, pero no cuentan.
- *Lo ya visto*: los valores del Voynich (prueba 108). No se había mirado ningún final de párrafo en los textos reales ni en los escribas.
- *Predicción*: más rara en al menos nueve de los doce; más larga en al menos nueve; ningún escriba sin mensaje con las dos cosas; el Voynich B, dentro de los doce textos en ambas.
- *Sello*: commit local `dc182ac`, antes de comprobar.

**Resultado. Se cumplen dos predicciones y fallan dos, las dos por muy poco.**

| Última palabra del párrafo | Únicas en el cierre | Únicas en medio | Veces más raras | Letras en el cierre | Letras en medio |
|:--|:--:|:--:|:--:|:--:|:--:|
| **Voynich B** | 25 % | 10 % | 2,60 | 5,6 | 5,2 |
| **Voynich A** | 35 % | 15 % | 2,32 | 5,6 | 4,9 |
| Doce textos reales (de menor a mayor) | 11 a 55 % | 6 a 33 % | 1,28 a 2,60 | 4,3 a 8,4 | 4,0 a 6,1 |
| Escriba de la 78, sin mensaje | 9 % | 12 % | 0,79 | 5,0 | 5,2 |
| Escriba de la 105, sin mensaje | 11 % | 9 % | 1,24 | 5,0 | 4,9 |

- **Más larga: en los doce textos reales** (predicción cumplida). **Más rara: en ocho de doce** (falla: se pedían nueve). En los otros cuatro (Muntaner, los dos hebreos y el árabe) va en el mismo
  sentido, con p de 0,017 a 0,086.
- **Los dos escribas sin mensaje no hacen ninguna de las dos cosas** (predicción cumplida).
- El Voynich B cae dentro de los textos reales en el largo, y en la rareza se sale por milésimas (2,603 frente a 2,599 en Descartes): la predicción falla.

**El Voynich trata el final del párrafo como una lengua, y los generadores probados no.** En una lengua se entiende: las frases no suelen acabar en «de» o «que». Es un indicio, no una prueba: no
demuestra que haya mensaje, porque quien escribe sin sentido también puede cuidar cómo acaba un párrafo, y los escribas probados no tienen ningún gesto para eso.

*Añadido tras ver los datos*:
- En el Voynich **la rareza no es solo del final de párrafo**: al final de cualquier línea también hay más únicas (20 % en el B, 28 % en el A; en medio, 8 y 14 %). En los textos reales no pasa,
  pero sus líneas son artificiales. Lo que sí es propio del final de párrafo es el largo: al final de las líneas que siguen, las palabras del B son más cortas que en medio (4,5 letras frente a 5,0).
- En el B la palabra de cierre es más larga *porque* es más rara: comparada con palabras igual de frecuentes, la diferencia desaparece (5,59 y 5,52; p 0,23). En nueve de los doce textos
  reales, y en el A, sigue siendo más larga también así.
- En el Voynich B, la penúltima apenas cambia y la antepenúltima nada: es cosa de la última palabra.

**Límite.** Cinco de los catorce textos son posteriores a 1600, y en los medievales los párrafos los han puesto a menudo los editores. Que un gesto al cerrar párrafo baste para
imitar esto en un texto sin mensaje no se ha probado.

### Centésima décima prueba: ¿hay un escriba sin mensaje que dé tantas palabras de un solo uso como el Voynich? (predicción registrada)

Script: [analisis/prueba_vocabulario_inventado.py](analisis/prueba_vocabulario_inventado.py), con el generador de [analisis/escriba_habito.py](analisis/escriba_habito.py). Semilla
20261310. Datos: `resultados/prueba_vocabulario_inventado_prediccion.json`, `prueba_vocabulario_inventado_calibracion.csv`, `prueba_vocabulario_inventado.csv`,
`prueba_vocabulario_inventado_rasgos.csv` y `prueba_vocabulario_inventado_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: en 10.000 palabras del Voynich, unas dos de cada tres palabras distintas salen una sola vez; el escriba afinado de la 105 se queda en el 48 %. ¿Es un fallo de ese escriba o de cualquiera sin
  mensaje?
- *Lo ya visto*: la prueba 5 encontró el problema de fondo: al inventar más palabras suben las únicas, pero las palabras cercanas dejan de parecerse. También se conocían los 32 rasgos de la 105.
- *Mecanismo*: dos gestos nuevos. **Hábito**: al copiar, el escriba prefiere las palabras que ya le son familiares, así que las raras se quedan en un uso. **Mitades**: a veces junta el principio de
  una palabra con el final de otra que tiene a la vista.
- *Ajuste*: 500 configuraciones con los cuatro textos de calibrar, y vecinas de las mejores. Hubo dos ensayos previos con esos textos: en el primero la búsqueda no daba peso al vocabulario y no usaba
  los gestos nuevos; por eso en la definitiva las únicas y el parecido entre cercanas pesan el triple.
- *Examen*: los 32 rasgos y **ocho reservados nuevos**, medidos en el Voynich para fijar sus bandas, pero en ningún escriba. Corte: el 5 % más bajo de 40 muestras del propio Voynich.
- *Predicción*: da a la vez las únicas y el parecido entre cercanas; no llega al corte en los 32 rasgos; tampoco en los ocho reservados.
- *Sello*: commit local `1a94b87`, antes de comprobar con seis textos nuevos.

**Resultado. Se cumplen las tres predicciones.**

| Sistema | Únicas | Parecido entre cercanas | Rasgos dentro, de 32 | Reservados dentro, de 8 |
|:--|:--:|:--:|:--:|:--:|
| **Escriba nuevo** | **67,1 %** | **1,34** | 25,2 | 4,2 |
| Escriba de la 105 | 47,6 % | 1,33 | 24,5 | 2,2 |
| Nuevo, sin hábito | 70,3 % | 1,46 | 24,4 | 2,0 |
| Nuevo, sin mitades | 56,9 % | 1,39 | 23,8 | 3,1 |
| Banda del Voynich, o media de 40 muestras suyas | 66,4 a 70,6 % | 1,27 a 1,45 | 31,4 (corte, 30) | 7,8 (corte, 7) |

**Tantas palabras únicas no son señal de un mensaje.** Un escriba que copia lo que le es familiar, lo retoca y junta mitades da las mismas, sin perder el parecido entre palabras cercanas. Es lo que ningún
generador anterior había conseguido.

**Pero sigue sin imitar al Voynich.** Gana poco en el conjunto y falla en la mitad de los rasgos reservados. En las 24 ejecuciones se le escapan tres: tiene demasiadas palabras de dos usos (15,9 %; banda, 9,1 a
13,8), las únicas no se juntan lo bastante al final de línea (1,18 veces; banda, 1,52 a 2,14) y son poco más largas que las comunes (1,0 letras; banda, 1,4 a 1,8). También le salen demasiadas palabras
distintas.

**Límite.** Es un ajuste hecho para conseguir ese rasgo: demuestra que se puede, no que se hiciera así. Los fallos son de este generador, no de todo texto sin mensaje.

### Centésima undécima prueba: ¿dónde están las palabras de un solo uso y a cuáles se parecen? (predicción registrada)

Script: [analisis/prueba_palabras_unicas.py](analisis/prueba_palabras_unicas.py) y, añadido después, [analisis/prueba_palabras_unicas_adicional.py](analisis/prueba_palabras_unicas_adicional.py).
Semilla 20261311. Datos: `resultados/prueba_palabras_unicas_prediccion.json`, `prueba_palabras_unicas_referencia.csv`, `prueba_palabras_unicas.csv`,
`prueba_palabras_unicas_lista.csv` (la clase de cada palabra única del B) y `prueba_palabras_unicas_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: las palabras que salen una sola vez, ¿son vocabulario propio o variantes de palabras comunes?
- *Medida*: cada única es **retoque** si está a una letra de una palabra común (10 usos o más en unas 23.000 palabras), **pegada** si son dos palabras comunes juntas, o **propia**. Como con pocas letras todo se
  parece, se resta lo que dan palabras falsas del mismo largo hechas con los tríos de letras del mismo vocabulario: eso es el **exceso**. Se mira también si la única tiene cerca, en su
  página, una palabra parecida, y en qué sitio de la línea está.
- *Comparación*: 26 textos reales y los escribas sin mensaje de la 78, la 105 y la 110, medidos al calibrar. Con las palabras barajadas, la cercanía vuelve a 1 (salta 1 de 29 textos).
- *Lo ya visto*: en la 108 y la 110, que las únicas abundan al final de línea y que del 36 al 48 % están a una letra de otra con cinco usos. En los textos reales la cercanía también pasa de lo
  esperado, porque el tema se repite.
- *Predicción*: el exceso del Voynich B pasa del de todos los textos reales; la cercanía es real, pero no mayor que en ellos; también las propias abundan al final de línea (1,3 veces o más).
- *Sello*: commit local `fdb9a2e`, antes de medir el Voynich.

**Resultado. Se cumplen las tres predicciones.**

| Texto | Retoque | Pegada | Propia | Exceso sobre palabras falsas | Cercanía |
|:--|:--:|:--:|:--:|:--:|:--:|
| **Voynich B** | 33 % | 14 % | 52 % | **12,5 puntos** | 1,31 veces |
| **Voynich A** | 31 % | 12 % | 57 % | **13,3 puntos** | 1,65 veces |
| 26 textos reales | 3 a 23 % | 0 a 5 % | 75 a 96 % | −5,3 a 4,0 puntos | 1,18 a 2,35 veces |
| Tres escribas sin mensaje | 36 a 45 % | 2 a 4 % | 50 a 62 % | 7,9 a 10,6 puntos | 1,28 a 2,03 veces |

**Casi la mitad de las palabras únicas del Voynich son variantes de palabras comunes**: una letra cambiada o dos palabras juntas. En los textos reales lo es, como mucho, una de cada cuatro, y casi nada más de
lo que daría el azar. En esto el Voynich se parece a los escribas que copian y retocan.

**La cercanía no distingue nada**: en un texto real, las palabras parecidas también se juntan.

**Las únicas abundan en los dos extremos de la línea**, también las propias: en el B, 16 de cada 100 palabras al principio y 13 al final, frente a 5 en medio.

*Añadido tras ver los datos*:
- **No hace falta copiar para que pase.** La tabla de cifrado de Naibbe, sola, sin copiar nada, ya da un exceso de 6,5 puntos (5,0 con palabras falsas más fieles, de cuatro letras seguidas). Así que esto no
  distingue un texto sin mensaje de uno cifrado con una tabla. Sí lo aleja de una lengua escrita tal cual.
- Con esas palabras falsas más fieles el exceso del Voynich no baja (13,0 en el B y 14,2 en el A).
- **Las pegadas son cosa del Voynich**: 14 % en el B y 12 % en el A; en los textos reales y en los escribas, menos del 5 %. Casi ninguna parece un espacio olvidado: sus dos trozos salen seguidos en otro
  sitio el 26 % de las veces, y emparejados al azar, el 22 % (p 0,008; en el A, p 0,14).

**Límite.** «Una letra» depende de la transliteración: en EVA algunos signos del manuscrito son dos letras. La muestra del A es la mitad que las demás, así que su columna no se compara igual de bien.

### Centésima duodécima prueba: ¿junta el verso palabras de largo parecido más que la prosa? (predicción registrada)

Script: [analisis/prueba_largos_verso.py](analisis/prueba_largos_verso.py). Semilla 20261312. Datos: `resultados/prueba_largos_verso_prediccion.json`,
`prueba_largos_verso_calibracion.csv` y `prueba_largos_verso.csv`.

**Antes de mirar.**
- *Pregunta*: en el Voynich una palabra larga atrae a otra larga justo al lado (103), y en 26 textos reales no; pero todos se habían cortado en líneas artificiales. ¿Pasa en el verso, que
  tiene un número fijo de sílabas, o en las líneas de verdad de los manuscritos?
- *Medida*: la de la 103 (relación entre los largos de palabras vecinas, quitado lo que se debe a la línea), en siete textos en verso con sus versos, los mismos cortados como el Voynich, el latín
  con abreviaturas de los manuscritos de CREMMA y doce textos en prosa. Un texto alcanza al Voynich B si llega a la mitad de su valor con p < 0,01.
- *Control*: con las palabras barajadas, salta 1 de 80 veces. Al acercar a propósito palabras de largo parecido (relación de unos 0,055, la mitad que en el Voynich B), se ve en 74 de 80; los fallos vienen
  de los textos cortos, sobre todo del chagatai (718 parejas).
- *Lo ya visto*: Voynich B, 0,110; los 26 textos cortados artificialmente, como mucho 0,034.
- *Predicción*: ningún verso alcanza al Voynich B; tampoco los manuscritos; y en cinco de los siete, los versos reales no añaden 0,03 a los mismos versos cortados de otra manera.
- *Sello*: commit local `ec32d0c`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Texto | Con sus líneas | Cortado como el Voynich |
|:--|:--:|:--:|
| **Voynich B** | **0,110** | |
| **Voynich A** | **0,063** | |
| Chagatai, gacelas de Atayi (718 parejas) | 0,049 | 0,050 |
| Turco anatolio en verso | 0,005 | −0,001 |
| Persa, Hafez | −0,029 | −0,003 |
| Alemán medio, Nibelungos | −0,049 | −0,062 |
| Occitano, Peire Raimon | −0,060 | −0,065 |
| Italiano, Dante | −0,105 | −0,101 |
| Occitano, trovadores | −0,120 | −0,093 |
| Latín de los manuscritos de CREMMA | −0,042 | |
| Doce textos en prosa | | de −0,172 a 0,034 |

**El verso no se parece al Voynich en esto.** En casi todos los textos pasa lo contrario: junto a una palabra larga suele ir una corta, como un artículo o una preposición. Las líneas de verdad casi
no cambian nada. El único valor alto, el del chagatai, sale de muy pocas parejas (p 0,034) y no permite decidir.

Con esto, el rasgo sigue sin aparecer en ningún texto real medido, mientras que un escriba sin mensaje lo alcanza si prefiere largos parecidos (prueba 104).

**Límite.** No se han medido listas, recetas ni tablas, que podrían tener menos artículos y preposiciones. Los manuscritos son de una sola lengua y una colección.

### Centésima decimotercera prueba: ¿va con la tinta el orden de los pliegos recuperado en la 107? (predicción registrada)

Script: [analisis/prueba_orden_tinta.py](analisis/prueba_orden_tinta.py) y, añadido después, [analisis/prueba_orden_tinta_adicional.py](analisis/prueba_orden_tinta_adicional.py).
Semilla 20261313. Datos: `resultados/prueba_orden_tinta_prediccion.json`, `prueba_orden_tinta_calibracion.csv`, `prueba_orden_tinta.csv`, `prueba_orden_tinta_adicional.csv` y
`prueba_orden_tinta_pliegos.csv`.

**Antes de mirar.**
- *Pregunta*: la 107 ordenó los pliegos del herbario A solo por la forma de las palabras, y no podía demostrar que ese orden significara algo. Si es el de escritura y la tinta fue cambiando, la tinta irá
  con él.
- *Medida*: tinta de la prueba 91 (claridad y dos ejes de color), media de cada pliego, quitado lo que explica el pergamino. Hay fotos de 21 de los 23 pliegos. Dos cuentas: **tendencia** (parte
  del puesto que explican los tres tonos juntos) y **cadena** (parecido entre pliegos seguidos).
- *Regla*: sí, si alguna da p < 0,025 repartiendo los pliegos al azar y además p ≤ 0,10 repartiéndolos solo dentro de su cuadernillo.
- *Potencia*: si una quinta parte de la tinta siguiera el orden, cambiando siempre en el mismo sentido, se vería el 84 % de las veces (el 23 % si fuera y volviera); sin
  relación, salta el 4-6 %.
- *Lo ya visto*: en la 91, la tinta y los signos de los pliegos iban algo juntos sin llegar al corte (p 0,0535). Son los mismos datos, así que esto no es una confirmación independiente de aquello.
- *Predicción*: el orden recuperado no va con la tinta.
- *Sello*: commit local `28e1914`, antes de comprobar.

**Resultado. La predicción falla: la tinta sí va con el orden recuperado.**

| Comparación | Tendencia | Al azar | p | p dentro del cuadernillo |
|:--|:--:|:--:|:--:|:--:|
| **Orden recuperado y tinta** | **59 %** | 15 % | **0,0015** | **0,013** |
| Orden recuperado y solo la claridad | 2 % | 5 % | 0,56 | 0,47 |
| Orden recuperado y color del pergamino | 3 % | 10 % | 0,76 | 0,58 |
| Orden de hoy y tinta | 16 % | 15 % | 0,38 | 0,64 |

La otra cuenta, la cadena, no da nada (p 0,57): los pliegos seguidos no tienen tintas más parecidas. Hay un cambio general de un extremo al otro, no un paso de pliego a pliego.

**Es la primera pista ajena al texto que acompaña a ese orden.** El orden sale solo de las palabras, y la tinta, solo de las fotos.

*Añadido tras ver los datos*:
- **No es que la tinta se aclare.** Ningún tono por separado va con el orden; va la combinación, es decir, el matiz de la tinta a igual claridad.
- **Aguanta casi todo lo que se le quita**: cualquier cuadernillo (p de 0,001 a 0,011), cualquier pliego (p máxima 0,004) y el grupo aparte de la prueba 90 (p 0,022).
- **Se repite en las dos mitades de los datos**: con una sola hoja de cada pliego (p 0,021 y 0,010). El matiz aprendido en una hoja y medido en la otra también va con el orden (correlación 0,57;
  p 0,009).
- **No parece un efecto de los signos.** Unos signos podrían dejar más tinta que otros, y el orden sale de los signos. Descontando cuánto cambia la tinta con los signos entre las dos caras de una misma
  hoja, el resultado no baja (62-75 %).
- **Punto débil**: al descontar el sitio que cada pliego ocupa hoy, baja al 36 % (p 0,053; dentro del cuadernillo, 0,025).

**Límite.** Son 21 pliegos y una medida de tinta hecha sobre fotos. Que las dos cosas vayan juntas es compatible con un trabajo por etapas, en las que cambiaran a la vez la costumbre y la tinta, pero no
demuestra que ese sea el orden de escritura ni en qué sentido fue. Hace falta repetirlo con otra sección.

## Pruebas 114 a 123: ideas de otros autores, finales de párrafo, listas y trazo (2026-12-23)

Las cinco últimas (119 a 123) salen de ideas publicadas por otros autores que quedaban sin comprobar o a medias; se sellaron antes que las cinco primeras. El azar y los límites de cada una se fijaron al calibrar. Módulo
común: [analisis/tanda_diez.py](analisis/tanda_diez.py). Cuentas añadidas tras ver los datos: [analisis/prueba_tanda_114_adicional.py](analisis/prueba_tanda_114_adicional.py) (114 a 118, semilla 20261330) y
[analisis/prueba_tanda_119_adicional.py](analisis/prueba_tanda_119_adicional.py) (119 y 121 a 123, semilla 20261329).

### Centésima decimocuarta prueba: ¿basta un gesto al cerrar el párrafo para que un texto sin mensaje acabe como el Voynich? (predicción registrada)

Script: [analisis/prueba_gesto_cierre.py](analisis/prueba_gesto_cierre.py). Semilla 20261314. Datos: `resultados/prueba_gesto_cierre_prediccion.json`, `prueba_gesto_cierre_calibracion.csv`, `prueba_gesto_cierre.csv`,
`prueba_gesto_cierre_resumen.csv` y `prueba_gesto_cierre_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la última palabra del párrafo es más rara y más larga en el Voynich y en las lenguas, y los escribas sin mensaje no lo hacen (109). ¿Les basta un gesto?
- *Medida*: al escriba de la 110 se le da un gesto, que usa a veces en la última palabra: elegir una palabra larga, elegir una rara, retocar dos veces una, juntar dos palabras de las que tiene a la vista, o añadir una cola. Con
  cuatro textos se elige cada cuánto lo usa; se comprueba con doce nuevos.
- *Regla*: imita el cierre si acierta a la vez la rareza y el largo (95 % central de los remuestreos del Voynich B). Lo explica bien si además acierta cinco de seis rasgos reservados.
- *Lo ya visto*: los seis reservados se midieron en el Voynich para fijar sus límites, y en ningún escriba.
- *Predicción*: algún gesto lo imita; ninguno lo explica bien; sin gesto no llega a ninguno de los dos rasgos. *La refutaría* cualquiera de las tres al revés.
- *Sello*: commit local `b0d113a`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Última palabra frente a las de en medio | Rareza (puntos) | Largo (desviaciones) | Reservados acertados |
|:--|:--:|:--:|:--:|
| **Voynich B** | 15,5 | 0,26 | – |
| Límites | 11,5 a 19,6 | 0,16 a 0,35 | 5 de 6 |
| Sin gesto | 0,9 | −0,12 | 2 de 6 |
| **Juntar dos palabras, en uno de cada cinco cierres** | **13,2** | **0,34** | 4 de 6 |
| Añadir una cola, en uno de cada cinco | 13,9 | 0,11 | 3 de 6 |
| Retocar dos veces, en cuatro de cada cinco | 11,1 | −0,05 | 2 de 6 |
| Elegir una larga, en tres de cada diez | −3,8 | 0,22 | 2 de 6 |
| Elegir una rara, en seis de cada diez | −8,6 | 0,15 | 2 de 6 |

**Acabar los párrafos en palabras raras y largas ya no es, por sí solo, un indicio de lengua**: basta con juntar dos palabras de vez en cuando. Pero ese gesto no da todo el cierre: falla la primera letra y deja demasiadas palabras
parecidas a otras de su página.

*Añadido tras ver los datos*: en el Voynich B las palabras juntas sí abundan en los cierres (6,5 % frente a 1,7 % en medio; p 0,0004), pero no lo explican: quitándolas, la última palabra sigue siendo más larga (0,33 letras;
p 0,002) y las demás palabras únicas también abundan (18,7 % frente a 8,0 %). En el A no se ve que las juntas abunden (p 0,11).

**Límite.** Los gestos los hemos puesto nosotros para conseguir ese rasgo. Que se pueda hacer así no dice que se hiciera así.

### Centésima decimoquinta prueba: ¿conserva un texto real cifrado esos finales de párrafo? (predicción registrada)

Script: [analisis/prueba_cierre_cifrado.py](analisis/prueba_cierre_cifrado.py). Semilla 20261315. Datos: `resultados/prueba_cierre_cifrado_prediccion.json`, `prueba_cierre_cifrado_calibracion.csv`, `prueba_cierre_cifrado.csv`,
`prueba_cierre_cifrado_resumen.csv` y `prueba_cierre_cifrado_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: si el Voynich fuera un texto cifrado, el cifrado tendría que conservar esos finales. ¿Qué cifrados lo hacen?
- *Medida*: la de la 109, con nueve textos en alfabeto latino que conservan sus párrafos, cifrados de cuatro maneras y con cinco claves cada una.
- *Lo ya visto*: los nueve sin cifrar, en la 109. *Control*: con los finales cambiados por palabras de en medio, los rasgos saltan entre el 0 y el 7 % de las veces.
- *Predicción*: con una pieza por letra se conservan los dos rasgos; con tres piezas a elegir se conserva el largo, pero se pierde la rareza; con el Naibbe se pierden los dos.
- *Sello*: commit local `e9f9663`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de tres.**

| Cifrado | Textos que conservan la rareza | Textos que conservan el largo | Palabras únicas en medio de línea |
|:--|:--:|:--:|:--:|
| Sin cifrar | 9 de 9 | 9 de 9 | 12 % |
| Cada letra, siempre la misma pieza | 9 de 9 | 9 de 9 | 12 % |
| Cada letra, una de tres piezas | 9 de 9 | 9 de 9 | 55 % |
| Cada palabra, una palabra de un libro de claves | 9 de 9 | 0 de 9 | 12 % |
| Naibbe (no respeta las palabras) | 0 de 9 | 1 de 9 | 3 % |
| **Voynich B** (109) | **sí** | **sí** | **10 %** |

**Un cifrado conserva los finales si respeta las palabras.** El Naibbe, que las parte en trozos de una o dos letras, pierde la rareza en los nueve textos y el largo en ocho. Si el Voynich es un texto cifrado, esto apunta a que sus palabras son las del original,
y va en contra de un cifrado como el Naibbe tal como se publicó.

La que falla: con tres piezas por letra la rareza no se pierde. Pero deja más de la mitad de las palabras como únicas, y el Voynich tiene una de cada diez: ese cifrado tampoco sirve.

*Añadido tras ver los datos*: con los espacios movidos como en la receta del Naibbe, igual (rareza, 0 de 9; largo, 1 de 9).

**Límite.** Son finales de párrafo de textos en prosa, casi todos modernos en su puntuación. Un texto sin mensaje también puede imitar la rareza y el largo (114).

### Centésima decimosexta prueba: ¿qué trozos se juntan en las palabras «pegadas», y dónde? (predicción registrada)

Script: [analisis/prueba_piezas_pegadas.py](analisis/prueba_piezas_pegadas.py). Semilla 20261316. Datos: `resultados/prueba_piezas_pegadas_v2_prediccion.json` (y la primera, `prueba_piezas_pegadas_prediccion.json`),
`prueba_piezas_pegadas_calibracion.csv`, `prueba_piezas_pegadas.csv`, `prueba_piezas_pegadas_sitio.csv` y `prueba_piezas_pegadas_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: una de cada siete palabras únicas del Voynich son dos comunes juntas (111). ¿Siguen alguna regla?
- *Medida*: cuánto se repiten los mismos trozos, si cada uno va siempre delante o detrás, si los folios pares e impares prefieren los mismos, y en qué sitio de la línea y del párrafo están. Se comparan con palabras falsas que
  también se parten en dos comunes y con las demás palabras únicas del mismo largo.
- *Control*: si un tercio de ellas usara solo cinco primeras piezas, se vería siempre; sin regla, salta el 0-4 %.
- *Lo ya visto*: las únicas en general abundan en los extremos de la línea (111).
- *Predicción*: en el B hay regla de trozos; no tienen sitio propio; sus líneas no están más cargadas.
- *Sello*: commit local `805cf3d`. Al comprobar, el programa se paró sin dar resultados, porque el desplegable de las rosetas no tiene número de folio. Se corrigió solo eso y se selló otra vez, con la misma predicción: `a1d7b48`.

**Resultado. Fallan dos predicciones de tres.**

| Trozos | Voynich B | Palabras falsas | Voynich A | Palabras falsas |
|:--|:--:|:--:|:--:|:--:|
| Palabras pegadas | 424 | – | 240 | – |
| Las diez primeras piezas más usadas cubren | 27 % | 27 % | 35 % | 33 % |
| Las diez segundas más usadas cubren | 29 % | 34 % | 41 % | 44 % |
| Acuerdo entre folios pares e impares, primeras (p) | 0,20 (0,07) | – | 0,22 (0,05) | – |

**No hay regla: los trozos son los que saldrían al azar.** Son sobre todo palabras muy comunes («al», «dal», «ol», «or», «chol»).

En el B su sitio sí es distinto del de otras palabras únicas: menos al principio de línea (13 % frente a 21 %; p 0,001) y en la primera línea del párrafo (25 % frente a 38 %; p 0,001). Sus líneas no están más cargadas, así que no
se juntan por falta de sitio.

*Añadido tras ver los datos*: casi todo ese sitio viene de las letras. Las únicas con «p» o «f» llenan las primeras líneas y casi nunca se parten en dos comunes. Comparadas con únicas sin «p» ni «f», del mismo largo y la misma primera letra,
solo queda que hay menos al principio de línea (B, 10 % frente a 15 %, p 0,0004; A, 15 % frente a 20 %, p 0,011).

**Límite.** «Pegada» quiere decir que se puede partir en dos comunes, no que se escribiera juntando dos. Según la 122, buena parte se partiría así por azar.

### Centésima decimoséptima prueba: ¿juntan las listas palabras de largo parecido, como el Voynich? (predicción registrada)

Script: [analisis/prueba_largos_listas.py](analisis/prueba_largos_listas.py). Semilla 20261317. Datos: `resultados/prueba_largos_listas_prediccion.json`, `prueba_largos_listas_calibracion.csv`, `prueba_largos_listas.csv` y
`prueba_largos_listas_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: en el Voynich una palabra larga atrae a otra larga (103), y no pasa ni en prosa ni en verso (112). ¿Y en las listas?
- *Medida*: la de la 103, con lo que hay guardado: las voces mágicas del *Ars notoria* (392 palabras sin sentido seguidas), los nombres inventados de la *Lingua ignota* de Hildegarda (812), los nombres que abren los artículos del
  diccionario de plantas de Ibn al-Baytar, los manuscritos médicos latinos de CREMMA y los árboles de Plinio.
- *Regla*: alcanza al Voynich B si p < 0,01 y llega a la mitad de su valor. Queda por debajo si no llega a lo que dan 200 trozos del Voynich B de su tamaño.
- *Potencia*: un efecto como el del Voynich se vería el 43 % de las veces en el *Ars notoria*, el 62 % en la *Lingua ignota* y el 95-100 % en los demás.
- *Predicción*: ninguna lista lo alcanza, y los dos textos técnicos tampoco.
- *Sello*: commit local `9dec798`, antes de comprobar.

**Resultado. Falla la primera predicción: las voces mágicas sí lo alcanzan.**

| Texto | Palabras medidas | Valor | p | Trozos del Voynich B de ese tamaño | Veredicto |
|:--|:--:|:--:|:--:|:--:|:--|
| ***Ars notoria*, voces mágicas** | 307 | **0,123** | 0,006 | −0,033 a 0,206 | **Alcanza** |
| *Lingua ignota*, nombres inventados | 636 | 0,016 | 0,34 | −0,005 a 0,199 | No se puede decir |
| Ibn al-Baytar, nombres de plantas | 1.707 | −0,017 | 0,79 | 0,047 a 0,167 | Por debajo |
| Manuscritos médicos latinos | 14.067 | −0,040 | 1,00 | 0,104 a 0,121 | Por debajo |
| Plinio, árboles | 6.830 | 0,004 | 0,37 | 0,093 a 0,125 | Por debajo |

**Es el primer texto escrito por personas, de todos los medidos, que junta palabras largas con largas como el Voynich, y es uno sin sentido**: ristras de nombres inventados para recitar. Los nombres de verdad de una lista no lo hacen.

*Añadido tras ver los datos*:
- Aguanta sin cortar líneas (0,164; p 0,001), en cada mitad por separado (0,168 y 0,164; p 0,01 en las dos), sin las palabras de cuatro letras o menos (0,125; p 0,010) y sin las vecinas que empiezan igual (0,148; p 0,002).
- Con otros veinte cortes de línea sale siempre positivo (0,088 a 0,189), con p < 0,05 en los veinte y < 0,01 en catorce.

**Límite.** Son 392 palabras de una sola obra, en una impresión inglesa de 1657 leída por OCR, con erratas y algún resto de latín e inglés. Se midieron cinco textos: con esa cuenta, p 0,006 pasa a 0,03. Hace falta repetirlo con otras
palabras mágicas o inventadas para recitar. No dice que el Voynich sea magia: dice que alguien que inventa palabras seguidas puede hacer esto sin proponérselo. No había recetas ni tablas guardadas.

### Centésima decimoctava prueba: ¿va también el grosor del trazo con el orden de los pliegos? (predicción registrada)

Script: [analisis/prueba_orden_grosor.py](analisis/prueba_orden_grosor.py). Semilla 20261318. Datos: `resultados/prueba_orden_grosor_prediccion.json`, `prueba_orden_grosor_calibracion.csv`, `prueba_orden_grosor.csv` y
`prueba_orden_grosor_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: el matiz de la tinta acompaña al orden de los pliegos del herbario A que sale de las palabras (113). ¿También la pluma y la mano?
- *Medida*: grosor del trazo, alto de la letra y separación de los renglones (prueba 91), por pliego, sin lo que explican el pergamino y la claridad de la tinta. Dos cuentas: los tres juntos, y el grosor solo.
- *Regla*: la de la 113. *Potencia*: si una quinta parte de los tres rasgos siguiera el orden se vería el 69 % de las veces (si solo fuera del grosor, el 33 %); si fuera un tercio, el 97 %. Sin relación, salta el 3-4 %.
- *Predicción*: no van juntos.
- *Sello*: commit local `8f1b37c`, antes de comprobar.

**Resultado. Se cumple la predicción.**

| Comparación | Parte del orden que explica | Al azar | p | p dentro del cuadernillo |
|:--|:--:|:--:|:--:|:--:|
| Grosor, alto y renglón juntos | 36 % | 15 % | 0,052 | 0,25 |
| Grosor solo | 4 % | 5 % | 0,36 | 0,28 |
| Orden de hoy, los tres juntos | 5 % | 15 % | 0,81 | 0,99 |

**El trazo no confirma lo que decía la tinta.** El pequeño exceso viene del alto de la letra (correlación 0,46; p 0,035, que con tres rasgos no basta), y al descontar el matiz de la tinta se queda en nada (16 %; p 0,37).

**Límite.** Son los mismos 21 pliegos y las mismas fotos que en la 113. Un cambio pequeño, o que fuera solo del grosor, podría pasar sin verse.

### Centésima decimonovena prueba: ¿son «p» y «f» otras letras disfrazadas en la primera línea? (predicción registrada)

Script: [analisis/prueba_letras_disfrazadas.py](analisis/prueba_letras_disfrazadas.py). Semilla 20261319. Datos: `resultados/prueba_letras_disfrazadas_prediccion.json`, `prueba_letras_disfrazadas_calibracion.csv`,
`prueba_letras_disfrazadas.csv`, `prueba_letras_disfrazadas_resumen.csv` y `prueba_letras_disfrazadas_adicional.csv`.

**Antes de mirar.**
- *De dónde sale*: [Stafford (2022)](https://ceur-ws.org/Vol-3313/paper13.pdf) mostró que «p» y «f» están sobre todo en la primera línea del párrafo, y nombró, sin probarlo, que una «k» o una «ke» se conviertan ahí en «p».
- *Medida*: se deshace cada disfraz posible y se mira si las palabras vuelven a ser las de las demás líneas (**encaje**; 0 es perfecto) y si en la primera línea faltan tantas letras como «p» sobran (**cuenta**; 1 es exacto).
- *Control*: con disfraces puestos a propósito, se recupera la letra en el 99-100 % de los casos. En el ensayo se vio que letras gemelas, como «t» y «k», encajan casi igual que un disfraz; por eso se añadió la cuenta.
- *Predicción*: la «p» no sale como disfraz ni en el B ni en el A; la mejor candidata del B lleva «k» o «t».
- *Sello*: commit local `7a07319`, antes de comprobar.

**Resultado. Falla una predicción de tres: en el A, la «p» pasa la regla de disfraz.**

| Letra | Mejor candidata | Encaje (mínimo) | Cuenta (límites) | Veredicto |
|:--|:--:|:--:|:--:|:--|
| «p» en el B (538 casos) | k o t | −2,24 (−0,42) | 0,06 (0,88 a 1,14) | Descartado |
| «f» en el B (174) | k o t | −3,80 (−0,42) | 0,10 (0,88 a 1,14) | Descartado |
| **«p» en el A (180)** | **k o t** | **−0,34 (−1,47)** | **1,09 (0,74 a 1,46)** | **Pasa por disfraz** |
| «f» en el A (63) | k | −3,97 (−1,47) | 3,08 (0,74 a 1,46) | Descartado |

**En el A, donde aparece la «p» falta la «k»**: en las primeras líneas hay la mitad de las «k» esperadas (0,50; 95 %, 0,42 a 0,57), y de «t», las normales (1,00).

*Añadido tras ver los datos*: **no es un disfraz letra por letra.** Las «k» y «t» que faltan iban sobre todo delante de «e» y «a»; las «p» y «f» que sobran van delante de «ch», y ninguna delante de «e». Es decir, la «p» ocupa el
sitio de la «k», pero en otras palabras. Que «ke» entera se convierta en «p» queda descartado en los dos.

**Límite.** La regla sellada dice «disfraz» en el A, y es la cuenta añadida después la que lo matiza. No dice qué valor tiene la «p».

### Centésima vigésima prueba: ¿puede un texto sin mensaje tener «palabras de tema»? (predicción registrada)

Script: [analisis/prueba_palabras_tema.py](analisis/prueba_palabras_tema.py). Semilla 20261320. Datos: `resultados/prueba_palabras_tema_prediccion.json`, `prueba_palabras_tema_referencia.csv`, `prueba_palabras_tema.csv` y
`prueba_palabras_tema_resumen.csv`.

**Antes de mirar.**
- *De dónde sale*: [Montemurro y Zanette (2013)](https://doi.org/10.1371/journal.pone.0066344) vieron que algunas palabras del Voynich se concentran en unas partes, como las de tema en una lengua, y lo tomaron como indicio de un mensaje.
- *Medida*: la suya: cuánto dice cada palabra sobre la parte del texto en que está (**altura**) y con qué tamaño de parte dice más (**escala**).
- *Comparación*: 26 textos reales y los tres escribas sin mensaje (78, 105 y 110), escritos seguidos, por tandas o copiando de cualquier parte.
- *Regla*: un escriba da palabras de tema si llega a la altura del Voynich B y su escala está entre la mitad y el doble.
- *Predicción*: al menos un escriba lo hace; el Voynich B está dentro de los textos reales; copiando de cualquier parte, ninguno llega.
- *Sello*: commit local `1a90801`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Texto | Altura (bits por palabra) | Escala (palabras) | ¿Como el Voynich B? |
|:--|:--:|:--:|:--:|
| **Voynich B** | **0,241** | **550** | – |
| 26 textos reales | 0,059 a 0,445 | 200 a 1.400 | – |
| Escriba de la 105, seguido | 0,507 | 1.000 | **sí** |
| Escriba de la 78, por tandas | 0,473 | 350 | **sí** |
| Escriba de la 110, seguido | 0,138 | 100 | no |
| Los tres, copiando de cualquier parte | 0,020 a 0,039 | 2.800 a 5.700 | no |

**Las palabras de tema no prueban que haya un mensaje**: basta con copiar de lo que se tiene a la vista.

**Límite.** Los dos escribas que lo dan se pasan: duplican la altura. El que mejor imita el vocabulario (110) no lo da.

### Centésima vigesimoprimera prueba: ¿cambian las letras a lo largo de la línea, y solo en el Voynich? (predicción registrada)

Script: [analisis/prueba_sitio_en_linea.py](analisis/prueba_sitio_en_linea.py). Semilla 20261321. Datos: `resultados/prueba_sitio_en_linea_prediccion.json`, `prueba_sitio_en_linea_referencia.csv`, `prueba_sitio_en_linea.csv`,
`prueba_sitio_en_linea_parejas.csv` y `prueba_sitio_en_linea_adicional.csv`.

**Antes de mirar.**
- *De dónde sale*: [Feaster (2022)](https://ceur-ws.org/Vol-3313/paper12.pdf) vio que, sin contar los bordes, unas letras tiran a la izquierda de la línea y sus parejas a la derecha («Sh» y «ch», «qo» y «o», «k» y «t»). Dejó abierto si pasa en
  todas las secciones y si pasa en otros textos.
- *Medida*: la diferencia de sitio de cada pareja, por secciones y por largo de línea; y, para comparar con otros textos, cuánto dice el sitio en la línea sobre la primera letra de la palabra (**deriva**).
- *Comparación*: siete textos en verso, manuscritos latinos con sus líneas, doce en prosa cortada y tres escribas sin mensaje, medidos al calibrar.
- *Predicción*: el mismo signo en 12 de 15 combinaciones y en líneas cortas, medias y largas; la deriva pasa la de los manuscritos y la de los escribas, pero no la de todo el verso.
- *Sello*: commit local `17239b4`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.** El signo es el de Feaster en las 15 combinaciones (en 11, p < 0,01) y en las nueve de largo de línea.

| Texto | Deriva de la primera letra (bits) |
|:--|:--:|
| **Voynich B** | **0,0122** |
| **Voynich A** | **0,0193** |
| Seis textos en verso | 0,0088 a 0,0226 |
| Verso chagatai (pocos versos) | 0,0032 (sin señal) |
| Manuscritos latinos con sus líneas | 0,0028 |
| Doce textos en prosa | −0,0009 a 0,0028 |
| Tres escribas sin mensaje | −0,0004 a 0,0005 |

**La línea del Voynich se comporta como un verso, no como prosa cortada al llegar al margen**: importa en qué punto de la línea está cada palabra. Los escribas sin mensaje no lo hacen.

*Añadido tras ver los datos*: no viene de las primeras líneas de párrafo; sin ellas, la deriva es casi la misma (0,0115 en el B y 0,0204 en el A).

**Límite.** «Como un verso» es solo en esto: no se ha visto rima ni medida (54, 56 a 58 y 112). También lo daría una regla de escritura que dependa del sitio.

### Centésima vigesimosegunda prueba: ¿qué son los espacios dudosos, y es raro que tantas palabras se partan en dos? (predicción registrada)

Script: [analisis/prueba_espacios_dudosos.py](analisis/prueba_espacios_dudosos.py). Semilla 20261322. Datos: `resultados/prueba_espacios_dudosos_prediccion.json`, `prueba_espacios_dudosos_referencia.csv`,
`prueba_espacios_dudosos_controles.csv`, `prueba_espacios_dudosos_partibles.csv`, `prueba_espacios_dudosos.csv` y `prueba_espacios_dudosos_adicional.csv`.

**Antes de mirar.**
- *De dónde sale*: [Zattera (2022)](https://ceur-ws.org/Vol-3313/paper10.pdf) contó que el 37 % de las palabras distintas se parte en otras dos, sin decir cuántas daría el azar. [Rozanova y Temerev (2026)](https://arxiv.org/abs/2608.17096) vieron
  que los espacios que los transcriptores marcan como dudosos quedan a medio camino entre un espacio y el interior de una palabra.
- *Medida*: **partibles**, frente a palabras falsas; **unir**, cuántas veces al quitar un espacio dudoso sale una palabra que existe, frente a espacios seguros iguales; **costura**, cómo casan las letras a los dos lados, de 0 (espacio) a 1
  (interior); y en qué parte de la línea están.
- *Control*: al partir palabras a propósito se detecta 10 de 10 veces; con espacios al azar, 0 de 10.
- *Predicción*: las partibles no llegan a 1,5 veces las falsas; al unir sale una palabra el doble o más que en los seguros; la costura de las palabras pegadas se parece más a un espacio dudoso que al interior; los dudosos no se
  amontonan al final de la línea.
- *Sello*: commit local `ec7a4b2`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de cuatro.**

| Medida | Voynich B | Voynich A |
|:--|:--:|:--:|
| Espacios dudosos | 1.614 (8,0 %) | 789 (8,7 %) |
| Palabras repetidas que se parten en dos | 47 % | 42 % |
| Lo mismo en palabras falsas | 35 % | 33 % |
| Al unir un espacio dudoso sale una palabra | 41 % | 32 % |
| Lo mismo en espacios seguros iguales | 35 % | 27 % |
| Costura de los dudosos (0, espacio; 1, interior) | 0,34 | 0,34 |
| Dudosos en la segunda mitad de la línea (esperado) | 52 % (47 %) | 53 % (46 %) |

**Que tantas palabras se partan en dos es, sobre todo, cosa del azar**: el Voynich usa pocas letras y combinaciones muy regulares. En los textos reales la razón va de 0,7 a 4,5 veces; en el Voynich, 1,3.

**Los espacios dudosos no esconden, en general, palabras enteras**: al unirlos sale una palabra solo un poco más que en los seguros (1,14 y 1,20 veces; p 0,0002). Son de verdad intermedios, y algo más frecuentes hacia el final de la línea, como
si allí se apretara la letra.

*Añadido tras ver los datos*: la costura de las palabras pegadas (111) es igual que la de palabras falsas que se parten en dos, así que no sirve como prueba de que ahí hubiera un espacio.

**Límite.** «Dudoso» es el juicio de quien transcribe (ZL3b), no una medida hecha sobre la foto.

### Centésima vigesimotercera prueba: ¿hay «claves de Neal» en las primeras líneas? (predicción registrada)

Script: [analisis/prueba_claves_neal.py](analisis/prueba_claves_neal.py). Semilla 20261323. Datos: `resultados/prueba_claves_neal_prediccion.json`, `prueba_claves_neal_calibracion.csv`, `prueba_claves_neal.csv`,
`prueba_claves_neal_mitades.csv` y `prueba_claves_neal_adicional.csv`.

**Antes de mirar.**
- *De dónde sale*: Philip Neal observó que en la primera línea de los párrafos suele haber dos palabras seguidas con «p» o «f». [Pelling (2026)](https://ciphermysteries.com/2026/11/04/voynich-q20-neal-keys-update) contó en las estrellas el doble de
  lo esperado, y propuso que podrían ser una clave.
- *Medida*: cuántas parejas van seguidas, frente a repartir esas palabras dentro de su línea respetando la parte de la línea en que suelen estar.
- *Potencia*: un exceso de 1,25 veces se vería siempre; sin exceso, salta el 0-5 %.
- *Predicción*: en las estrellas las hay, pero por debajo de 1,5 veces lo esperado; no en los tres grupos; con «k» o «t» no pasa.
- *Sello*: commit local `98f2d1c`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Primeras líneas | Parejas seguidas | Veces lo esperado, contando palabras | Con su línea y su sitio | p |
|:--|:--:|:--:|:--:|:--:|
| **Estrellas** | 113 | 1,84 | **1,19** | **0,003** |
| Resto del B | 93 | 1,43 | 1,03 | 0,35 |
| Voynich A | 79 | 1,48 | 1,08 | 0,16 |

**Existen, pero solo en las estrellas y mucho más débiles de lo publicado**: casi todo el doble viene de que hay líneas con muchas «p» y «f» y de que se ponen en la misma parte de la línea.

*Añadido tras ver los datos*: lo que se decía de sus dos mitades (la primera acaba en «dy» y la segunda empieza por «o» o «qo») es verdad, pero pasa igual entre palabras sin «p» ni «f»: es la regla general de las letras que se tocan.

**Límite.** El recuento propio da 113 parejas y el de Pelling, 126: la transliteración o el corte de los párrafos no son los mismos. No prueba ni descarta que sean una clave.

## Pruebas 124 a 128: el escriba y la línea, cifrados que respetan las palabras, «k» y «p», tinta y sílabas (2026-12-23)

Son las cinco preguntas que dejó abiertas la tanda anterior; ninguna necesitó descargas. Módulos comunes: [analisis/tanda_diez.py](analisis/tanda_diez.py) y, para la 124 y la 125, [analisis/examen_rasgos.py](analisis/examen_rasgos.py).
Cuentas añadidas tras ver los datos de la 124 y la 126: [analisis/prueba_tanda_124_adicional.py](analisis/prueba_tanda_124_adicional.py) (semilla 20261334).

### Centésima vigesimocuarta prueba: ¿puede el escriba sin mensaje hacer también lo que pasa en la línea? (predicción registrada)

Script: [analisis/prueba_escriba_linea.py](analisis/prueba_escriba_linea.py). Semilla 20261324. Datos: `resultados/prueba_escriba_linea_prediccion.json`, `prueba_escriba_linea_calibracion.csv`, `prueba_escriba_linea.csv`,
`prueba_escriba_linea_resumen.csv`, `prueba_escriba_linea_rasgos.csv` y `prueba_escriba_linea_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: al escriba de la 110 le faltan dos cosas del Voynich: palabras de un solo uso en los dos extremos de la línea (111) y letras que cambian a lo largo de ella (121). ¿Se le pueden dar sin estropear el resto?
- *Medida*: dos gestos. Al copiar, prefiere las palabras cuya primera letra va bien con ese sitio de la línea (tabla sacada del Voynich B); y al empezar y acabar la línea retoca o junta palabras a veces. Cuánto, se elige con unos
  textos y se comprueba con otros, 24 ejecuciones.
- *Regla*: consigue los dos rasgos si las medias caen dentro de los límites del Voynich. Lo imita si llega al corte (el 5 % más bajo de 40 muestras del Voynich) en los 32 rasgos ajustados, en los ocho de la 110 y en ocho
  nuevos de la línea.
- *Lo ya visto*: los ocho nuevos se midieron en el Voynich para fijar sus límites, y en ningún escriba.
- *Predicción*: consigue los dos rasgos; no llega al corte en los 32 ni pierde más de dos; tampoco llega en los ocho nuevos.
- *Sello*: commit local `78d6ba1`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Escriba sin mensaje | Los dos rasgos que faltaban | De 32 ajustados | De 8 de la 110 | De 8 nuevos de la línea |
|:--|:--:|:--:|:--:|:--:|
| De la 110, sin gestos | no | 25,0 | 4,0 | 4,7 |
| Solo letras según el sitio | uno de los dos | 25,2 | 4,2 | 6,2 |
| Solo retocar los extremos | uno de los dos | 24,1 | 5,6 | 3,6 |
| **Con los dos gestos** | **sí** | **23,5** | **5,9** | **4,8** |
| *Corte (Voynich B)* | – | *30* | *7* | *8* |

**Ninguno de los dos rasgos señala ya, por sí solo, una lengua**: un escriba que retoca los extremos de la línea y elige las palabras por su primera letra los consigue. Pero sigue sin parecerse al Voynich: la primera y la última
palabra le salen demasiado largas, la «k» no se aparta de la «t» como en el Voynich, y le sobran palabras distintas.

*Añadido tras ver los datos*: parte de la mejora en los ocho de la 110 es casi el mismo rasgo que se ajustó (las únicas en los bordes). Sin contarlo, acierta 4,9 de 7, frente a 4,0 del escriba de la 110: mejora, pero menos.

**Límite.** La tabla de letras sale del propio Voynich y los gestos los hemos puesto nosotros. Demuestra que se puede, no que se hiciera así.

### Centésima vigesimoquinta prueba: ¿hay un cifrado que respete las palabras y dé las demás rarezas del Voynich? (predicción registrada)

Script: [analisis/prueba_cifrado_palabras.py](analisis/prueba_cifrado_palabras.py). Semilla 20261325. Datos: `resultados/prueba_cifrado_palabras_prediccion.json`, `prueba_cifrado_palabras_calibracion.csv`, `prueba_cifrado_palabras.csv`,
`prueba_cifrado_palabras_resumen.csv`, `prueba_cifrado_palabras_rasgos.csv` y `prueba_cifrado_palabras_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: si el Voynich está cifrado, sus palabras parecen las del original (115). ¿Hay algún cifrado así que dé también lo demás: pocas letras, repeticiones, orden dentro de la línea?
- *Medida*: cada letra se escribe con una pieza de uno a tres signos. Se buscan los mejores entre 900 cifrados al azar y sus variantes: tablas distintas para principio, medio y final de palabra, varias piezas por letra, quitar vocales, abreviar,
  signos sin valor, piezas elegidas según la palabra anterior o el sitio en la línea. Se ajusta con cuatro textos y se comprueba con cinco nuevos, cuatro claves cada uno.
- *Comparación*: el mismo cifrado con las palabras del texto barajadas, el texto sin cifrar y el escriba sin mensaje de la 110.
- *Predicción*: el mejor no llega al corte en los 32 rasgos; se queda por debajo del escriba de la 110; y barajando las palabras pierde menos de dos rasgos.
- *Sello*: commit local `eea1196`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Texto | De 32 ajustados | De 8 de la 110 | De 8 de la línea |
|:--|:--:|:--:|:--:|
| Sin cifrar | 8,3 | 2,6 | 2,6 |
| **El mejor cifrado que respeta las palabras** | **11,8** | **2,8** | **2,5** |
| El mismo, con las palabras barajadas | 10,9 | 3,0 | 2,1 |
| Escriba sin mensaje de la 110 | 25,1 | 4,1 | 4,7 |
| *Corte (Voynich B)* | *30* | *7* | *8* |

**Cifrar palabra por palabra no basta.** El mejor cifrado se acerca mucho en la predecibilidad de las letras (2,22 bits; el Voynich, hasta 2,17), pero no lo que en el Voynich depende de las palabras de alrededor: casi nunca repite una palabra seguida (0,6 por mil; el Voynich, de 6,5 a 11,4), las vecinas no
se parecen, las iniciales de línea no se enlazan y las largas no van con largas. Un texto real no hace nada de eso, y un cifrado que solo cambia letras por piezas no lo añade. Barajar el texto apenas cambia la cuenta: esos aciertos
no dependen de que haya un mensaje.

Además, el mejor cifrado corta cada palabra a tres letras y le quita las vocales de dentro: casi no se podría descifrar. Usa una sola pieza por letra, así que en él no actúan los mandos que eligen la pieza según la palabra anterior o el
sitio en la línea; por eso la comparación con «una sola pieza por letra» sale igual y no se cuenta.

*Añadido tras ver los datos: la repetición no sale idéntica.* Tres medidas que se calculan barajando (parecido entre vecinas, orden de las palabras y letras que se tocan) usan en los textos cifrados un azar que depende de qué proceso
mide cada texto. Al repetir cambian esas cifras, pero no las cuentas de la tabla. Con el azar fijado ([analisis/prueba_cifrado_palabras_adicional.py](analisis/prueba_cifrado_palabras_adicional.py)), las cuentas son las mismas: 11,8, 10,9 y 8,3 de 32. La
búsqueda también lo arrastra: en el ensayo previo acabó en un cifrado casi igual, con 11,9 de 32.

**Límite.** Solo vale para esta familia de cifrados y esta búsqueda. Un cifrado con relleno copiado, como el de la prueba 36, puede dar repeticiones y parecidos, y no se ha medido aquí. El escriba de la 110 se construyó para dar varios de estos rasgos, así que
parte con ventaja.

### Centésima vigesimosexta prueba: ¿qué cambia entre la «k» y la «p» en las primeras líneas? (predicción registrada)

Script: [analisis/prueba_k_y_p.py](analisis/prueba_k_y_p.py). Semilla 20261326. Datos: `resultados/prueba_k_y_p_prediccion.json`, `prueba_k_y_p_calibracion.csv`, `prueba_k_y_p.csv`, `prueba_k_y_p_por_linea.csv`, `prueba_k_y_p_resumen.csv`,
`prueba_k_y_p_adicional.csv`, `prueba_k_y_p_adicional_reparto.csv` y `prueba_k_y_p_adicional_palabras.csv`.

**Antes de mirar.**
- *Pregunta*: en la primera línea de cada párrafo del Voynich A sobran «p» y faltan «k», pero no en las mismas palabras (119). ¿Será que lo que cambia es el grupo entero, por ejemplo «pch» por «ke»?
- *Medida*: se cambia «pch» (y «fch», «pa», «po») por cada grupo posible y se mira si salen palabras conocidas y si las que salen son las que faltan. Además, cuántas «k» hay en la primera, la segunda y la tercera línea.
- *Control*: con cambios puestos por nosotros se acierta siempre cuál es, y pasan la regla entre el 67 y el 100 % de las veces. De 21 grupos corrientes sin cambiar, pasa uno.
- *Predicción*: «pch» no tiene equivalente en el A ni en el B, y la «k» que falta en la primera línea no se recupera en la segunda.
- *Sello*: commit local `246e324`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Grupo | Mejor cambio | Casos | Lo que falta entre lo que sobra (ideal: 1) | ¿Pasa la regla? |
|:--|:--:|:--:|:--:|:--:|
| Voynich A, «pch» | «k» | 103 | 1,85 | no |
| Voynich A, «fch» | «ke» | 28 | 2,23 | no |
| Voynich B, «pch» | «ke» | 340 | 0,28 | no |
| Voynich B, «fch» | «ke» | 95 | 1,00 | **sí, por poco** |
| Voynich B, «pa» | «ka» | 82 | 1,97 | no |
| Voynich B, «po» | «to» | 41 | −0,63 | no |

| Frente a las líneas cuarta y siguientes | 1.ª línea | 2.ª línea | 3.ª línea |
|:--|:--:|:--:|:--:|
| «k» en el Voynich A | **0,51** (0,44 a 0,59) | 1,08 (0,95 a 1,23) | 1,11 (0,99 a 1,25) |
| «k» en el Voynich B | **0,85** (0,75 a 0,94) | 1,01 (0,93 a 1,09) | 1,01 (0,94 a 1,10) |
| «t» en el Voynich A | 1,13 (0,97 a 1,33) | 1,12 (0,94 a 1,34) | 1,05 (0,89 a 1,23) |
| «t» en el Voynich B | **1,29** (1,08 a 1,52) | 1,17 (1,00 a 1,37) | 1,10 (0,94 a 1,29) |

**La «p» no es un cambio de letra ni de grupo**: ningún cambio de «pch», el grupo más usado, explica a la vez las palabras que salen y las que faltan. «fch» por «ke» pasa por muy poco en el B; es uno de seis grupos, uno de cada 21 pasa sin motivo, y
«pch» no lo acompaña, así que no se puede tomar por un hallazgo. En la segunda línea la «k» ya es normal.

*Añadido tras ver los datos*: en la primera línea faltan también «cth» y «ckh» (0,64 veces las normales en el A y 0,43 en el B). Las palabras con «p» o «f» ocupan 18 de cada cien más en el A y 17 en el B. En el A ese sitio se lo quitan sobre todo a las
palabras con «k» o «t» (−13) y a las que empiezan por «ch» (−7), mientras aumentan las que empiezan por «sh» (+7); en el B, a todas un poco: las que empiezan por «ch» (−6), las que llevan «k» o «t» (−5) y las demás (−7). Al quitar lo
que va hasta la «p» suele quedar una palabra corriente («opchedy», «chedy»), pero pasa igual con la «k» y la «t» del resto del texto: no prueba que sea algo pegado delante.

**Límite.** Se prueban cambios fijos. Un cambio que dependiera de la palabra, o un vocabulario propio de los encabezamientos, no se vería así; lo segundo es lo que mejor encaja, pero no se ha demostrado.

### Centésima vigesimoséptima prueba: la tinta a resolución completa, ¿se recargaba la pluma al empezar la línea? (predicción registrada)

Script: [analisis/prueba_tinta_completa.py](analisis/prueba_tinta_completa.py). Semilla 20261327. Datos: `resultados/prueba_tinta_completa_prediccion.json`, `prueba_tinta_completa_detalle.csv`, `prueba_tinta_completa_calibracion.csv`
y `prueba_tinta_completa.csv`. Fotos ya guardadas de la prueba 80.

**Antes de mirar.**
- *Pregunta*: la prueba 49 no pudo demostrar que la pluma se recargara al empezar cada línea. ¿Se ve con las fotos a resolución completa y descontando la forma de cada palabra, que cambia lo oscura que parece?
- *Medida*: lo oscura que es la tinta de 4.303 palabras de 827 líneas del herbario (118 páginas), comparadas solo con las de su línea y sin lo que explican la forma y la sombra del lomo.
- *Control*: poniendo una recarga de 2 niveles sobre 255, la bajada a lo largo de la línea se ve el 92 % de las veces; de 1 nivel, el 48 %. Sin recarga, salta entre el 1 y el 6 %.
- *Predicción*: no se demuestra recarga al empezar; la última palabra se ve más clara; descontar la forma cambia menos de un nivel.
- *Sello*: commit local `42d08f5`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de tres.**

| Diferencia de oscuridad (niveles, de 255) | Con la forma descontada | Sin descontarla |
|:--|:--:|:--:|
| Primera palabra frente a las de en medio | 2,0 (−0,9 a 4,8) | 1,3 (−1,7 a 4,3) |
| Última palabra frente a las de en medio | −0,3 (−1,7 a 1,2) | −0,3 (−1,7 a 1,2) |
| Bajada de principio a fin de línea | 0,3 (−1,3 a 2,1) | 1,0 (−0,6 a 2,8) |

**No hay señal de que la pluma se recargara al empezar la línea.** Si la tinta se gastara dos niveles o más a lo largo del renglón se habría visto casi siempre. La forma explica solo el 12 % de las diferencias dentro de la línea.

La que falla: la última palabra no se ve más clara. Lo que parecía verse en la prueba 49 no se repite.

Por separado, las líneas de seis palabras o más se ven algo más oscuras al final (bajada de −2,0; de −3,7 a −0,1), al revés de lo que haría una pluma que se gasta; las de tres a cinco, no (1,7; de −0,3 a 3,5). Son dos cortes sin
predicción, y el primero roza el cero.

**Límite.** Un gasto de un nivel pasaría sin verse la mitad de las veces. En la primera palabra sola hay menos precisión: una recarga de 2 niveles solo se vería el 47 % de las veces. Solo es el herbario.

### Centésima vigesimoctava prueba: ¿encaja el Voynich con el hebreo o con un cifrado por sílabas, con un método que sí los lee? (predicción registrada)

Script: [analisis/prueba_silabas_hebreo.py](analisis/prueba_silabas_hebreo.py) (usa numba). Semilla 20261328. Datos: `resultados/prueba_silabas_hebreo_prediccion.json`, `prueba_silabas_hebreo_calibracion.csv`,
`prueba_silabas_hebreo_calibracion_resumen.csv`, `prueba_silabas_hebreo.csv` y `prueba_silabas_hebreo_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: la 99 dejó el hebreo y las sílabas sin comprobar, porque no leía ni sus propios controles. ¿Y con un método que sí los lea?
- *Qué cambia*: en cada paso se comparan a la vez todas las letras o sílabas posibles para una pieza, en vez de probar una al azar; y se usa el Voynich B entero (23.000 palabras) en vez de 10.000.
- *Medida*: la de la 99: lo bien que encaja la mejor clave con el orden real de las palabras menos lo bien que encaja con las palabras barajadas.
- *Control*: textos cifrados por nosotros que el modelo no ha visto. Un modelo solo se aplica al Voynich si lee al menos la mitad de las palabras del suyo. *Negativos*: los escribas sin mensaje de la 78 y la 110.
- *Regla*: encaja si llega a la mitad de la diferencia del control.
- *Predicción*: no encajan ni el Voynich B ni el A con ningún modelo; y el B se queda por debajo de la tercera parte del control.
- *Sello*: commit local `fb34cc6`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Modelo | Palabras del control bien leídas (en la 99) | Diferencia del control (bits) | Hace falta | Mayor sin mensaje | Voynich |
|:--|:--:|:--:|:--:|:--:|:--:|
| Hebreo, letras; Voynich B | 96 % (4 %) | 0,548 | 0,274 | 0,028 | **0,019** |
| Hebreo, letras; Voynich A | 95 % | 0,537 | 0,268 | 0,042 | **0,006** |
| Italiano, sílabas; Voynich B | 74 % (38 %) | 0,565 | 0,283 | 0,011 | **0,045** |
| Italiano, sílabas; Voynich A | 52 % | 0,302 | 0,151 | 0,035 | **0,040** |
| Latín, sílabas | 20 % (11 %) | – | – | – | no se aplica |

**El método lee ya el hebreo casi entero, y el Voynich no se comporta como hebreo cifrado así**: da lo mismo que un texto sin mensaje. Tampoco como italiano antiguo por sílabas: el B da algo más que los textos sin mensaje, pero queda a la sexta parte de lo que hace falta, y el A, a la cuarta.

**Límite.** El latín por sílabas sigue sin poder comprobarse. El control del italiano en el tamaño del A se lee por los pelos (52 %). Solo vale para una pieza fija por cada letra o sílaba, con los cortes de palabra de la 96 y hebreo de un solo autor como
modelo; quedan fuera otras formas de escribirlo, las abreviaturas y las palabras de relleno.

## Lo único que sí se puede leer

Según las notas de la propia transliteración, hay añadidos posteriores escritos en alfabeto latino. Ninguno descifra
el texto principal:

- **Nombres de meses en las páginas del zodíaco**: «abril» junto a Aries (f70v1) y «mars» junto a Piscis (f70v2).
  Parecen de una lengua romance, francesa u occitana según quien los estudie, y pudieron añadirse después.
- **f116v**, la última página: unas líneas mezcladas, con palabras como «maria», «porta» o «valsch vbren so nim gaf
  mich», con aspecto de alemán.
- **f1r**: una secuencia parecida a un alfabeto (a, b, c… r) en el margen, añadida después del texto.

## Contexto (no verificado en esta sesión)

Lo que sigue es conocimiento general, no comprobado aquí con las fuentes:

- La datación por radiocarbono del pergamino (Universidad de Arizona, 2009) lo sitúa en 1404-1438.
- Currier (1976) describió las lenguas A y B. Davis (2020) distinguió cinco escribas.
- Ha habido propuestas de lectura parcial (Bax, 2014), lengua natural sin cifrar, galimatías construido con una
  rejilla (Rugg, 2004) y «protorromance» (Cheshire, 2019). La última fue rechazada por los especialistas.

## Pruebas 129 a 133: primeras líneas, relleno, escriba corregido, latín por sílabas y dibujos (2026-12-24)

Propuestas y hechas el 2026-12-24 a partir de lo que quedó pendiente en la tanda anterior. No descargan nada.

### Centésima vigesimonovena prueba: ¿tienen las primeras líneas del párrafo un vocabulario propio, y es el mismo en todas las secciones? (predicción registrada)

Scripts: [analisis/prueba_primeras_lineas.py](analisis/prueba_primeras_lineas.py), semilla 20261329, y, para lo añadido, [analisis/prueba_primeras_lineas_adicional.py](analisis/prueba_primeras_lineas_adicional.py), semilla 20261335.
Datos: `resultados/prueba_primeras_lineas_prediccion.json`, `prueba_primeras_lineas_calibracion.csv`, `prueba_primeras_lineas.csv`, `_resumen.csv`, `_palabras.csv`, `_comparacion.csv`, `_adicional.csv` y `_adicional_sh.csv`.

**Antes de mirar.**
- *Pregunta*: las pruebas 119 y 126 vieron que la «p» de las primeras líneas no es otra letra disfrazada. Lo que mejor encajaba era un vocabulario propio de esas líneas, sin demostrar. ¿Existe, y es el mismo en todo el libro?
- *Medida*: con unas páginas se aprende cuánto más sale cada palabra en la primera línea que en las de en medio; en otras se puntúa cada línea. ACIERTO es de cada cien parejas (primera línea, línea de en medio del mismo párrafo)
  en cuántas puntúa más la primera: 50 es azar. Se quitan la primera palabra de cada línea y la última línea del párrafo. Son 601 párrafos. Se lee de tres formas: todas las palabras; con k, t, p y f (y cth, ckh, cph, cfh) como un solo signo; y
  solo las palabras sin ninguno de esos signos, que es la prueba estricta.
- *Regla*: hay vocabulario propio en una sección si p < 0,01. Es el mismo si aprender en una sección sirve para acertar en las demás, con al menos la mitad del acierto de dentro (descontado el azar).
- *Controles*: en líneas de en medio tomadas como primeras se cambió una parte de las palabras por otras de una lista. Con el 20 % cambiado, la regla dice «el mismo» el 85 % de las veces si la lista es común y nunca si cada sección
  tiene la suya; con el 10 %, solo el 10 %. Sin cambiar nada, nunca lo dice, y una sección suelta pasa por error entre el 0 y el 8 % de las veces.
- *Predicción*: al menos tres secciones de cinco lo tienen, también sin horcas; es el mismo; al unir las horcas el acierto baja, pero sigue por encima de 55.
- *Sello*: commit local `2451a05`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Palabras que se leen | Secciones con diferencia propia | Acierto dentro de la sección | Acierto de una sección a otra |
|:--|:--:|:--:|:--:|
| Todas | 5 de 5 | 77,9 | 71,4 |
| Con k, t, p y f unidas | 5 de 5 | 74,2 | 67,7 |
| Solo palabras sin esos signos | 4 de 5 | 62,9 | 60,0 |

**Las primeras líneas se reconocen por sus palabras, y lo aprendido en una sección sirve en las otras**, incluso del Voynich A al B. No es solo la «p»: sin ninguna palabra con k, t, p o f, la diferencia sigue. La sección que no llega
es el herbario B (59,0; p 0,037), con 63 párrafos.

No es raro en una lengua: en nueve textos reales el acierto va de 56 a 78, y en ocho de ellos con p < 0,01 (Plinio se queda en 0,015). Los dos escribas sin mensaje no lo tienen (49 y 52), porque nadie les ha puesto ese gesto.

*Añadido tras ver los datos*: entre las palabras que más distinguen a las primeras líneas están *shor* y *shol*, y entre las que faltan, *chol*, *chedy* y *cheey*. **Buena parte de la diferencia es que en la primera línea se escribe
más «sh» y menos «ch».**

| Palabras sin k, t, p ni f | Secciones con diferencia propia | Acierto dentro | Acierto de una sección a otra |
|:--|:--:|:--:|:--:|
| Tal cual | 4 de 5 | 62,9 | 60,0 |
| «sh» y «ch» leídas como iguales | 2 de 5 | 56,5 | 55,1 |
| Sin las palabras que llevan «sh» o «ch» | 0 de 5 | 51,3 | 55,0 |

De cada cien «ch» o «sh», son «sh» 34 en la primera línea y 27 en las de en medio (diferencia, 7,9; 95 %, 5,2 a 10,6). En las estrellas la diferencia no se distingue de cero (2,9; de −1,3 a 7,4); en las otras cuatro secciones va de 9
a 21 puntos. Y termina en seco: si se toma la segunda línea como si fuera la primera, no queda nada (48,4 leyendo todas las palabras). Así que lo que cambia parece más una **costumbre de escritura de la primera línea** (más «p» y «f»,
más «sh») que un vocabulario de encabezamiento. Queda un resto pequeño que no viene de esos signos: 55 de cada 100 de una sección a otra.

*Corrección (prueba 134)*: en las estrellas el efecto sí existe. Dando el mismo peso a todos los párrafos sube 6 puntos (95 %, 3 a 10) con todas las palabras y 20 (15 a 26) en las que no llevan «k», «t», «p» ni «f».

**Límite.** La prueba dice que las palabras son otras, no qué significan. No distingue entre un adorno del copista y unas palabras de apertura que lleven «sh» y «p» por otra razón. No se ha buscado si alguien describió antes lo de «sh».

### Centésima trigésima prueba: ¿cuánto relleno copiado necesita un cifrado para parecerse al Voynich, y se podría leer aún? (predicción registrada)

Script: [analisis/prueba_cifrado_relleno.py](analisis/prueba_cifrado_relleno.py). Semilla 20261330. Datos: `resultados/prueba_cifrado_relleno_prediccion.json`, `prueba_cifrado_relleno_calibracion.csv`, `prueba_cifrado_relleno.csv`, `_resumen.csv` y
`_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: el mejor cifrado de la 125 acierta 11,8 de 32 rasgos y un escriba sin mensaje, 25,1. Si entre las palabras cifradas se intercala relleno copiado, ¿cuánto hace falta para parecerse al Voynich, y se podría leer aún el mensaje?
- *Medida*: se escriben, en su orden, las palabras cifradas de un texto real, y entre ellas palabras copiadas y retocadas de lo que se tiene a la vista, con los mandos del escriba de la 110. Relleno: 0, 25, 50, 65, 80, 90 y 100 %. Dos
  cifrados: el *abreviado*, que eligió la 125 (tres letras por palabra, sin vocales de dentro y a veces con un signo sin valor), y el *completo*, con todas las letras.
- *Lectura*: un lector tiene la clave y un diccionario con todas las palabras del texto, pero no sabe qué es relleno. Se mide qué parte del mensaje recupera y qué parte de lo que lee es mensaje de verdad. Se puede leer si las dos llegan a
  la mitad.
- *Ajuste*: con cuatro textos se eligió el relleno que más rasgos acierta: el 80 % en los dos cifrados. Se comprueba con otros cinco textos, tres veces cada uno.
- *Predicción*: ninguno llega al corte (30 de 32); los dos ganan al menos cinco rasgos; el completo se puede leer y el abreviado no; los dos se quedan por debajo del escriba sin mensaje. La lectura y los 32 rasgos ya se habían visto en
  los textos de ajuste.
- *Sello*: commit local `4da8eb1`, antes de comprobar.

**Resultado. Se cumplen las cuatro predicciones.**

| Cifrado | Relleno | De 32 ajustados | De 8 de la 110 | De 8 de la línea | Mensaje que se recupera | De lo leído, es mensaje |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Abreviado | 0 % | 11,3 | 2,7 | 3,1 | 67 % | 65 % |
| Abreviado | 50 % | 14,1 | 2,3 | 4,5 | 68 % | 51 % |
| **Abreviado** | **80 %** | **18,5** | 1,6 | 4,3 | 69 % | 36 % |
| Abreviado | 100 % | 10,9 | 1,3 | 3,6 | – | – |
| Completo | 0 % | 8,4 | 1,7 | 3,6 | 100 % | 97 % |
| Completo | 50 % | 13,2 | 2,4 | 3,5 | 100 % | 81 % |
| **Completo** | **80 %** | **16,9** | 2,1 | 3,3 | 100 % | 64 % |
| Completo | 100 % | 11,1 | 1,1 | 3,5 | – | – |
| Corte del Voynich | | 30 | 7 | 8 | | |

**El relleno acerca el cifrado al Voynich, pero no basta.** Con cuatro turnos de copia por cada palabra del mensaje, el completo pasa de 8,4 a 16,9 rasgos: aparecen el enlace de las iniciales, las palabras largas juntas y el efecto de
línea. Siguen fuera, entre otros, el número de palabras distintas (unas 4.700; en el Voynich, de 2.160 a 3.110) y la variedad de letras. El escriba sin mensaje de la 110 da 25,1.

**Un mensaje así escondido se podría leer con la clave.** En el completo, con un 80 % de relleno, quien tuviera la clave recuperaría casi todo el mensaje, y casi dos tercios de lo que leyera serían mensaje. Solo un 19 % de las palabras
escritas lo llevaría. En los rasgos que nadie ajustó (los de las dos columnas de ocho) el relleno no mejora nada claro.

**Límite.** El lector de esta prueba lo tiene todo a favor: la clave exacta y un diccionario con las palabras del texto. Los mandos del relleno son los del escriba de la 110, no se han vuelto a ajustar para esta mezcla, así que otra mezcla
podría acercarse más. No se ha probado a descifrarlo sin la clave.

### Centésima trigésima primera prueba: ¿se puede corregir lo que aún le falla al escriba sin mensaje? (predicción registrada)

Script: [analisis/prueba_escriba_corregido.py](analisis/prueba_escriba_corregido.py). Semilla 20261331. Datos: `resultados/prueba_escriba_corregido_prediccion.json`, `prueba_escriba_corregido_calibracion.csv`, `prueba_escriba_corregido.csv`, `_resumen.csv`
y `_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: el escriba de la 124 usa demasiadas palabras distintas, con letras demasiado sueltas, y alarga la primera y la última palabra de la línea. ¿Se arregla sin estropear lo demás?
- *Dos gestos*: el **oído**, preferir entre las palabras que piensa las que suenan a lo ya escrito (según cada letra y las dos anteriores), y la **medida**, elegir para el borde de la línea una palabra rara de largo corriente.
- *Ajuste*: todos los mandos a la vez, con cuatro textos, sobre 37 rasgos: los 32 de la 105, los tres objetivos de la 124 y los dos largos. Catorce rasgos reservados que la búsqueda no mira: ocho de la 110 y seis de la línea.
- *Comprobación*: 24 ejecuciones con seis textos nuevos, y 12 sin cada gesto.
- *Predicción*: los cinco rasgos que fallaban quedan en su banda; acierta más de los 32 que el escriba de la 124, sin llegar a 30; no llega a los dos cortes de los reservados.
- *Sello*: commit local `6c68240`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Escriba sin mensaje | Fallos corregidos | De 32 ajustados | De 8 reservados de la 110 | De 6 reservados de la línea |
|:--|:--:|:--:|:--:|:--:|
| De la prueba 124 | 0 de 5 | 24,5 | 5,5 | 4,8 |
| Sin oído | 2 de 5 | 20,5 | 2,8 | 4,3 |
| Sin medida en los bordes | 1 de 5 | 24,4 | 5,2 | 4,8 |
| **Corregido** | **5 de 5** | **25,8** | 5,1 | 4,5 |
| Corte del Voynich | | 30 | 7 | 6 |

**Se corrigen los cinco fallos, pero el escriba no se parece más al Voynich en lo que nadie ajustó.** En los 14 rasgos reservados saca 9,6, y el de la 124 sacaba 10,3. Una ejecución de las 24 llega a los 30 rasgos ajustados; la media, no.

| Rasgo | Voynich (banda) | Escriba de la 124 | Corregido |
|:--|:--:|:--:|:--:|
| Palabras distintas, en 10.000 | 2.163 a 3.110 | 3.503 | 2.981 |
| Variedad de letras, sabiendo la anterior (bits) | 1,91 a 2,17 | 2,23 | 2,10 |
| Variedad de letras, sabiendo las dos anteriores (bits) | 1,30 a 1,45 | 1,53 | 1,44 |
| Largo de la primera palabra (desviaciones) | 0,17 a 0,40 | 0,64 | 0,34 |
| Largo de la última palabra (desviaciones) | −0,32 a 0,04 | 0,11 | −0,09 |

A cambio aparecen fallos nuevos: la variedad de letras sueltas queda corta (3,77; en el Voynich, de 3,83 a 3,89), las palabras de un solo uso son poco más largas que las comunes (1,1 letras; en el Voynich, de 1,4 a 1,8) y el enlace entre
las iniciales de líneas seguidas se debilita.

**Límite.** Los gestos los hemos puesto nosotros mirando lo que fallaba. Que cada arreglo abra otro fallo sugiere que a este tipo de escriba le falta algo, pero no demuestra que sea un mensaje: también puede ser un gesto que no hemos
imaginado. Los 14 reservados ya se habían medido en otros escribas.

### Centésima trigésima segunda prueba: ¿encaja el Voynich con un latín cifrado por sílabas, con un método que sí lo lee? (predicción registrada)

Script: [analisis/prueba_latin_silabas.py](analisis/prueba_latin_silabas.py). Semilla 20261332. Datos: `resultados/prueba_latin_silabas_prediccion.json`, `prueba_latin_silabas_calibracion.csv`, `_calibracion_resumen.csv`, `prueba_latin_silabas.csv` y
`_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: la 128 no pudo decir nada del latín por sílabas, porque solo leía el 20 % de su control. ¿Encaja el Voynich con un método que sí lo lea?
- *Qué fallaba*: las dos cosas. El modelo de latín se había aprendido con manuscritos llenos de abreviaturas, y la búsqueda se paraba lejos de la clave verdadera. Ahora se quitan las palabras abreviadas, se escriben igual u y v, i y j, y
  se dan 24.000 vueltas en vez de 600 con un programa unas quince veces más rápido. Todo se eligió con textos cifrados por nosotros.
- *Medida*: cuánto mejor encaja la mejor clave con el orden real de las palabras que con las palabras barajadas, en bits por sílaba.
- *Controles*: Descartes, que el modelo no ha visto, con una clave distinta de la usada al ajustar; y dos escribas sin mensaje. Con el tamaño del Voynich B se lee el 51 % de las palabras de Descartes, algo más de la mitad que se
  pedía, y la nota queda casi en la de la clave verdadera (0,724 y 0,728). Con el tamaño del A solo se lee el 35 %, así que **el A no se examina**.
- *Predicción*: el B no encaja y se queda por debajo de la tercera parte de la señal del control.
- *Sello*: commit local `338e60d`, antes de comprobar.

**Resultado. Se cumplen las dos predicciones.**

| Texto (23.000 palabras) | Ventaja del orden real (bits por sílaba) |
|:--|:--:|
| Descartes cifrado (control) | 0,322 |
| Hace falta para encajar | 0,161 |
| Escriba sin mensaje de la 78 | 0,095 |
| Escriba sin mensaje de la 110 | 0,091 |
| **Voynich B** | **0,048** |

**El Voynich B no se comporta como un latín cifrado por sílabas**: da menos señal que dos textos sin mensaje. Con esto quedan examinados los tres modelos que la 99 dejó pendientes: hebreo, italiano por sílabas y latín por sílabas.

**Límite.** El control se lee por poco (51 %; se pedía el 50 %), y el Voynich A sigue sin examinar. Solo vale para una pieza de palabra por sílaba, siempre la misma, y para un latín parecido al de César, Plinio y los manuscritos de CREMMA sin
abreviar. No descarta un latín muy abreviado ni otra forma de partir las palabras.

### Centésima trigésima tercera prueba: ¿cambian los dibujos del herbario siguiendo el orden de los pliegos? (predicción registrada)

Script: [analisis/prueba_orden_dibujos.py](analisis/prueba_orden_dibujos.py). Semilla 20261333. Datos: `resultados/prueba_orden_dibujos_prediccion.json`, `prueba_orden_dibujos_calibracion.csv` y `prueba_orden_dibujos.csv`. Usa rasgos ya medidos en las
pruebas 79, 80 y 87 y el orden de la 107.

**Antes de mirar.**
- *Pregunta*: la 107 sacó un orden posible de los pliegos solo de la forma de las palabras. El matiz de la tinta va con él (113) y el grosor del trazo no (118). ¿Y los dibujos?
- *Medida*: cuánto del puesto en ese orden explican la forma de las plantas (19 rasgos: raíz, hojas, flores, porte, borde, nervios, detalle) y la pintura (nueve rasgos: tono del verde, colores y parte pintada), resumidos en tres números
  cada juego. Son 21 pliegos.
- *Regla*: sí, si un juego da p < 0,025 repartiendo los pliegos al azar y p ≤ 0,10 repartiéndolos dentro de su cuadernillo.
- *Control*: se plantó en la mitad de los rasgos un cambio que sigue el orden. Si explica el 20 % de cada uno, se ve el 83 % de las veces en la forma y el 41 % en la pintura; si explica el 35 %, el 100 % y el 85 %. Sin cambio, el 1,5 %.
- *Predicción*: ninguno de los dos va con el orden.
- *Sello*: commit local `2a1ab05`, antes de comprobar.

**Resultado. Se cumplen las dos predicciones.**

| Dibujos y orden recuperado | Parte del puesto que explican | Lo que da el azar | p | p dentro del cuadernillo |
|:--|:--:|:--:|:--:|:--:|
| Forma de las plantas | 4 % | 15 % | 0,86 | 0,76 |
| Pintura | 24 % | 15 % | 0,18 | 0,11 |

**Los dibujos no cambian siguiendo ese orden.** Un cambio moderado de la forma se habría visto casi siempre. Con el orden que tiene hoy el libro tampoco se ve nada (p 0,65 y 0,95). De las cuatro cosas ajenas al texto que se han
cruzado con el orden de la 107, solo la tinta va con él: el trazo, la forma de los dibujos y la pintura, no.

**Límite.** Un cambio pequeño de la pintura pasaría sin verse más de la mitad de las veces. Los dibujos pudieron hacerse en otro momento que el texto, y entonces no tendrían por qué seguir su orden: la prueba no lo desmiente, solo deja
de apoyarlo.

## Pruebas 134 a 138: el «sh», el relleno sin clave, las mezclas, el Voynich A y la tinta de las mismas palabras (2026-12-24)

Propuestas y hechas el 2026-12-24 a partir de lo que quedó pendiente en la tanda anterior. No descargan nada.

### Centésima trigésima cuarta prueba: el «sh» de más en las primeras líneas, ¿es un adorno de «ch» o son otras palabras? (predicción registrada)

Scripts: [analisis/prueba_sh_primeras.py](analisis/prueba_sh_primeras.py) y, añadido después, [analisis/prueba_sh_primeras_adicional.py](analisis/prueba_sh_primeras_adicional.py). Semilla 20261334. Datos:
`resultados/prueba_sh_primeras_prediccion.json`, `_calibracion.csv`, `prueba_sh_primeras.csv`, `_marcos.csv`, `_adicional.csv` y `_adicional_sitios.csv`.

**Antes de mirar.**
- *Pregunta*: la 129 vio más «sh» y menos «ch» en las primeras líneas de párrafo. ¿Se escriben las mismas palabras con un trazo de más (*chol* → *shol*), o se ponen otras palabras, de las que ya llevan «sh»?
- *Medida*: dos pistas. Si es un adorno, el total de «ch» y «sh» por palabra no cambia, y los «sh» de más aparecen en palabras propias de «ch». Si son otras palabras, el total aumenta y aparecen en las de siempre de «sh».
  *Adorno* vale 1 en el primer caso y 0 en el segundo.
- *Corregido antes de sellar*: la primera medida (si cada palabra lleva más «sh» que antes) daba lo mismo en los dos casos. Y en las líneas de en medio pesaban más los párrafos largos; ahora todos pesan igual.
- *Controles*, con líneas de en medio tomadas como primeras y una subida de 8 puntos: con todas las palabras, reconoce el adorno el 92 % de las veces y las otras palabras el 87 %; sin «k», «t», «p» ni «f», el 76 % y el 41 %.
- *Predicción*: leyendo todas las palabras es un adorno; en las que no llevan «k», «t», «p» ni «f» el total no cambia; ni en el A ni en el B por separado sale «otras palabras».
- *Sello*: commit local `37be4b6`, antes de comprobar.

**Resultado. Se cumple una predicción de tres.**

| Palabras que se leen | Sube el «sh» (puntos) | «ch» y «sh» por palabra, primera línea entre las de en medio | Adorno (95 %) | Según la regla |
|:--|:--:|:--:|:--:|:--:|
| Todas | 11,5 | 1,22 (1,16 a 1,28) | −0,68 (−1,33 a −0,18) | Otras palabras |
| **Sin «k», «t», «p» ni «f»** | **25,2** | **1,04 (0,99 a 1,09)** | **0,83 (0,66 a 1,00)** | **Adorno** |
| Las mismas, solo Voynich A | 28,0 | 1,15 (1,06 a 1,24) | 0,59 (0,28 a 0,81) | Mezcla |
| Las mismas, solo Voynich B | 23,0 | 0,97 (0,90 a 1,04) | 0,98 (0,65 a 1,34) | Adorno |

**Con todas las palabras, la regla dice «otras palabras», y es verdad a medias.** El valor se sale de la escala porque en la primera línea entran además palabras con «p» seguida de «ch» (*opchedy*, *qopchedy*) que apenas salen en otras
líneas. Eso ya se sabía, y tapa lo que se buscaba.

**En las demás palabras parece un adorno.** El «sh» sube 25 puntos, mucho más de lo que dejaba ver la 129, sin que cambie el total: *shol* pasa del 24 % al 72 % frente a *chol*; *shor*, del 19 % al 53 %; *shedy*, del 41 % al 67 %. En el
Voynich A hay además algo de vocabulario propio.

*Añadido tras ver los datos*: con una subida de 25 puntos los controles sin «k», «t», «p» ni «f» reconocen el adorno siempre, y nunca llaman adorno a un cambio de palabras. Y el efecto se apaga a lo largo de la línea:

| Sitio | «sh» de cada cien «ch» o «sh» | Diferencia con las líneas tercera y siguientes (95 %) |
|:--|:--:|:--:|
| Primera línea, palabra 2 | 62 | 34 (28 a 41) |
| Primera línea, palabra 3 | 57 | 29 (21 a 36) |
| Primera línea, palabras 4 y 5 | 54 | 25 (19 a 31) |
| Primera línea, palabra 6 y siguientes | 46 | 18 (13 a 24) |
| Segunda línea | 30 | 1 (−2 a 5) |

Encaja con quien empieza el párrafo con letra de lujo y la va dejando. Si es así, *chol* y *shol* serían a veces la misma palabra. **Corrige una frase de la 129**: en las estrellas el efecto también existe (20 puntos, 15 a 26); allí
quedaba tapado por las palabras con «p» y por el peso de los párrafos largos.

**Límite.** El resultado del adorno sale de la lectura secundaria, no de la que se había sellado como principal. Que el total no cambie no demuestra que quien escribía tuviera las dos por la misma letra: unas palabras de apertura
emparejadas una a una con las de siempre darían lo mismo.

### Centésima trigésima quinta prueba: ¿habríamos leído, sin la clave, un mensaje cifrado y escondido entre relleno copiado? (predicción registrada)

Script: [analisis/prueba_relleno_sin_clave.py](analisis/prueba_relleno_sin_clave.py). Semilla 20261335 (la misma que las cuentas añadidas de la 129, que no comparten nada con esta). Datos: `resultados/prueba_relleno_sin_clave_prediccion.json`, `_calibracion.csv`, `_calibracion_resumen.csv`,
`prueba_relleno_sin_clave.csv` y `_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: la 130 vio que con la clave se leería un mensaje escondido entre un 80 % de palabras copiadas. ¿Y sin ella? Si nuestros métodos no lo ven, los resultados negativos valen menos.
- *Controles*: Descartes (latín) y Boccaccio (italiano) cifrados como en la 130, una pieza por letra según su sitio en la palabra, con un 0, 50, 80 y 90 % de relleno. Y dos escribas sin mensaje.
- *Método nuevo*: se sabe qué piezas se usan, pero no lo que vale cada una ni qué palabras son relleno. Se busca la clave que da palabras más parecidas a la lengua, sin que las que no encajan arrastren a las demás.
- *Medida que se puede tomar en el Voynich*: de las palabras distintas que salen, de cuatro a siete letras, cuántas están en la lengua.
- *Corregido antes de sellar*: la regla pedía 5 puntos más que el mayor de los escribas y dejaba fuera por poco el latín con un 80 % de relleno, que sí se lee. Ahora se pide la mitad del camino entre los dos.
- *Predicción*: ni el Voynich B ni el A parecen un mensaje.
- *Sello*: commit local `ddf2b15`, antes de mirar el Voynich.

**Resultado. Se cumplen las dos predicciones.**

| Texto | Mensaje que se lee, latín | Palabras de la lengua, latín | Mensaje que se lee, italiano | Palabras de la lengua, italiano |
|:--|:--:|:--:|:--:|:--:|
| Cifrado, sin relleno | 91 % | 37,6 % | 89 % | 65,3 % |
| Cifrado, 50 % de relleno | 89 % | 13,7 % | 89 % | 27,0 % |
| Cifrado, 80 % de relleno | 72 % | 7,5 % | 92 % | 19,8 % |
| Cifrado, 90 % de relleno | 0 % | 0,9 % | 0 % | 3,5 % |
| Hace falta para parecer un mensaje | | 5,2 % | | 13,6 % |
| Escriba sin mensaje de la 110 | | 1,6 % | | 7,3 % |
| Escriba sin mensaje de la 131 | | 2,8 % | | 5,8 % |
| **Voynich A** | | **2,8 %** | | **6,5 %** |
| **Voynich B** | | **2,6 %** | | **8,9 %** |

**Un mensaje así se leería sin la clave, aunque solo una palabra de cada cinco lo llevara.** El relleno estorba menos de lo que parece, porque copia palabras del propio mensaje. **El Voynich queda al nivel de los escribas sin
mensaje**, en las dos lenguas.

**El método de la 95 no lo habría visto.** Aquella prueba quitaba lo que parece copiado y miraba si quedaba orden de lengua. Aplicada a estos controles, con la mitad de relleno ya no queda ninguno (−0,03 y −0,01 bits). Su resultado negativo
no decía nada de este tipo de cifrado; el de ahora sí.

**Límite.** Vale para latín e italiano y para un cifrado sencillo: una pieza de uno a tres signos por letra, siempre la misma en cada sitio de la palabra. A quien ataca se le da la lista de piezas; en el Voynich se supone que son sus cadenas
más usadas, y con ellas se parten el 81 % de las palabras del B y el 83 % de las del A. Con un 90 % de relleno, con varias piezas por letra o con abreviaturas no se ha leído nada.

### Centésima trigésima sexta prueba: ¿hasta dónde llega la mejor mezcla de cifrado y relleno copiado? (predicción registrada)

Scripts: [analisis/prueba_cifrado_mezcla.py](analisis/prueba_cifrado_mezcla.py) y [analisis/busqueda_rasgos.py](analisis/busqueda_rasgos.py). Semilla 20261336. Datos: `resultados/prueba_cifrado_mezcla_prediccion.json`,
`_calibracion.csv`, `prueba_cifrado_mezcla.csv`, `_resumen.csv` y `_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: en la 130 el relleno copiaba con los mandos de otro escriba, sin ajustarlos, y la mezcla llegaba a 18,5 de 32 rasgos. ¿Hasta dónde llega si se ajusta todo a la vez?
- *Mezcla*: el cifrado de la 130 (quitar o no vocales, largo máximo, signo nulo), el relleno del escriba corregido de la 131 y la cantidad de relleno, entre el 30 y el 90 %, para que al menos una palabra de cada diez lleve mensaje.
- *Ajuste*: unas 700 mezclas con cuatro textos, sobre los 37 rasgos de la 131. Se comprueba con otros cinco textos, cinco veces cada uno. Catorce rasgos reservados.
- *Predicción*: mejora los 18,5 de la 130; se queda por debajo del escriba sin mensaje de la 131; no llega a los dos cortes de los reservados.
- *Sello*: commit local `519fd18`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones.**

| Texto | De 32 ajustados | De 8 reservados de la 110 | De 6 reservados de la línea | Palabras con mensaje |
|:--|:--:|:--:|:--:|:--:|
| **Mejor mezcla** | **20,4** | 3,8 | 4,3 | 24 % |
| La misma, sin relleno | 11,8 | 2,4 | 2,6 | 96 % |
| Solo su relleno | 16,3 | 1,7 | 4,2 | 2 % |
| Escriba sin mensaje de la 131 | 25,8 | 5,1 | 4,5 | 0 % |
| Corte del Voynich | 30 | 7 | 6 | |

**Ajustarlo todo a la vez gana dos rasgos y no cierra la distancia.** La mejor mezcla abrevia cada palabra a tres letras y copia tres de cada cuatro. Le falta sobre todo lo que en el Voynich une unas palabras con otras: las letras de
contacto, el enlace de las iniciales y las parejas de letras al final de palabra. Y tiene pocas palabras de un solo uso (57 %; en el Voynich, del 66 al 71 %).

Con la clave se recuperaría el 60 % del mensaje, pero solo el 31 % de lo leído sería mensaje: no se puede leer bien.

**Límite.** Es un solo tipo de cifrado, con una pieza fija por letra, y las palabras del mensaje no se eligen por su contacto con la anterior. El escriba de la 131 sí inventa palabras y esta mezcla no: parte de la diferencia puede venir de ahí.

### Centésima trigésima séptima prueba: ¿imita el escriba sin mensaje también el Voynich A, o solo el B? (predicción registrada)

Scripts: [analisis/prueba_escriba_a.py](analisis/prueba_escriba_a.py) y [analisis/busqueda_rasgos.py](analisis/busqueda_rasgos.py). Semilla 20261337. Datos: `resultados/prueba_escriba_a_prediccion.json`, `_calibracion.csv`,
`prueba_escriba_a.csv`, `_resumen.csv` y `_rasgos.csv`.

**Antes de mirar.**
- *Pregunta*: de la 105 a la 131, las bandas del Voynich juntaban un tramo del A y dos del B. Un escriba que cae en ellas puede no parecerse a ninguno de los dos. ¿Qué pasa si se separan?
- *Medida*: unas bandas centradas en el A y otras en el B, con la anchura de siempre. Corte: el 5 % más bajo de 40 muestras del Voynich B en sus propias bandas (31 de 32, 6 de 8 y 6 de 6).
- *Referencia*: el Voynich A acierta 26 de los 32 rasgos del B, y dos tramos del B aciertan 25 y 22 de los del A. Las bandas separan poco las dos mitades.
- *Corregido antes de sellar*: las primeras bandas eran tan estrechas que ni un tramo del B entraba en las del B. Se descartaron en el piloto.
- *Escribas*: el de la 131 tal cual, y otro ajustado al A con unas 850 combinaciones de mandos y las tablas de letras sacadas del A. Se comprueba con seis textos nuevos, 24 ejecuciones.
- *Predicción*: el de la 131 acierta menos del A que del B; ajustado al A acierta más que tal cual; aun así no llega a los tres cortes.
- *Sello*: commit local `12f5b5f`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de tres; falla la primera.**

| Escriba sin mensaje | Comparado con | De 32 ajustados | De 8 reservados de la 110 | De 6 reservados de la línea |
|:--|:--:|:--:|:--:|:--:|
| El de la 131, tal cual | Voynich A | 24,8 | 5,3 | 4,1 |
| El de la 131, tal cual | Voynich B | 24,0 | 4,5 | 4,2 |
| **Ajustado al A** | **Voynich A** | **25,2** | **5,6** | **2,5** |
| Ajustado al A | Voynich B | 24,9 | 4,6 | 3,9 |
| Corte | | 31 | 6 | 6 |

**El escriba se parece tanto al A como al B, y no imita a ninguno.** Se esperaba que se pareciera más al B, porque inventa palabras con tablas que lo imitan, y no es así.

**Ajustarlo al A apenas sirve**: gana medio rasgo de 32 y pierde más en los de la línea que nadie ajustó (de 4,1 a 2,5). En las 24 ejecuciones le fallan los mismos cuatro rasgos: las palabras de un solo uso son demasiado cortas, las de
uso medio se amontonan en pocas páginas, el final de la línea se distingue poco y la «k» y la «t» no se ordenan a lo largo de ella. Los dos primeros ya fallaban siempre sin ajustar.

**Límite.** Las palabras que inventa siguen saliendo de tablas que imitan al B. Los cortes se han medido solo con muestras del B, porque el A es más corto. Y estas bandas no distinguen bien el A del B: que el escriba saque lo mismo en los dos
no quiere decir que los dos se escribieran igual.

### Centésima trigésima octava prueba: la tinta de las mismas palabras en hojas distintas, ¿va con la costumbre de cada hoja? (predicción registrada)

Scripts: [analisis/prueba_tinta_mismas_palabras.py](analisis/prueba_tinta_mismas_palabras.py), [analisis/emparejar_fotos.py](analisis/emparejar_fotos.py) y, añadido después,
[analisis/prueba_tinta_mismas_palabras_adicional.py](analisis/prueba_tinta_mismas_palabras_adicional.py). Semilla 20261338. Datos: `resultados/prueba_tinta_mismas_palabras_prediccion.json`, `_parejas.csv`, `_calibracion.csv`,
`prueba_tinta_mismas_palabras.csv`, `_correlaciones.csv` y `_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la 100 vio que las hojas que prefieren unos signos a otros tienen también otra tinta (p 0,0045). Pero unos signos dejan más tinta que otros, y con el tono medio de la página no se podían separar las dos cosas.
- *Lo nuevo*: se empareja cada palabra medida en las fotos (prueba 127) con la de la transliteración, por su anchura, su altura y sus trazos altos, sin mirar la tinta. Quedan 639 palabras de 4.303. Con los textos de otras páginas salen
  unas 130, así que cerca de una de cada cinco puede estar mal; en una muestra de 32 vistas a ojo, eran correctas unas 28.
- *Medida*: la oscuridad de cada palabra, descontando lo que deja cada uno de sus signos, o comparando solo las mismas palabras. La tinta así medida se parece entre el recto y el verso (correlación 0,51 y 0,64).
- *Controles*: una tinta que solo depende de los signos no engaña a la prueba (5 % de falsos positivos). Una tinta de hoja que siga a las costumbres con correlación 0,7 se ve el 89 % de las veces; con 0,5, el 40 %.
- *Predicción*: no hay relación, ni con los mismos signos ni con las mismas palabras.
- *Sello*: commit local `f401792`, antes de comprobar.

**Resultado. Se cumplen las dos predicciones, pero la duda de la 100 sigue abierta.**

| Tinta de la hoja | Pliegos | Relación con las costumbres (suma de r²) | p |
|:--|:--:|:--:|:--:|
| Tal cual | 15 | 0,35 | 0,22 |
| Descontando los signos | 15 | 0,34 | 0,25 |
| Solo las mismas palabras | 13 | 0,39 | 0,26 |

*Añadido tras ver los datos*: solo quedan 15 de los 23 pliegos de la 100. En esos 15, la claridad de página que usó la 100 da casi lo mismo (0,49; p 0,17). Con las 4.303 manchas y los 23 pliegos, descontando la forma de cada una en vez de
sus signos, p 0,08.

**Descontar los signos casi no cambia la relación** (de 0,35 a 0,34), así que la explicación que parecía más sencilla, que era un efecto de los signos sobre la medida, no se sostiene. Pero la relación tampoco se confirma. De las seis
cuentas de la prueba solo una baja de 0,05 (las costumbres de una cara con la tinta de la otra, con las mismas palabras: p 0,04), y es la que menos potencia tenía.

**Límite.** Quince pliegos solo dejan ver relaciones fuertes. Para resolverlo harían falta más pliegos: las fotos a resolución completa de otras secciones, que hay que descargar.

## Pruebas 139 a 143: explicar es predecir. La cuenta entera en bits y un punto de parada (2026-12-24)

Hechas el 2026-12-24, tras parar las tandas de cinco. No descargan nada.

**Por qué se cambia de enfoque.** Las últimas tandas afinaban rasgos cada vez más pequeños, y cada prueba medía una cosa con su propia vara. Aquí se vuelve a un principio: explicar un texto es poder predecirlo. Un solo modelo intenta acertar
cada palabra y se cuenta en bits lo que cuesta. Cada cosa que sabemos del Voynich entra como un componente del modelo, y lo que ahorra dice cuánto explica. Lo que no ahorra nada, no explica nada.

**El modelo** ([analisis/capas.py](analisis/capas.py)). Cada palabra se predice con una mezcla de componentes. Los pesos de la mezcla dependen del sitio de la palabra (primera, segunda, del medio o última de la línea; primera línea del
párrafo o no) y se ajustan en unos pliegos para puntuar en otros: lo que se da es siempre **bits por palabra en pliegos que el modelo no ha visto**. Todo lo que mira atrás se queda dentro de la página.

| Capa | Escalón | Qué sabe |
|:--|:--|:--|
| Escritura | Palabras sueltas | Deletrea la palabra signo a signo con lo visto en otros pliegos, y conoce sus palabras y cuánto se usan |
| Escritura | + sitio en la línea | Lo mismo, según el sitio de la palabra en la línea |
| Escritura | + páginas vecinas | Las palabras de las páginas más cercanas |
| Escritura | + copia | Repetir la palabra anterior, una de las cuatro anteriores, la de encima, una de la página o dos seguidas de la página |
| Escritura | + retoque | Lo mismo cambiando, quitando o poniendo un signo, con una tabla de cambios que se aprende |
| Escritura | + forma de la anterior | El último signo y el largo de la palabra anterior |
| Identidad | + orden | Qué palabras son las tres anteriores |
| Identidad | + asunto | Qué palabras hay hasta 50 puestos atrás en la página |

La capa de escritura no necesita saber qué palabra es cada una, solo su forma. La de identidad sí. Un mensaje, si lo hay, tendría que dejar rastro en la segunda.

**Los tres bloques.** Para no mezclar manos ni secciones se miden tres bloques de una sola mano: las estrellas (mano 3; 10.361 palabras, 22 páginas, 6 pliegos), el herbario A (mano 1; 7.938 palabras, 95 páginas, 24 pliegos) y la sección
balneológica (mano 2; 6.226 palabras, 19 páginas, 5 pliegos). Son 24.525 de las 34.774 palabras que van en párrafos.

**Los controles** ([analisis/capas_controles.py](analisis/capas_controles.py)). Cada texto de control se coloca en el formato de cada bloque: las mismas páginas, con las mismas palabras por página, en los mismos pliegos. Son textos con mensaje
cifrado y relleno copiado (el generador de la prueba 130, con un cifrado completo y otro que abrevia, y con el 10, 20, 50 o 100 % de palabras con mensaje), relleno solo, los cuatro escribas sin mensaje (pruebas 78, 105, 110 y 131), el
galimatías de 38 voluntarios (Gaskell y Bowern), lengua sin cifrar y manuscritos latinos con sus líneas.

**La puerta anunciada, y que no se pasa.** Antes de empezar se dijo: «si la medida no distingue un 20 % de mensaje de ninguno, se abandona sin haber mirado el Voynich». La prueba 139 da que no lo distingue, y tampoco el 50 %. Se siguió
adelante porque el encargo era hacer los cinco pasos, pero con la consecuencia a la vista: esta medida solo puede descartar un mensaje que ocupe todas las palabras. Ninguna cifra de estas pruebas debe leerse como «cabe menos de un tanto
por ciento de mensaje».

### Centésima trigésima novena prueba: ¿distingue la medida nueva un texto con mensaje de uno sin mensaje? Solo con controles (predicción registrada)

Scripts: [analisis/prueba_vara_controles.py](analisis/prueba_vara_controles.py), [analisis/capas.py](analisis/capas.py) y [analisis/capas_controles.py](analisis/capas_controles.py). Semilla 20261339 (el mismo número que usaron las
cuentas añadidas de la prueba 134; no comparten nada más). Datos: `resultados/prueba_vara_controles_prediccion.json` (primer sello, que no se comprobó), `prueba_vara_controles_b_prediccion.json`, `prueba_vara_controles_calibracion.csv`,
`_calibracion_resumen.csv`, `prueba_vara_controles.csv` y `_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: ¿cuánta parte de un texto tiene que llevar mensaje para que el modelo lo note? Se contesta solo con textos hechos por nosotros, sin leer una palabra del Voynich.
- *Medida*: la **ganancia de orden**, los bits por palabra que se ahorran al añadir, sobre toda la capa de escritura, qué palabras son las tres anteriores. Se da un intervalo del 95 % volviendo a sortear páginas enteras.
- *Decidido en la calibración*: se pensaba medir orden y asunto juntos. El asunto sube también sin mensaje (0,08 bits en el galimatías de los voluntarios con el formato del herbario), así que la medida es solo el orden, y el asunto se da
  al lado. Para que el relleno copiado no pareciera orden se añadieron a la escritura la copia de dos palabras seguidas y la forma conjunta de la anterior.
- *Regla*: la medida distingue una parte de mensaje con un cifrado si, en los tres formatos, todos los textos con esa parte quedan por encima del mayor texto sin mensaje. La puerta anunciada era el 20 %.
- *Calibración*, con cuatro textos (147 ajustes): distingue el cifrado completo con el 100 y el 50 %, el cifrado que abrevia con el 100 % y la lengua sin cifrar. No distingue el 20 % con ningún cifrado.
- *Predicción*, para cinco textos nuevos, con semillas nuevas y otras seis lenguas: 1) distingue el cifrado completo con todas las palabras; 2) distingue la lengua sin cifrar; 3) no pasa la puerta del 20 %; 4) distingue el cifrado que abrevia
  con todas las palabras; 5) los cuatro escribas sin mensaje se quedan por debajo de 0,005 bits.
- *Sellos*: commits locales `1fb83bc` y `132f479`. El primero no llegó a comprobarse: el programa se paraba al leer como lengua sin cifrar dos de los textos nuevos (Descartes y Plinio), antes de escribir ningún resultado. Se corrigió esa
  lectura en `capas_controles.py` y la misma predicción se registró otra vez con otro nombre, sin tocar el primer sello. La calibración repetida tras el arreglo da el mismo archivo.

**Resultado. Se cumplen cuatro predicciones de cinco: la medida solo ve un mensaje que ocupe todas las palabras.** Ganancia de orden, en bits por palabra, de la menor a la mayor de cada grupo (213 ajustes).

| Textos | Cuántos | Formato de las estrellas | Formato del herbario A | Formato de la balneológica | Se distingue |
|:--|:--:|:--:|:--:|:--:|:--:|
| Escribas sin mensaje | 12 | −0,001 a 0,002 | −0,001 a 0,002 | −0,001 a 0,002 | – |
| Relleno copiado solo | 6 | 0,003 a 0,021 | 0,004 a 0,032 | 0,003 a 0,017 | – |
| Galimatías de voluntarios | 1 | 0,005 | 0,020 | 0,000 | – |
| **Mayor texto sin mensaje** | 19 | **0,021** | **0,032** | **0,017** | – |
| Cifrado completo, 20 % con mensaje | 5 | 0,001 a 0,002 | 0,000 a 0,003 | 0,001 a 0,003 | No |
| Cifrado completo, 50 % con mensaje | 5 | 0,001 a 0,039 | 0,004 a 0,036 | −0,001 a 0,037 | No (1 de 5) |
| Cifrado completo, 100 % con mensaje | 5 | 0,185 a 1,116 | 0,042 a 0,277 | 0,024 a 0,208 | **Sí** (5 de 5) |
| Cifrado que abrevia, 20 % con mensaje | 5 | −0,001 a 0,006 | 0,000 a 0,007 | 0,001 a 0,006 | No |
| Cifrado que abrevia, 50 % con mensaje | 5 | 0,000 a 0,005 | 0,000 a 0,005 | −0,002 a 0,001 | No |
| Cifrado que abrevia, 100 % con mensaje | 5 | 0,029 a 0,088 | 0,003 a 0,090 | 0,000 a 0,049 | No (5, 2 y 3 de 5) |
| Lengua sin cifrar y manuscritos | 12 | 0,028 a 0,527 | 0,033 a 0,684 | 0,019 a 0,509 | **Sí** (12 de 12) |

Falla la cuarta predicción: con el cifrado que abrevia, un mensaje en todas las palabras solo se distingue siempre en el formato de las estrellas. Y con la mitad de palabras con mensaje, que en la calibración se distinguía, con los textos
nuevos ya no: el relleno copiado da por sí solo hasta 0,03 bits de orden, más que un texto con un 20 % de mensaje. Los escribas sin mensaje no pasan de 0,0024.

**Límite.** Con unas 10.000 palabras un modelo aprende pocas parejas de palabras: incluso una lengua sin cifrar da a veces solo 0,02 bits. La medida es roma por el tamaño del texto, no solo por el método. Se ha probado un tipo de relleno
(que pone orden por su cuenta) y dos cifrados, con cinco textos por grupo. El galimatías tiene 10.032 palabras y no llena del todo el formato de las estrellas. Las voces del *Ars notoria* (392 palabras) son demasiado pocas para entrar.

### Centésima cuadragésima prueba: ¿qué explica la escritura del Voynich: el sitio en la línea, la copia o el retoque? (predicción registrada)

Scripts: [analisis/prueba_capa_escritura.py](analisis/prueba_capa_escritura.py), [analisis/capas.py](analisis/capas.py) y, añadido después, [analisis/prueba_capa_escritura_adicional.py](analisis/prueba_capa_escritura_adicional.py).
Semilla 20261340 (el mismo número que usaron las cuentas añadidas de la prueba 138; no comparten nada más). Datos: `resultados/prueba_capa_escritura_prediccion.json`, `prueba_capa_escritura.csv`, `_componentes.csv`, `_retoques.csv`,
`_resumen.csv` y `_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: de lo que sabemos de cómo se escribió el Voynich, ¿qué ahorra bits al acertar cada palabra, y cuánto? Es la primera vez que el modelo lee el manuscrito, y solo con la capa de escritura.
- *Referencias*: los mismos escalones en los textos de control de la prueba 139, en el formato de cada bloque.
- *Regla*: un escalón ahorra más que en un grupo de textos si supera al mayor de ese grupo en el mismo formato.
- *Predicción*: en los tres bloques, 1) el retoque ahorra más que en cualquier texto de lengua sin cifrar; 2) el sitio en la línea ahorra más que en los manuscritos latinos con sus líneas; 3) cambiar «ch» por «sh» y «k» por «t» están
  entre los cinco cambios de signo más frecuentes.
- *Lo ya visto*: los controles con todos sus escalones. Del Voynich, con este modelo, nada. De antes se sabía que «ch» y «sh» se reparten por costumbre de la hoja (prueba 94), que «sh» es en parte un adorno (prueba 134) y que «k» y «t»
  alternan.
- *Sello*: commit local `de94a99`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de tres: lo que más explica es el sitio en la línea, y copiar o retocar explica muy poco.** Bits por palabra que ahorra cada escalón, con su intervalo del 95 %.

| Bloque | Palabras sueltas | + sitio en la línea | + páginas vecinas | + copia | + retoque | + forma de la anterior | Queda |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Estrellas | 11,40 | 0,337 (0,296 a 0,374) | −0,002 | 0,042 (0,026 a 0,056) | 0,025 (0,016 a 0,033) | 0,048 (0,042 a 0,054) | 10,95 |
| Herbario A | 11,19 | 0,284 (0,261 a 0,306) | 0,001 | 0,015 (0,008 a 0,021) | 0,011 (0,002 a 0,022) | 0,014 (0,008 a 0,020) | 10,86 |
| Balneológica | 9,80 | 0,258 (0,233 a 0,282) | −0,001 | 0,044 (0,028 a 0,060) | 0,019 (0,005 a 0,034) | 0,063 (0,051 a 0,075) | 9,42 |

| Referencia, mismo formato | Estrellas | Herbario A | Balneológica |
|:--|:--:|:--:|:--:|
| Sitio en la línea, manuscritos latinos | 0,104 | 0,123 | 0,120 |
| Sitio en la línea, escribas sin mensaje | 0,08 a 0,23 | 0,07 a 0,21 | 0,07 a 0,23 |
| Copia, lengua sin cifrar | 0,15 a 1,14 | 0,05 a 0,59 | 0,14 a 1,41 |
| Copia, escribas sin mensaje | 0,26 a 0,92 | 0,18 a 0,80 | 0,25 a 1,01 |
| Retoque, lengua sin cifrar | 0,00 a 0,13 | 0,00 a 0,11 | 0,01 a 0,17 |
| Retoque, escribas sin mensaje | 0,10 a 0,28 | 0,06 a 0,27 | 0,09 a 0,32 |

Falla la primera predicción: el retoque ahorra menos que en el texto de lengua que más ahorra, contando los manuscritos (0,171, 0,108 y 0,191). La copia y el retoque juntos se quedan por debajo de lo que ahorra la copia sola en cualquier texto de lengua y en
cualquier escriba. El sitio en la línea ahorra más que en los manuscritos y más que en ningún escriba. Los cambios de un signo más frecuentes, sumando los dos sentidos, son en los tres bloques los mismos cuatro pares:

| Bloque | Primero | Segundo | Tercero | Cuarto | Quinto |
|:--|:--:|:--:|:--:|:--:|:--:|
| Estrellas | a ↔ o (26,9) | ch ↔ sh (26,6) | l ↔ r (24,4) | k ↔ t (14,0) | e ↔ o (13,7) |
| Herbario A | ch ↔ sh (23,0) | a ↔ o (22,3) | k ↔ t (21,9) | l ↔ r (15,3) | s ↔ y (7,8) |
| Balneológica | k ↔ t (21,6) | ch ↔ sh (20,2) | l ↔ r (17,8) | a ↔ o (13,1) | e ↔ o (5,1) |

Entre paréntesis, las veces que el modelo atribuye a cada cambio. Son pocas: en las estrellas, unos 430 retoques en 10.361 palabras.

*Añadido tras ver los datos*: dos comprobaciones con otro orden de escalones. Primero, la copia y el retoque se ponen antes que el sitio en la línea, por si el orden les quitaba mérito. Segundo, el primer escalón se parte en dos: deletrear
la palabra signo a signo, y conocerla de los otros pliegos (el vocabulario).

| Texto, formato de las estrellas | Solo deletrear | + vocabulario | + copia y retoque | + sitio en la línea | + forma de la anterior | Queda |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| **Voynich, estrellas** | 11,64 | 0,24 | 0,10 | 0,31 | 0,05 | 10,95 |
| **Voynich, herbario A** (su formato) | 11,40 | 0,21 | 0,05 | 0,26 | 0,01 | 10,86 |
| **Voynich, balneológica** (su formato) | 10,14 | 0,34 | 0,09 | 0,23 | 0,06 | 9,42 |
| Escribas sin mensaje (4) | 12,0 a 12,6 | 0,25 a 0,50 | 0,43 a 1,23 | 0,08 a 0,18 | 0,10 a 0,33 | 10,3 a 11,0 |
| Lengua sin cifrar (5) | 15,1 a 20,3 | 3,25 a 4,49 | 0,19 a 0,35 | 0,00 | 0,04 a 0,38 | 10,0 a 16,7 |
| Manuscritos latinos | 20,4 | 1,03 | 0,93 | 0,06 | 0,03 | 18,4 |
| Cifrado completo, todo mensaje (2) | 19,5 a 22,1 | 5,80 a 5,84 | 0,44 a 0,46 | 0,00 | 0,10 a 0,22 | 13,1 a 15,6 |

Las páginas vecinas, que ahorran menos de 0,05 bits, no se muestran. Con la copia delante sigue explicando poco: 0,10, 0,05 y 0,09 bits, menos que en cualquier texto de lengua de su formato y entre 4 y 24 veces menos que en los escribas. Y **el vocabulario pesa muy poco**: conocer las palabras de los otros
pliegos ahorra de 0,2 a 0,3 bits, cuando en una lengua ahorra de 2,8 a 4,5. Casi todo lo que distingue una palabra del Voynich de otra cabe en reglas de signos. En eso se parece a nuestros escribas, que se hicieron para imitarlo.

**Límite.** Que la copia ahorre poco no dice que no se copiara: dice que lo que añade sobre las reglas de signos y el sitio en la línea es poco, porque en el Voynich casi todas las palabras se parecen entre sí. El reparto entre escalones
depende del orden en que se añaden; por eso se dan dos. La cuenta añadida no estaba sellada. Y el cifrado completo es el único que se ha medido en ella: uno que abrevie daría palabras más regulares.

### Centésima cuadragésima primera prueba: ¿ayuda saber qué palabras van delante a acertar la siguiente? (predicción registrada)

Scripts: [analisis/prueba_cota_mensaje.py](analisis/prueba_cota_mensaje.py), [analisis/capas.py](analisis/capas.py) y, añadido después, [analisis/prueba_cota_mensaje_adicional.py](analisis/prueba_cota_mensaje_adicional.py).
Semilla 20261341. Datos: `resultados/prueba_cota_mensaje_prediccion.json`, `prueba_cota_mensaje.csv`, `_pares.csv`, `_resumen.csv` y `_adicional.csv`.

**Antes de mirar.**
- *Pregunta*: la ganancia de orden del Voynich, ¿dónde cae en la escala de la prueba 139?
- *Regla*: un bloque queda por debajo de un mensaje entero si el extremo superior de su intervalo no llega al menor texto con mensaje en todas las palabras (cifrado completo, lengua sin cifrar o manuscritos). Queda por encima de los
  escribas si supera al mayor de ellos. No se distingue de un texto sin mensaje si no supera al mayor texto sin mensaje.
- *Control*: el mismo bloque con las palabras barajadas dentro de cada línea, dejando la primera y la última en su sitio, cinco veces. No debe tener orden.
- *Predicción*: los tres bloques 1) quedan por debajo de un mensaje entero; 2) quedan por encima de los escribas, porque al Voynich le queda algo de orden que ellos no tienen; 3) no se distinguen de un texto sin mensaje.
- *Lo ya visto*: los controles de la 139 y la capa de escritura del Voynich (140). La capa de identidad no se había calculado nunca con el Voynich. Las pruebas 95 a 98 habían medido, con barajados, un orden pequeño pero no nulo.
- *Sello*: commit local `99ae799`, antes de comprobar.

**Resultado. Se cumplen dos predicciones de tres: la ganancia de orden es nula.** Bits por palabra.

| Bloque | Ganancia de orden (95 %) | Asunto (95 %) | Líneas barajadas, media y mayor | Mayor escriba | Mayor texto sin mensaje | Menor mensaje entero |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Estrellas | −0,0004 (−0,0016 a 0,0009) | 0,0000 (−0,0007 a 0,0007) | −0,0005 y 0,0002 | 0,0022 | 0,0208 | 0,0282 |
| Herbario A | 0,0016 (−0,0009 a 0,0040) | 0,0005 (−0,0003 a 0,0014) | −0,0005 y 0,0004 | 0,0024 | 0,0316 | 0,0327 |
| Balneológica | −0,0001 (−0,0014 a 0,0010) | −0,0004 (−0,0007 a −0,0001) | −0,0005 y 0,0005 | 0,0019 | 0,0169 | 0,0190 |

Falla la segunda predicción: al Voynich no le queda un orden que los escribas no tengan. Solo el herbario A queda por encima de sus propias líneas barajadas, y por muy poco. Los componentes de orden pesan en la mezcla alrededor del 1 %.
Para comparar, las medias de los controles en el formato de las estrellas: escribas 0,000; relleno solo 0,009; un 20 % de mensaje 0,002; un 50 %, 0,021; cifrado completo en todas las palabras, 0,316; cifrado que abrevia, 0,055; lengua sin
cifrar, 0,212.

*Añadido tras ver los datos*: cuántos textos de control de cada grupo tienen tan poco orden como el Voynich (igual o menos que el extremo superior de su intervalo).

| Textos de control | Estrellas | Herbario A | Balneológica |
|:--|:--:|:--:|:--:|
| Escribas sin mensaje | 9 de 12 | 12 de 12 | 9 de 12 |
| Relleno copiado solo | 0 de 6 | 1 de 6 | 0 de 6 |
| Cifrado completo, 20 % con mensaje | 1 de 5 | 5 de 5 | 1 de 5 |
| Cifrado completo, 50 % con mensaje | 0 de 5 | 1 de 5 | 1 de 5 |
| Cifrado completo, 100 % con mensaje | 0 de 5 | 0 de 5 | 0 de 5 |
| Cifrado que abrevia, 50 % con mensaje | 2 de 5 | 4 de 5 | 4 de 5 |
| Cifrado que abrevia, 100 % con mensaje | 0 de 5 | 1 de 5 | 1 de 5 |
| Lengua sin cifrar | 0 de 11 | 0 de 11 | 0 de 11 |
| Manuscritos latinos | 0 de 1 | 0 de 1 | 0 de 1 |

El Voynich tiene menos orden que casi todo nuestro relleno copiado. No es una cota para las mezclas: su relleno pone orden por su cuenta, y otro relleno daría otras cifras.

**Lo que se puede decir.** En los tres bloques queda descartado un mensaje que ocupe todas las palabras, en lengua sin cifrar o con un cifrado que conserve qué palabra es cada una. Un mensaje en la mitad de las palabras o menos, o con un
cifrado que abrevie, no se distingue con esta medida.

**Relación con las pruebas 95 a 98.** Aquellas veían algo de orden comparando con barajados. Aquí el orden se mide después de descontar el sitio en la línea, la copia y la forma de la palabra anterior, que no necesitan saber qué palabra es
cada una. Descontado eso, no queda nada en dos bloques y casi nada en el tercero.

**Límite.** El de la medida (prueba 139): unas 10.000 palabras por bloque y un modelo de parejas de palabras. Un orden que dependa de palabras lejanas, o de clases de palabras que no hemos sabido formar, no se vería. Y son tres bloques, no
todo el libro.

### Centésima cuadragésima segunda prueba: si «a» y «o», «ch» y «sh», «l» y «r», «k» y «t» fueran el mismo signo, ¿aparecería orden o un mensaje? (predicción registrada)

Scripts: [analisis/prueba_variantes_unidas.py](analisis/prueba_variantes_unidas.py) y [analisis/capas.py](analisis/capas.py); la lectura sin clave reutiliza el lector de la prueba 135. Semilla 20261342.
Datos: `resultados/prueba_variantes_unidas_prediccion.json`, `prueba_variantes_unidas_calibracion.csv`, `_calibracion_negativos.csv`, `prueba_variantes_unidas.csv`, `_positivo.csv`, `_negativos.csv`, `_lectura.csv` y `_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: si una misma palabra se escribe de varias maneras, el modelo la cuenta como varias y el orden se reparte y se pierde. Los cuatro cambios de signo más frecuentes (prueba 140) son los candidatos. ¿Aparece orden al leerlos
  como el mismo signo?
- *Control positivo*: en textos con mensaje se plantan dos pares de variantes al azar. La tabla de retoques tiene que ponerlos los primeros y, al unirlos, tiene que volver el orden perdido.
- *Control negativo*: los escribas y el relleno, con los cuatro pares unidos, dan el nuevo techo sin mensaje.
- *Regla*: unir descubre orden si la ganancia supera ese techo. La lectura sin clave de la prueba 135 parece un mensaje si la parte de palabras de diccionario llega al umbral sellado allí (5,2 % en latín y 13,6 % en italiano).
- *Calibración*: los pares plantados salen los primeros en 12 de 12 textos y se recupera todo el orden.
- *Predicción*: 1) el control positivo funciona con textos nuevos; 2) unir los pares no descubre orden en ningún bloque, ni por separado ni los cuatro juntos; 3) la lectura sin clave con los cuatro pares unidos no parece un mensaje.
- *Sello*: commit local `43ca36a`, antes de comprobar.

**Resultado. Se cumplen las tres predicciones: unir los signos que se intercambian no descubre nada.** Ganancia de orden tras unir, en bits por palabra.

| Se lee como el mismo signo | Estrellas | Herbario A | Balneológica |
|:--|:--:|:--:|:--:|
| Nada (prueba 141) | −0,0004 | 0,0016 | −0,0001 |
| «a» y «o» | −0,0004 | 0,0014 | −0,0009 |
| «ch» y «sh» | −0,0003 | 0,0004 | −0,0007 |
| «l» y «r» | 0,0008 | 0,0025 | 0,0001 |
| «k» y «t» | 0,0001 | 0,0019 | 0,0010 |
| **Los cuatro** (95 %) | **0,0033** (0,0011 a 0,0054) | **0,0027** (0,0004 a 0,0052) | **0,0014** (−0,0021 a 0,0045) |
| Techo sin mensaje, con los cuatro unidos | 0,0198 | 0,0326 | 0,0157 |
| Mayor escriba, con los cuatro unidos | 0,0020 | 0,0020 | 0,0027 |

Con los cuatro pares unidos, las estrellas y el herbario A quedan algo por encima de cero, y apenas por encima del mayor escriba, pero seis y doce veces por debajo del techo sin mensaje. Unirlos deja 2.128, 1.745 y 937 palabras distintas en lugar de 2.952,
2.426 y 1.390. En el control positivo, con 15 textos nuevos, los pares plantados salen los primeros en los 15; plantarlos deja entre el 11 y el 42 % del orden, y al unirlos se recupera todo.

| Lectura sin clave, cuatro pares unidos | Palabras de diccionario, latín | Italiano |
|:--|:--:|:--:|
| Hace falta para parecer un mensaje | 5,2 % | 13,6 % |
| Voynich A | 3,9 % | 8,7 % |
| Voynich B | 3,9 % | 10,0 % |
| Escriba sin mensaje de la 110 | 3,4 % | 9,2 % |
| Escriba sin mensaje de la 131 | 3,4 % | 12,5 % |

**Límite.** Solo se han unido cuatro pares, los que el modelo ve más. Unas variantes repartidas entre muchos signos, o que dependan del sitio de la palabra, no se han probado. El control positivo planta pares de signos al azar y uniformes,
más fáciles de encontrar que una costumbre de escriba.

### Centésima cuadragésima tercera prueba: ¿ve un predictor sin teoría algo que nuestro modelo no recoge? (predicción registrada)

Scripts: [analisis/prueba_techo_sin_teoria.py](analisis/prueba_techo_sin_teoria.py), [analisis/capas.py](analisis/capas.py) y [analisis/capas_controles.py](analisis/capas_controles.py). Semilla 20261343.
Datos: `resultados/prueba_techo_sin_teoria_prediccion.json`, `prueba_techo_sin_teoria_calibracion.csv`, `prueba_techo_sin_teoria.csv`, `_donde.csv` y `_resumen.csv`.

**Antes de mirar.**
- *Pregunta*: nuestro modelo solo ve lo que hemos pensado ponerle. ¿Se nos escapa algo? Se le enfrenta un predictor que no sabe qué es una palabra, una copia ni un retoque.
- *El predictor sin teoría*: lee el texto signo a signo y apuesta por el siguiente mirando los signos de antes, de ninguno a ocho, cruzando palabras y líneas. Lleva dos cuentas, la de los demás pliegos y la de la página que va leyendo, y
  pesa cada una por lo que va acertando. Es el esquema de los compresores de texto. Sabe lo mismo que el modelo (el sitio de cada palabra) y se le cobra lo mismo: bits por palabra en pliegos que no ha contado.
- *Medida*: el **hueco**, los bits por palabra de nuestro modelo menos los del predictor. Si es positivo, el predictor ve algo que el modelo no recoge.
- *Regla*: al Voynich se le escapa algo si su hueco es mayor que el mayor hueco de los textos de control de su formato.
- *Calibración*, con los textos de control de la 139 (108 ajustes): el hueco va de −2,1 a +1,6. Nuestro modelo gana por mucho en los escribas (de −1,0 a −0,3) y en el relleno, que están hechos de copia. El predictor gana en el galimatías (de 0,7
  a 1,6) y en los manuscritos (de 0,6 a 0,9). En la calibración se corrigió un fallo que dejaba al predictor ver la respuesta al empezar cada página, y se le dejó pesar aparte los contextos que se salen de la palabra.
- *Al lado*, sin regla: lo que gana el predictor por mirar más allá de la palabra que escribe. En la calibración no separa los textos con mensaje de los que no lo tienen, y no decide nada.
- *Predicción*: 1) al Voynich no se le escapa nada, en ningún bloque; 2) en los tres bloques su hueco es mayor que el de todos los escribas sin mensaje: tiene menos copia de la que nuestro modelo sabe aprovechar.
- *Sello*: commit local `2bfb23b`, antes de comprobar.

**Resultado. Se cumplen las dos predicciones: los dos modelos aciertan lo mismo.** Bits por palabra.

| Bloque | Nuestro modelo | Predictor sin teoría | Hueco (95 %) | Hueco en los escribas | Mayor hueco de los controles | Gana por mirar fuera de la palabra (95 %) |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| Estrellas | 10,948 | 10,865 | 0,083 (0,027 a 0,142) | −0,91 a −0,36 | 1,17 | 0,006 (−0,035 a 0,046) |
| Herbario A | 10,861 | 10,913 | −0,052 (−0,094 a −0,008) | −0,89 a −0,32 | 0,79 | −0,091 (−0,118 a −0,067) |
| Balneológica | 9,419 | 9,509 | −0,090 (−0,160 a −0,027) | −0,96 a −0,31 | 1,64 | −0,045 (−0,088 a −0,006) |

Dos modelos hechos con ideas distintas se quedan a menos de 0,1 bits uno de otro, un 1 % del total. En las estrellas el predictor gana 0,08 bits: acierta mejor las palabras del medio de la línea (0,17) y la primera (0,20), y peor la
última (−0,67). En los tres bloques acierta algo mejor las palabras que están en otros pliegos y peor las que no. Mirar los signos de las palabras de antes no le sirve: no gana nada en las estrellas y pierde en los otros dos bloques.

**Límite.** La regla es holgada: el mayor hueco de los controles sale del galimatías y de la lengua sin cifrar, donde el predictor aprende letras que nuestro modelo no mira. Un predictor con más memoria, o de otro tipo, podría ver algo que
este no ve. Que los dos empaten no dice que no haya más estructura: dice que ninguno de los dos la encuentra.

### Punto de parada: la cuenta entera y qué reconsiderar

**Quién y dónde.** Esta revisión y las pruebas 139 a 143 se han hecho con Claude Fable 5.2 Extra (Anthropic); las 138 pruebas anteriores, con Claude Opus 5.5 y 5.6. Los seis commits que sellan sus predicciones llevan la firma de
Claude Opus 5.6 porque la escribe, fija, el script que sella; se hicieron con Fable 5.2 Extra y no se reescriben, para no tocar los sellos. En los README y en los informes HTML el punto de parada tiene apartado propio, «Punto de parada y
revisión», separado de las tandas de pruebas y con un aviso al principio. Allí está también, hipótesis por hipótesis, lo que se ha probado y no encaja y lo que sigue abierto (apartado añadido el 2026-12-24, después de publicar la v143).

**La cuenta.** Bits por palabra, con el orden de escalones de la cuenta añadida a la prueba 140. Las dos últimas columnas son controles con el formato de las estrellas.

| Lo que se sabe al acertar cada palabra | Estrellas | Herbario A | Balneológica | Latín sin cifrar (Descartes) | Escriba sin mensaje (131) |
|:--|:--:|:--:|:--:|:--:|:--:|
| Solo las reglas de signos dentro de la palabra | 11,64 | 11,40 | 10,14 | 17,57 | 12,02 |
| + el vocabulario de los otros pliegos | −0,24 | −0,21 | −0,34 | −4,00 | −0,29 |
| + copiar o retocar lo escrito en la página | −0,10 | −0,05 | −0,09 | −0,33 | −0,43 |
| + el sitio en la línea | −0,31 | −0,26 | −0,23 | 0,00 | −0,18 |
| + las páginas vecinas | 0,00 | 0,00 | 0,00 | −0,02 | 0,00 |
| + la forma de la palabra anterior | −0,05 | −0,01 | −0,06 | −0,16 | −0,10 |
| + qué palabras van delante | 0,000 | −0,002 | 0,000 | −0,152 | 0,000 |
| + de qué trata la página | 0,000 | −0,001 | 0,000 | −0,007 | 0,000 |
| **Queda sin explicar** | **10,95** | **10,86** | **9,42** | 12,90 | 11,02 |
| Predictor sin teoría | 10,87 | 10,91 | 9,51 | 12,59 | 11,43 |

Todo lo que sabemos, aparte de las reglas de signos, ahorra el 6, el 5 y el 7 % de los bits. En el latín de control, el 27 %; en el escriba, el 8 %.

**Qué dicen las 143 pruebas, vistas desde aquí.**
- *Lo que el texto dice de sí mismo ya está casi todo medido.* La información está en qué palabra bien formada se elige en cada sitio. Esa elección depende del sitio en la línea y muy poco de lo demás; de las palabras de antes, nada.
- *Con las cuentas del texto solas no se puede decidir si hay mensaje.* Elegir palabras al azar dentro de las reglas y cifrar bien un mensaje dan los mismos números. Se han descartado formas concretas de mensaje (una lengua sin cifrar, la
  sustitución, los cifrados verbosos y por sílabas, letra a letra con relleno, un mensaje en todas las palabras) y formas concretas de texto sin mensaje (copiar y retocar, como nuestros escribas).
- *Los escribas sin mensaje no son el Voynich.* Imitan muchos rasgos (pruebas 78 a 137), pero están hechos de copia y retoque. Nuestro modelo los explica a ellos entre 0,3 y 1 bit mejor que el predictor sin teoría, y al Voynich no.
- *Seguir con pruebas pequeñas rinde poco.* Lo que falta por explicar no está en el orden de las palabras ni en la página: está dentro de la palabra y en la línea.

**Caminos para elegir.** No se ha empezado ninguno.
- Buscar el procedimiento más corto que fabrique palabras con esas reglas y esa variedad sin copiar: una tabla, una rejilla o una cuenta. Si existe y es sencillo, es la mejor explicación de un texto sin mensaje; si no, el mejor indicio de
  lo contrario. Se puede medir con la misma cuenta: los bits que deja sin explicar.
- Estudiar la línea como unidad de trabajo: es lo que más explica (el sitio, las iniciales enlazadas, el adorno de la primera línea).
- Volver a lo que está fuera del texto: etiquetas, dibujos, tinta y pliegos. Hasta ahora solo la tinta y los pliegos van con el texto.
- Parar aquí y dejar el repositorio como registro de lo descartado.

## Siguientes pasos posibles

- **Punto de parada tras la prueba 143.** Antes de seguir con la lista de abajo hay que elegir camino: buscar un procedimiento que fabrique las palabras sin copiar, estudiar la línea como unidad de trabajo, volver a lo que está fuera
  del texto, o parar. Está explicado al final de las pruebas 139 a 143.
- Si se sigue con el modelo de capas: medir con él el resto del libro (otras manos y secciones), probar un orden entre clases de palabras en vez de entre palabras, y un relleno que no ponga orden por su cuenta para acotar mensajes
  parciales.
- Otras lenguas (ladino, friulano o franco-provenzal medievales): no se han encontrado textos libres y extensos ya
  transcritos; quedaría la Biblia de Ferrara (1553, ladino) en escaneo, con permiso de descarga.
- Buscar qué le falta al escriba sin mensaje: corregir lo que fallaba (131) no mejora los rasgos que no se ajustan. Quedan la variedad de letras, el largo de las palabras de un solo uso y el enlace de las iniciales.
- Repetir la relación entre el orden de los pliegos y la tinta (prueba 113) en otra sección, con permiso de descarga para las fotos. En el herbario no la confirman ni el trazo (118) ni los dibujos (133).
- Repetir la tinta y el texto por pliegos (prueba 91) en otras secciones, con permiso de descarga: con más pliegos se podría ver si la
  forma de las palabras cambia con la sesión (p 0,0535 con 21 pliegos).
- Usar el detector de calcos (prueba 92) en las demás secciones y en los cambios de cuadernillo, con permiso de descarga: los contactos entre
  páginas hoy separadas señalarían un orden anterior. En el herbario no aparecen dentro del cuadernillo.
- Medir otras palabras inventadas para recitar o hablar: ensalmos, más voces mágicas o glosolalia transcrita, con permiso de descarga. Las del *Ars notoria* juntan palabras largas con largas como el Voynich (117),
  y son solo 392. Faltan también recetas y tablas.
- Leer sin la clave cifrados menos sencillos que los de la 135: varias piezas por letra, abreviaturas o más de un 80 % de relleno.
- Ajustar un cifrado con relleno que además invente palabras y elija las del mensaje por su contacto con la anterior: es lo que le falta a la mezcla de la 136.
- Leer el control de latín por sílabas con el tamaño del Voynich A (132: solo se lee el 35 %).
- Repetir la tinta de las mismas palabras (138) con más pliegos, con permiso de descarga para fotos a resolución completa: con 15 solo se ven relaciones fuertes.
- El orden de dibujo, escritura y pintura (propuesta 2 de Astra_6.3) queda cerrado con estas fotos (prueba 93). Solo se retomaría con
  microscopio, luz rasante o imágenes multiespectrales; las páginas por las que empezar son 4r, 24r, 49r y 87v.
- Ver qué cambia en otras pruebas si «sh» y «ch» se leen como la misma letra en las primeras líneas (134).
- Relacionar las etiquetas del zodíaco con nombres de estrellas. Con las plantas identificadas no hay señal (prueba 101).
- Repetir el color por pliegos (prueba 87) en páginas no usadas, como la farmacia o las estrellas, con permiso de descarga, y hacer
  la versión de la prueba 82 con observadores humanos que proponía Astra_6.3.
- Propuesta 2 de Astra_6.3 (farmacia como índice del herbario): inviable con las correspondencias conocidas (ver el
  recuento previo). Solo tendría sentido con una lista nueva de unas 80 correspondencias hechas a ciegas.
- Propuesta 3 de Astra_6.3 (errores de copia con otros herbarios): antes, probar el método con herbarios de parentesco
  conocido.

## Organización y comprobación (2026-12-21)

Cambios de organización tras comparar con el repositorio público de A. Bouchard (alxbouchard/voynich-research). Solo
se leyeron su texto y su lista de archivos; su código no tiene licencia y no se ejecutó ni se copió.

- **Índice de pruebas**: [docs/pruebas.csv](docs/pruebas.csv), una fila por prueba con título y veredicto en español e
  inglés, fecha, scripts, semillas, archivos de resultados, predicción registrada, orden para repetirla, apartado de
  este registro y enlace a cada informe HTML. Lo escribe
  [analisis/construir_indice_pruebas.py](analisis/construir_indice_pruebas.py) a partir de este registro, de las tablas
  de los README y de los informes HTML; se vuelve a ejecutar tras cada prueba.
- **Huellas de los resultados**: `resultados/SHA256SUMS`, en el formato de `shasum -a 256`, se rehace al cerrar cada
  tanda publicada. [analisis/verificar_resultados.py](analisis/verificar_resultados.py) comprueba una copia
  (`comprobar`) y repite pruebas en una carpeta temporal sin tocar el proyecto (`repetir 70 71`), comparando cada
  archivo con su huella.
- **Predicciones selladas**: [analisis/sellar_prediccion.py](analisis/sellar_prediccion.py) guarda la huella de la
  predicción en `resultados/PREDICCIONES_SELLADAS.tsv` y hace un commit local que solo contiene la predicción, antes de
  comprobarla. Las cuatro predicciones anteriores (pruebas 51, 55, 60 y 67) constan en el registro como **sin sello
  previo**: llegaron a git en el mismo commit que sus resultados, así que git no demuestra que fueran antes; su
  orden solo lo respaldan la fecha escrita en cada archivo y la huella del script que guardan, que coincide con la
  copia del script al registrar. El repositorio es público desde el 2026-12-21, pero la fecha de un commit la pone
  quien lo hace: lo que prueba el sello es el orden en el historial (sello antes que resultados) y la huella del archivo.
- **Versiones fijas**: cada tanda publicada lleva una etiqueta de git (`v71` para el commit 2bdd1bf; luego `v81`…).

**Repetición de 45 pruebas (2026-12-21).** Con `verificar_resultados.py . repetir`, en una copia aparte, se repitieron
las pruebas 1, 3, 6, 7, 17, 18, 21, 23-35, 37-49, 51, 55, 56, 59, 61, 62, 64-66, 68, 70 y 71 (las 57-58 y 63 salen del
mismo script que la 56 y la 62).

| Resultado | Pruebas |
|:--|:--|
| Idénticas byte a byte | 1, 3, 6, 7, 30, 39, 40, 43, 44, 45, 47, 49, 51, 55, 56, 59, 61, 62, 64, 65, 66, 68, 70, 71 |
| Iguales salvo la última cifra decimal (diferencia relativa ≤ 10⁻¹⁵) | 17, 18, 21, 24-29, 31-35, 37, 38, 42, 46, 48 |
| Distintas | 23 y 41 |

Las dos clases de diferencia tienen la misma causa: algunos scripts recorren conjuntos de palabras o signos, cuyo
orden cambia en cada ejecución de Python (PYTHONHASHSEED). Casi siempre solo mueve la última cifra de una suma, pero en
las pruebas 23 y 41 el orden decide sorteos. Con el mismo PYTHONHASHSEED se repiten idénticas; la semilla de la
ejecución publicada no se guardó, así que no se pueden repetir byte a byte. Con seis semillas distintas:

| Prueba | Cifra | Publicada | Con seis semillas | ¿Cambia el veredicto? |
|:--:|:--|:--:|:--:|:--:|
| 23 | p, misma lengua y distinto cuadernillo, nulo dentro de lengua y escriba | 0,303 | 0,279 a 0,297 | No |
| 23 | p, todas las parejas, nulo dentro de la lengua | 0,010 | 0,009 a 0,010 | No |
| 41 | K3L, contacto (bits), César, primera réplica | 0,151 | 0,107 a 0,138 | No |
| 41 | K3L, vocabulario, César, primera réplica | 4.064 | 4.071 a 4.119 | No |

Solo cambian las seis filas K3L de la prueba 41 y cinco filas de la 23 (en tres de ellas, la p). Las tablas publicadas se dejan como están. No se
repitieron en esta pasada las pruebas lentas (2, 4, 5, 8-16, 19, 20, 22, 36, 50, 52-54, 60, 67 y 69); la 4 ya se repitió
idéntica el 2026-12-10. Desde la prueba 72, los scripts recorren los conjuntos ordenados (`sorted`) antes de sortear.

### Cómo se escribe cada prueba nueva (desde la 72)

Cada apartado de prueba lleva, además de script, semilla y datos, tres bloques fijos:

1. **Antes de mirar**: la pregunta; la predicción o el resultado esperado de cada hipótesis; qué resultado la
   refutaría; el control positivo (un caso donde se sabe que el efecto existe, para medir la potencia); lo que ya se
   había visto de esos datos; cuántas comparaciones se hacen y cómo se corrigen. Si hay predicción registrada, el
   commit del sello.
2. **Resultado**: tablas y cifras leídas de los CSV finales, y lo añadido después de ver los datos, marcado como tal.
3. **Límite**: lo que la prueba no puede distinguir.

## Reproducir

```bash
python3 -I analisis/voynich_analisis.py .
```

Semilla fija 20261209. Tarda unos 3 segundos.

```bash
python3 -I analisis/hipotesis_verbosa.py .
python3 -I analisis/resumen_verbosa.py .
```

```bash
python3 -I analisis/preparar_aleman_medieval.py .
python3 -I analisis/preparar_romance_medieval.py .
python3 -I analisis/preparar_hebreo_medieval.py .
python3 -I analisis/preparar_arabe_medieval.py .
python3 -I analisis/preparar_catalan_medieval.py .
python3 -I analisis/preparar_norte_italia_medieval.py .
python3 -I analisis/preparar_alpino_medieval.py .
python3 -I analisis/hipotesis_sin_significado.py .
python3 -I analisis/hipotesis_silabas.py .
python3 -I analisis/hipotesis_autocopia.py .
python3 -I analisis/prueba_etiquetas.py .
python3 -I analisis/prueba_alternativas.py .
python3 -I analisis/hipotesis_verbosa.py . alemán_medieval
python3 -I analisis/hipotesis_verbosa.py . occitano_medieval
python3 -I analisis/hipotesis_verbosa.py . italiano_medieval
python3 -I analisis/hipotesis_verbosa.py . hebreo_medieval
python3 -I analisis/hipotesis_verbosa.py . arabe_medieval
python3 -I analisis/hipotesis_verbosa.py . catalan_medieval
python3 -I analisis/hipotesis_verbosa.py . norte_italia_medieval
python3 -I analisis/hipotesis_verbosa.py . aleman_alpino
python3 -I analisis/hipotesis_verbosa.py . romanche_alpino
python3 -I analisis/prueba_hebreo_prefijos.py .
python3 -I analisis/prueba_verbosa_nulo_autocopia.py .
python3 -I analisis/prueba_alpino_diccionario_estricto.py .
python3 -I analisis/preparar_turco_anatolio.py .
python3 -I analisis/hipotesis_verbosa.py . turco_anatolio
python3 -I analisis/prueba_alpino_diccionario_estricto.py . turco_anatolio
python3 -I analisis/prueba_turco_aciertos.py .
python3 -I analisis/prueba_voynich_barajado.py .
python3 -I analisis/preparar_persa_chagatai.py .
python3 -I analisis/hipotesis_verbosa.py . persa_medieval
python3 -I analisis/hipotesis_verbosa.py . chagatai
python3 -I analisis/prueba_alpino_diccionario_estricto.py . persa_medieval,chagatai
python3 -I analisis/hipotesis_sin_significado.py .
python3 -I analisis/prueba_escribas.py .
python3 -I analisis/prueba_copiadora_linea.py .
python3 -I analisis/prueba_clave_apartada.py .
python3 -I analisis/prueba_voynich_barajado.py . arabe_medieval
python3 -I analisis/prueba_voynich_barajado.py . aleman_alpino
python3 -I analisis/prueba_voynich_barajado.py . catalan_medieval
python3 -I analisis/prueba_transliteraciones.py .
python3 -I analisis/prueba_dibujos.py .
python3 -I analisis/prueba_generador_bouchard.py .
python3 -I analisis/prueba_pares_repetidos.py .
python3 -I analisis/prueba_espacios_falsos.py .
python3 -I analisis/prueba_generador_combinado.py .
python3 -I analisis/prueba_lineas.py .
python3 -I analisis/prueba_naibbe.py .
python3 -I analisis/prueba_latin_abreviado.py .
python3 -I analisis/prueba_zodiaco.py .
python3 -I analisis/prueba_clave_por_linea.py .
python3 -I analisis/prueba_autoclave_autocopia.py .
python3 -I analisis/prueba_entradas_cortas.py .
python3 -I analisis/prueba_mecanismos_escriba.py .
python3 -I analisis/prueba_galimatias_humano.py .
python3 -I analisis/prueba_tablero_busqueda.py .
python3 -I analisis/prueba_dos_claves.py .
python3 -I analisis/prueba_linea_por_palabra.py .
python3 -I analisis/prueba_acrostico.py .
python3 -I analisis/prueba_registros.py .
python3 -I analisis/prueba_nomenclator.py .
python3 -I analisis/prueba_numeros.py .
python3 -I analisis/prueba_tinta.py .
python3 -I analisis/prueba_lenguas_inventadas.py .
python3 -I analisis/prueba_chino_tonos.py .   # usa pypinyin desde datos/raw/pypinyin/extraido
python3 -I analisis/prueba_iniciales_secciones.py .
python3 -I analisis/prueba_escriba_secciones.py .
python3 -I analisis/prueba_tinta_palabras.py .   # necesita datos/raw/beinecke/herbario_2000
python3 -I analisis/prueba_tinta_palabras_emparejada.py .   # prueba 49, corrección, 1 segundo
python3 -I analisis/prueba_alternancia_iniciales.py .   # unos 3 minutos
python3 -I analisis/prueba_sustitutos_comunes.py . compartir   # segundos
python3 -I analisis/prueba_sustitutos_comunes.py . comprobar   # 2 minutos; usa la predicción ya registrada
python3 -I analisis/prueba_iniciales_robustez.py .              # pruebas 52-54, unos 3 minutos
VOYNICH_BARAJADO_ANTERIOR=1 python3 -I analisis/prueba_tabla_todas_lineas.py . comprobar   # prueba 55 tal como se registró, 1,5 minutos
# (las pruebas 47-51 y 55 se publicaron con el barajado anterior: para repetirlas exactas, la misma variable de entorno)
python3 -I analisis/prueba_margen_vertical.py .                 # pruebas 56-58, 1 minuto
python3 -I analisis/prueba_barajado_sin_autopareja.py .         # prueba 59, 40 segundos
python3 -I analisis/prueba_reglas_combinadas.py . comprobar     # prueba 60, 2 minutos; predicción ya registrada
python3 -I analisis/prueba_origen_tabla.py .                    # prueba 61, 6 segundos
python3 -I analisis/prueba_lineas_reales.py .                   # pruebas 62-63, 22 segundos
python3 -I analisis/prueba_cadena_margen.py .                   # prueba 64, 5 segundos
python3 -I analisis/prueba_tinta_margen.py .                    # prueba 65, 2 segundos
python3 -I analisis/prueba_etiquetas_anillos.py .               # prueba 66, 1 segundo
python3 -I analisis/prueba_ajuste_reglas.py . comprobar         # prueba 67, 3 minutos; predicción ya registrada
python3 -I analisis/prueba_forma_tabla.py .                     # prueba 68, 1,5 minutos
python3 -I analisis/prueba_columna_mensaje.py .                 # prueba 69, 7 minutos
python3 -I analisis/prueba_tabla_escriba2.py .                  # prueba 70, 1 minuto
python3 -I analisis/prueba_signos_embudo.py .                   # prueba 71, 11 segundos
python3 -I analisis/prueba_tabla_estrellas.py . comprobar       # prueba 72, 1 minuto; predicción ya sellada (commit 8b294ad)
python3 -I analisis/prueba_final_anterior.py .                  # prueba 73, 14 segundos
python3 -I analisis/prueba_lineas_q.py .                        # prueba 74, 15 segundos
python3 -I analisis/prueba_segunda_linea.py .                   # prueba 75, 40 segundos
python3 -I analisis/prueba_deriva_tabla.py .                    # prueba 76, 20 segundos
python3 -I analisis/prueba_alpino_diccionario_estricto.py . latín   # prueba 77: igual con italiano, alemán, alemán_medieval, occitano_medieval,
#   italiano_medieval, hebreo_medieval, arabe_medieval, catalan_medieval y norte_italia_medieval (7-8 minutos cada una)
python3 -I analisis/prueba_aciertos_longitud.py . alemán_medieval  # prueba 77: igual con occitano_medieval, italiano y chagatai (6-7 minutos cada una)
python3 -I analisis/prueba_diccionario_estricto_todas.py .      # prueba 77, resumen, 1 segundo
python3 -I analisis/prueba_generador_completo.py .              # prueba 78, 1,7 minutos
python3 -I analisis/prueba_plantas_finas.py .                   # prueba 79, 33 segundos
python3 -I analisis/prueba_plantas_detalle.py . comprobar      # prueba 80, 4 minutos; predicción ya sellada (commit 70da045)
python3 -I analisis/prueba_cierre_grupos.py .                   # prueba 81, 10 segundos
python3 -I analisis/prueba_pliegos.py . comprobar               # prueba 82, 30 segundos con 6 procesos; predicción ya sellada (commit ade5620)
python3 -I analisis/prueba_pliegos_adicional.py .               # prueba 82, análisis añadido, 1 segundo
python3 -I analisis/recuento_farmacia.py .                      # recuento de la farmacia (no es una prueba), 12 segundos con 6 procesos
python3 -I analisis/prueba_gesto_inicio.py . comprobar          # prueba 83, 15 segundos con 6 procesos; predicción ya sellada (commit 4d23f25)
python3 -I analisis/prueba_gesto_inicio_adicional.py .          # prueba 83, análisis añadido, 2 segundos
python3 -I analisis/prueba_texto_pliegos.py . comprobar         # prueba 84, 1 segundo; predicción ya sellada (commit 06e4c9f; calibrar, 1 minuto)
python3 -I analisis/prueba_texto_pliegos_adicional.py .         # prueba 84, análisis añadido, 3 segundos
python3 -I analisis/prueba_montaje_pliegos.py . comprobar       # prueba 85, 3 segundos; predicción ya sellada (commit 7d35373; calibrar, 25 segundos)
python3 -I analisis/prueba_montaje_pliegos_adicional.py .       # prueba 85, análisis añadido, 35 segundos con 6 procesos
python3 -I analisis/prueba_eleccion_inicio.py . comprobar       # prueba 86, 30 segundos con 6 procesos; predicción ya sellada (commit ed46bd3)
python3 -I analisis/prueba_color_pliegos.py . comprobar         # prueba 87, 25 segundos con 6 procesos; predicción ya sellada (commit b3350b7)
python3 -I analisis/prueba_color_pliegos_adicional.py .         # prueba 87, análisis añadido, 1 segundo
python3 -I analisis/prueba_union_pliegos.py . comprobar         # prueba 88, 1 segundo; predicción ya sellada (commit 4f37a38; calibrar, 40 segundos)
python3 -I analisis/prueba_union_pliegos_adicional.py .         # prueba 88, análisis añadido, 10 segundos con 6 procesos
python3 -I analisis/prueba_texto_color.py . comprobar           # prueba 89, 2 segundos; predicción ya sellada (commit 0a18bee; calibrar, 25 segundos)
python3 -I analisis/prueba_cambio_forma.py . comprobar          # prueba 90, 4 segundos; predicción ya sellada (commit 77a4735; calibrar, 55 segundos)
python3 -I analisis/prueba_cambio_forma_adicional.py .          # prueba 90, análisis añadido, 1 minuto con 6 procesos
python3 -I analisis/prueba_tinta_pliegos.py . comprobar         # prueba 91, 25 segundos con 6 procesos; predicción ya sellada (commit 87893f9; calibrar, 40 segundos)
python3 -I analisis/prueba_tinta_pliegos_adicional.py .         # prueba 91, análisis añadido, 1 segundo
python3 -I analisis/prueba_calcos_pliegos.py . comprobar        # prueba 92, 40 segundos con 8 procesos; predicción ya sellada (commit f99575f; calibrar, 40 segundos)
python3 -I analisis/prueba_calcos_pliegos_adicional.py .        # prueba 92, análisis añadido, algo más de 1 minuto con 8 procesos
python3 -I analisis/prueba_orden_trazos.py .                    # prueba 93, menos de 2 minutos con 8 procesos
python3 -I analisis/prueba_signos_equivalentes.py . comprobar  # prueba 94, 30 segundos; predicción ya sellada (commit 15267ff; calibrar, 30 segundos con 10 procesos)
python3 -I analisis/prueba_quitar_relleno.py . comprobar        # prueba 95, 2 segundos; predicción ya sellada (commit cc60803; calibrar, unos segundos con 10 procesos)
python3 -I analisis/prueba_naibbe_inverso.py . comprobar        # prueba 96, unos 16 minutos con 12 procesos; predicción ya sellada (commit 7244f15; calibrar, 15 minutos)
# Al repetir la 96, resultados/prueba_naibbe_inverso.csv solo cambia en la columna segundos_por_arranque (tiempo de cálculo); el resto, idéntico.
python3 -I analisis/prueba_orden_generador.py . comprobar       # prueba 97, unos segundos; predicción ya sellada (commit 0e61f2d; calibrar, 15 segundos con 10 procesos)
python3 -I analisis/prueba_orden_generador_adicional.py .       # prueba 97, análisis añadido, algo más de 1 minuto con 10 procesos
python3 -I analisis/prueba_orden_origen.py . comprobar          # prueba 98, unos segundos; predicción ya sellada (commit 89caebf; calibrar, 30 segundos)
python3 -I analisis/prueba_piezas_lenguas.py . comprobar        # prueba 99, unos 4 minutos con 10 procesos (necesita numba); predicción ya sellada (commit 7401c39; calibrar, 6 minutos)
python3 -I analisis/prueba_costumbre_hoja.py . comprobar        # prueba 100, 2 segundos; predicción ya sellada (commit f0f70f0; calibrar, 25 segundos con 10 procesos)
python3 -I analisis/prueba_costumbre_hoja_adicional.py .        # prueba 100, análisis añadido, 5 segundos con 10 procesos
python3 -I analisis/prueba_nombres_plantas.py . comprobar       # prueba 101, 20 segundos; predicción ya sellada (commit f3591f4; calibrar, 1 minuto con 6 procesos)
python3 -I analisis/prueba_ajuste_orden.py . comprobar          # prueba 102, 45 segundos con 10 procesos; predicción ya sellada (commit 2b73168; calibrar, 1 minuto)
python3 -I analisis/prueba_ajuste_orden_adicional.py .          # prueba 102, análisis añadido, 1 minuto con 10 procesos
python3 -I analisis/prueba_longitudes_vecinas.py . comprobar    # prueba 103, 15 segundos con 10 procesos; predicción ya sellada (commit ec0f049; calibrar, 80 segundos)
python3 -I analisis/prueba_longitudes_vecinas_adicional.py .    # prueba 103, análisis añadido, 10 segundos con 10 procesos
python3 -I analisis/prueba_dos_causas.py . comprobar            # prueba 104, 50 segundos con 10 procesos; predicción ya sellada (commit cc8cb22; calibrar, 20 segundos)
python3 -I analisis/prueba_generador_afinado.py . comprobar     # prueba 105, 1 minuto con 10 procesos; predicción ya sellada (commit 3c54956; calibrar, 6 minutos y medio)
python3 -I analisis/pliegos_fabricados.py . generar             # libros de las pruebas 106 y 107, 100 segundos con 10 procesos
python3 -I analisis/prueba_pocas_costumbres.py . comprobar      # prueba 106, 4 segundos; predicción ya sellada (commit 2c9b281; calibrar, 2 minutos)
python3 -I analisis/prueba_orden_pliegos.py . comprobar         # prueba 107, 5 segundos; predicción ya sellada (commit 59630d4; calibrar, 15 segundos)
python3 -I analisis/prueba_cierre_estrellas.py . comprobar      # prueba 108, 10 segundos; predicción ya sellada (commit 3bba887; calibrar, 4 segundos)
python3 -I analisis/prueba_cierre_estrellas_adicional.py .      # prueba 108, análisis añadido, 10 segundos
python3 -I analisis/prueba_cierre_lenguas.py . comprobar        # prueba 109, 5 segundos; predicción ya sellada (commit dc182ac; calibrar, 5 segundos)
python3 -I analisis/prueba_cierre_lenguas_adicional.py .        # prueba 109, análisis añadido, 10 segundos
python3 -I analisis/prueba_vocabulario_inventado.py . comprobar # prueba 110, 45 segundos con 10 procesos; predicción ya sellada (commit 1a94b87; calibrar, 7 minutos)
python3 -I analisis/prueba_palabras_unicas.py . comprobar       # prueba 111, 20 segundos; predicción ya sellada (commit fdb9a2e; calibrar, 2,5 minutos)
python3 -I analisis/prueba_palabras_unicas_adicional.py .       # prueba 111, análisis añadido, 55 segundos con 9 procesos
python3 -I analisis/prueba_largos_verso.py . comprobar          # prueba 112, 90 segundos con 10 procesos; predicción ya sellada (commit ec32d0c; calibrar, 20 segundos)
python3 -I analisis/prueba_orden_tinta.py . comprobar           # prueba 113, 1 segundo; predicción ya sellada (commit 28e1914; calibrar, 12 segundos)
python3 -I analisis/prueba_orden_tinta_adicional.py .           # prueba 113, análisis añadido, 4 segundos
python3 -I analisis/prueba_gesto_cierre.py . comprobar          # prueba 114, 12 segundos con 9 procesos; predicción ya sellada (commit b0d113a; calibrar, 55 segundos)
python3 -I analisis/prueba_cierre_cifrado.py . comprobar        # prueba 115, 16 segundos con 9 procesos; predicción ya sellada (commit e9f9663; calibrar, 17 segundos)
python3 -I analisis/prueba_piezas_pegadas.py . comprobar        # prueba 116, 30 segundos con 9 procesos; predicción ya sellada (commit a1d7b48; calibrar, 35 segundos)
python3 -I analisis/prueba_largos_listas.py . comprobar         # prueba 117, 25 segundos con 9 procesos; predicción ya sellada (commit 9dec798; calibrar, 35 segundos)
python3 -I analisis/prueba_orden_grosor.py . comprobar          # prueba 118, 2 segundos; predicción ya sellada (commit 8f1b37c; calibrar, 23 segundos)
python3 -I analisis/prueba_tanda_114_adicional.py .             # pruebas 114 a 118, cuentas añadidas, 7 segundos con 9 procesos
python3 -I analisis/prueba_letras_disfrazadas.py . comprobar    # prueba 119, 5 segundos; predicción ya sellada (commit 7a07319; calibrar, 1 minuto con 9 procesos)
python3 -I analisis/prueba_palabras_tema.py . comprobar         # prueba 120, 6 segundos; predicción ya sellada (commit 1a90801; calibrar, 35 segundos con 9 procesos)
python3 -I analisis/prueba_sitio_en_linea.py . comprobar        # prueba 121, 7 segundos con 9 procesos; predicción ya sellada (commit 17239b4; calibrar, 7 segundos)
python3 -I analisis/prueba_espacios_dudosos.py . comprobar      # prueba 122, 14 segundos; predicción ya sellada (commit ec7a4b2; calibrar, 1 minuto con 9 procesos)
python3 -I analisis/prueba_claves_neal.py . comprobar           # prueba 123, 5 segundos; predicción ya sellada (commit 98f2d1c; calibrar, 35 segundos con 9 procesos)
python3 -I analisis/prueba_tanda_119_adicional.py .             # pruebas 119 y 121 a 123, cuentas añadidas, 2 minutos
python3 -I analisis/prueba_escriba_linea.py . comprobar         # prueba 124, 2 minutos con 10 procesos; predicción ya sellada (commit 78d6ba1; calibrar, 36 segundos)
python3 -I analisis/prueba_cifrado_palabras.py . comprobar      # prueba 125, 1 minuto con 10 procesos; predicción ya sellada (commit eea1196; calibrar, 6,5 minutos)
python3 -I analisis/prueba_cifrado_palabras_adicional.py .      # prueba 125, repetición con todo el azar fijado, 35 segundos con 10 procesos
python3 -I analisis/prueba_k_y_p.py . comprobar                 # prueba 126, 80 segundos; predicción ya sellada (commit 246e324; calibrar, 77 segundos)
python3 -I analisis/prueba_tinta_completa.py . comprobar        # prueba 127, 15 segundos; predicción ya sellada (commit 42d08f5; calibrar, 7 segundos)
python3 -I analisis/prueba_silabas_hebreo.py . comprobar        # prueba 128, 2 minutos con 10 procesos; predicción ya sellada (commit fb34cc6; calibrar, 4,5 minutos)
python3 -I analisis/prueba_tanda_124_adicional.py .             # pruebas 124 y 126, cuentas añadidas, 2 segundos
python3 -I analisis/prueba_primeras_lineas.py . comprobar       # prueba 129, 10 segundos; predicción ya sellada (commit 2451a05; calibrar, 36 segundos)
python3 -I analisis/prueba_primeras_lineas_adicional.py .       # prueba 129, cuentas añadidas, 5 segundos
python3 -I analisis/prueba_cifrado_relleno.py . comprobar       # prueba 130, 2 a 3 minutos con 8 procesos; predicción ya sellada (commit 4da8eb1; calibrar, 1 minuto)
python3 -I analisis/prueba_escriba_corregido.py . comprobar     # prueba 131, 45 segundos con 8 procesos; predicción ya sellada (commit 6c68240; calibrar, 9 minutos)
python3 -I analisis/prueba_latin_silabas.py . comprobar         # prueba 132, 6 minutos con 8 procesos; predicción ya sellada (commit 338e60d; calibrar, unos 20 minutos)
python3 -I analisis/prueba_orden_dibujos.py . comprobar         # prueba 133, 5 segundos; predicción ya sellada (commit 2a1ab05; calibrar, 37 segundos)
python3 -I analisis/prueba_sh_primeras.py . comprobar          # prueba 134, segundos; predicción ya sellada (commit 37be4b6)
python3 -I analisis/prueba_sh_primeras_adicional.py .          # prueba 134, cuentas añadidas
python3 -I analisis/prueba_relleno_sin_clave.py . comprobar    # prueba 135, 1 minuto con 8 procesos; predicción ya sellada (commit ddf2b15; calibrar, 5 minutos)
python3 -I analisis/prueba_cifrado_mezcla.py . comprobar       # prueba 136, 1 a 2 minutos con 8 procesos; predicción ya sellada (commit 519fd18; calibrar, 10 minutos)
python3 -I analisis/prueba_escriba_a.py . comprobar            # prueba 137, 1 a 2 minutos con 8 procesos; predicción ya sellada (commit 12f5b5f; calibrar, 13 minutos)
python3 -I analisis/prueba_tinta_mismas_palabras.py . comprobar   # prueba 138, segundos; predicción ya sellada (commit f401792)
python3 -I analisis/prueba_tinta_mismas_palabras_adicional.py .   # prueba 138, cuentas añadidas
python3 -I analisis/prueba_vara_controles.py . comprobar          # prueba 139, 2 min 12 s con 6 procesos; predicción ya sellada (commits 1fb83bc y 132f479; calibrar, 1 min 41 s)
python3 -I analisis/prueba_capa_escritura.py . comprobar          # prueba 140, 7 segundos; predicción ya sellada (commit de94a99)
python3 -I analisis/prueba_capa_escritura_adicional.py .          # prueba 140, cuentas añadidas, 1 minuto con 6 procesos
python3 -I analisis/prueba_cota_mensaje.py . comprobar            # prueba 141, 11 segundos; predicción ya sellada (commit 99ae799)
python3 -I analisis/prueba_cota_mensaje_adicional.py .            # prueba 141, cuentas añadidas
python3 -I analisis/prueba_variantes_unidas.py . comprobar        # prueba 142, 2 min 22 s con 6 procesos; predicción ya sellada (commit 43ca36a; calibrar, 1 minuto)
python3 -I analisis/prueba_techo_sin_teoria.py . comprobar        # prueba 143, 20 segundos; predicción ya sellada (commit 2bfb23b; calibrar, 6 minutos con 6 procesos)
# (la fase «calibrar» se niega a sobrescribir resultados/prueba_sustitutos_prediccion.json)
python3 -I analisis/generar_video.py .      # vídeo en inglés (voz Samantha de macOS): video/voynich_71_tests_en.mp4
python3 -I analisis/generar_video.py . es   # el mismo en español (voz Mónica): video/voynich_71_pruebas_es.mp4
# Desde el 2026-12-24 los vídeos se actualizan al final del día, tras revisar los cambios; el último hecho es el de 71 pruebas
# (video/voynich_71_*). Los guiones de analisis/video_49.py incluyen las diapositivas de las pruebas 52-71.
# La primera diapositiva es un resumen ejecutivo con fecha (RESUMEN_* en analisis/video_49.py): se actualiza a mano.
# Ambos empiezan con la introducción de video/index.html (en inglés, video/intro_en.html), capturada con Google Chrome
# sin ventana, y usan las imágenes de datos/raw/beinecke/*_2000 (ver analisis/video_49.py). Con --diapositivas solo
# dibujan las diapositivas. Los vídeos anteriores de 15, 49 y 51 pruebas (video/voynich_15_*, video/voynich_49_*, video/voynich_51_*) se conservan.
python3 -I analisis/generar_informes.py .
python3 -I analisis/construir_indice_pruebas.py .     # docs/pruebas.csv, tras generar los informes
python3 -I analisis/verificar_resultados.py . comprobar   # resultados/ frente a resultados/SHA256SUMS
python3 -I analisis/verificar_resultados.py . repetir 70 71   # repite pruebas en una carpeta temporal y compara
python3 -I analisis/verificar_resultados.py . huellas     # rehace SHA256SUMS al cerrar una tanda publicada
python3 -I analisis/sellar_prediccion.py . <prueba> resultados/<...>_prediccion.json   # antes de «comprobar»
```

Segunda hipótesis: semilla 20261210, unos 5 minutos. Tercera: semilla 20261211, unos 10 segundos. Cuarta: semilla 20261212, unos 12 minutos. Quinta: semilla 20261213, unos 5 minutos. Sexta: semilla 20261214, unos 15 segundos. Séptima: semilla 20261215, unos 2 minutos con los veintiún textos de la prueba 14 (algo más con los veintitrés actuales). Octava: el descifrado en alemán medieval tarda 1 minuto; las semillas 20261216 y 20261217 se obtuvieron cambiando `SEED` en una copia del script y se guardan como `resultados/hipotesis_verbosa_alemán_medieval_semilla*.csv`. Novena: cada descifrado romance tarda unos 2 minutos; las semillas extra se obtuvieron igual y se guardan como `resultados/hipotesis_verbosa_{occitano,italiano}_medieval_semilla*.csv`. Décima: el descifrado en hebreo tarda unos 2 minutos (semillas extra igual que antes) y la comprobación de prefijos, unos 3 segundos (repetida con resultado idéntico). Undécima: el descifrado en árabe tarda unos 2 minutos (semillas extra igual que antes); la comprobación de prefijos se amplió con el árabe y con la medida de palabras de 4+ letras sin cambiar las filas anteriores (comprobado), y la comprobación con el nulo de autocopia tarda unos 5 minutos. Duodécima: el descifrado en catalán tarda unos 2 minutos (semillas extra igual que antes) y la comprobación con autocopia, ampliada con el catalán al final, unos 8 minutos. Decimotercera: el descifrado en veneciano y milanés tarda poco más de 1 minuto (semillas extra igual que antes) y la comprobación con autocopia, ampliada con estos dialectos al final, unos 16 minutos. Decimocuarta: cada descifrado alpino tarda alrededor de 1 minuto (semillas extra igual que antes); la comprobación con autocopia, ampliada con el alemánico y el romanche al final, unos 21 minutos, y la del diccionario estricto, unos 25. Decimoquinta: el descifrado en turco tarda alrededor de 1 minuto (semillas extra igual que antes); la comprobación con autocopia, ampliada con el turco al final, unos 18 minutos; la del diccionario estricto con el turco, unos 5, y el desglose de aciertos, unos 6. Decimosexta: el Voynich barajado tarda unos 5 minutos. Pruebas 17-24 (2026-12-20): `prueba_escribas.py` unos 50 segundos; `prueba_clave_apartada.py` y cada `prueba_voynich_barajado.py` con otra lengua, unos 4-5 minutos; `prueba_transliteraciones.py` 10 segundos; `prueba_dibujos.py` 15 segundos; `prueba_generador_bouchard.py` unos 12 segundos; `prueba_pares_repetidos.py` 2 segundos; el diccionario estricto con persa y chagatai, unos 10,5 minutos. Pruebas 25-32: entre 10 y 80 segundos cada una (la del zodíaco es la más lenta). Pruebas 33-71: entre 5 segundos y 7 minutos (la calibración de la prueba 60, unos 17; la de la 67, unos 5) cada una, salvo la búsqueda de la prueba 36 (unos 9 minutos); las pruebas 33-38 comparten el motor `analisis/escriba_cifrador.py`. `hipotesis_sin_significado.py` y `prueba_escribas.py` se volvieron a ejecutar con el persa y el chagatai al final: las filas anteriores de la primera salieron idénticas; en la segunda, también las de lenguas y del Voynich, y las de la autocopia cambiaron ligeramente porque comparten el generador aleatorio. La prueba 4 se repitió en una carpeta aparte el 2026-12-10 y sus cuatro archivos de resultados salieron idénticos byte a byte. La comprobación solo en italiano se repite con
`python3 -I analisis/hipotesis_verbosa.py . italiano`. Escribe en `datos/derivados/`, `resultados/` y `figuras/`, y no toca
`datos/raw/` ni `datos/referencia/`.
