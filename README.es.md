# Manuscrito Voynich: 143 pruebas reproducibles de desciframiento

[English](README.md) · **Español**

> [!IMPORTANT]
> **Punto de parada · 24 de diciembre de 2026.** Tras la prueba 143 el trabajo está parado para revisar todo lo hecho hasta ahora; no hay pruebas nuevas en marcha. La revisión, hecha con Claude Fable 5.2 Extra, está en [Punto de parada y revisión](#punto-de-parada-y-revisión).

**[Intro: qué es el manuscrito Voynich y qué se ha probado](docs/intro.es.md)**

**Ir a:** [Punto de parada y revisión](#punto-de-parada-y-revisión) · [Cambios recientes](#cambios-recientes-y-conclusiones) · [Todas las pruebas](#todas-las-pruebas-en-orden) ·
[Hallazgos por temas](#hallazgos-principales) · [Informes completos](#dónde-leer-los-resultados)

## Resumen ejecutivo

*Última actualización: 24 de diciembre de 2026, tras la prueba 143. Este resumen se revisa a medida que avanza el análisis; lo más
nuevo está en [Punto de parada y revisión](#punto-de-parada-y-revisión) y en [Cambios recientes](#cambios-recientes-y-conclusiones).*

- **Ninguna lengua detectada con los métodos probados.** 25 textos en lenguas de la época y la región del manuscrito no
  dan ninguna señal. La sustitución simple y los cifrados verbosos también fallan. Un latín o un italiano cifrado letra a letra se habría
  leído aunque cuatro de cada cinco palabras fueran relleno copiado (prueba 135). No descarta otras lenguas ni otras formas de cifrar.
- **Tiene estructura, pero no como una lengua.**
  - Las palabras se construyen con piezas en posiciones fijas.
  - El orden de las palabras es débil: saber qué palabras van delante no ayuda a acertar la siguiente (prueba 141).
  - Cada línea funciona como una unidad.
  - Las palabras casi iguales se repiten mucho más que en cualquier lengua.
  - Los párrafos, en cambio, acaban como en una lengua: en palabras más largas y más raras (prueba 109). Un cifrado lo conserva solo si respeta las palabras (prueba 115), y un texto sin mensaje puede
    imitarlo con un gesto (prueba 114).
  - Una palabra larga atrae a otra larga a su lado. Ningún texto con sentido de los medidos llega a tanto; unas voces mágicas sin sentido, las del *Ars notoria*, sí (prueba 117).
- **Casi toda la información está en qué palabra se elige, y esa elección no mira atrás.** Acertar una palabra en un pliego que no se ha visto cuesta unos 10 u 11 bits.
  Su sitio en la línea ahorra 0,3; copiar o retocar lo escrito cerca, menos de 0,1; saber qué palabras van delante, nada. Un predictor sin teoría, que lee signo a signo, llega a lo mismo
  (pruebas 139 a 143). Eso descarta un mensaje que ocupe todas las palabras con un cifrado que las respete. No descarta uno que ocupe la mitad o menos.
- **Las iniciales de línea se enlazan.** Lo describió antes tavie, en 2024 ([voynich.ninja](https://www.voynich.ninja/thread-4343.html)); aquí se
  confirma por separado. La primera letra de cada línea depende de la de la línea
  anterior: se evita repetirla y se prefieren ciertas parejas (o-q, d-q, q-c). Ninguna lengua medida lo hace. El enlace
  se mantiene con tres transliteraciones y frente a controles de posición, longitud y maqueta.
- **Es una regla del margen, compartida por todos.** Está solo en el primer signo de la línea: no hay rejilla, ni rima,
  ni contador oculto, y no depende de cómo acaba la línea de arriba. Su tabla de preferencias no es la gramática de dentro de las líneas, y la comparten los cinco
  escribas, en los dos dialectos de Currier (A y B): es una sola tabla. Una tabla sacada de un escriba predijo a otros
  dos, en comprobaciones registradas de antemano.
- **Solo lo hace el Voynich, y solo dentro del párrafo.** Ni los copistas latinos con sus líneas reales ni los poetas
  con sus versos enlazan así las iniciales. En el Voynich la cadena se corta en cada párrafo y no aparece en las
  etiquetas ni en los radios de los diagramas. Leída como texto, la columna de iniciales no esconde ningún mensaje.
- **El mejor modelo, por ahora.** Un escriba sistemático que cifra con una clave que vuelve a empezar en cada línea y
  rellena copiando palabras reproduce 9 de 12 rasgos en textos nuevos. Si además elige la inicial de cada línea con la
  tabla común, cumple en textos nuevos cuatro de las cinco predicciones registradas de antemano; la quinta falla solo
  por falta de muestra. Un generador sin mensaje más completo deja 25,2 de 32 rasgos dentro de lo que da el
  Voynich, pero solo 4,2 de otros ocho que no se le enseñaron (prueba 110). Con dos gestos más imita también los extremos de la línea,
  sin llegar a parecerse del todo (prueba 124). El mejor cifrado
  que solo cambia letras por piezas, palabra por palabra, se queda en 11,8 de 32 (prueba 125); con relleno copiado llega a 20,4 (prueba 136).
  Los escribas sin mensaje, además, copian demasiado: en el Voynich, copiar y retocar explica entre 4 y 24 veces menos que en ellos (prueba 140).
- **El dibujo no se refleja en el texto.** Ni el color, ni la forma, ni el detalle a resolución completa de las plantas
  del herbario hacen que el texto de páginas con dibujos parecidos se parezca más; la última comprobación tenía la
  predicción sellada de antemano.
- **El herbario parece hecho pliego a pliego.** Las dos hojas de un pliego se parecen más que otras del mismo cuadernillo en tres
  cosas medidas por separado: el texto, la tinta y el verde de las plantas. En el texto las une la forma de las palabras más que un
  vocabulario propio. Y la tinta cambia a lo largo del orden que sale de las palabras. No dice si hay significado.

Este repositorio reúne una serie de pruebas estadísticas sobre el manuscrito Voynich (Beinecke MS 408, Biblioteca de la
Universidad de Yale). Son 143 pruebas, cada una hecha sobre la transliteración completa y comparada con textos reales de
la época y con controles. Todos los scripts usan una semilla fija. De cada archivo externo, la procedencia recoge de
dónde salió, cuándo se descargó y su huella SHA-256.

---

## Punto de parada y revisión

*24 de diciembre de 2026, tras la prueba 143. Esta revisión y las cinco pruebas en que se apoya (139 a 143) se han hecho con Claude Fable 5.2 Extra (Anthropic). Las 138 pruebas anteriores se hicieron con Claude Opus 5.5 y 5.6.*

**Esto no es una tanda más de pruebas.** Es una parada para mirar con una sola medida todo lo hecho hasta ahora, decir qué queda en pie y decidir si se sigue y por dónde. No hay pruebas nuevas en marcha, y no las habrá hasta elegir camino.

### Por qué se para

Las últimas tandas afinaban detalles cada vez más pequeños. Cada prueba contestaba a una pregunta estrecha: si es tal lengua, si es tal cifrado, si un escriba sin mensaje imita tal rasgo. Las respuestas se sumaban, pero no en una cuenta común. Se volvió a un principio sencillo: **explicar un texto es poder predecirlo**. Un solo modelo intenta acertar cada palabra del Voynich en pliegos que no ha visto, y se cuenta en bits lo que ahorra cada cosa que sabemos. Así todo lo anterior entra en la misma cuenta y se ve qué queda sin explicar.

### Cómo se hizo la revisión

Fueron cinco pasos, cada uno con su predicción sellada antes de mirar el resultado. Se cumplieron 13 de 16 predicciones; las tres que fallaron esperaban más estructura de la que hay.

| Paso | Prueba | Qué se hizo | Qué salió |
|:--:|:--:|:--|:--|
| 1 | 139 | Probar la medida solo con textos de control | Solo distingue un mensaje que ocupe todas las palabras |
| 2 | 140 | Medir qué explica la escritura | El sitio en la línea; copiar y retocar, muy poco |
| 3 | 141 | Medir qué añade saber qué palabras van delante | Nada: 0,000 bits por palabra |
| 4 | 142 | Unir los signos que más se intercambian y repetir | No aparece orden ni mensaje |
| 5 | 143 | Comparar con un predictor sin teoría | Acierta lo mismo que nuestro modelo |

**La medida tiene un límite, y es lo primero que hay que saber.** Antes de usarla se anunció una puerta: si no distinguía un texto con un 20 % de palabras con mensaje de uno sin mensaje, no serviría para acotar. No la pasa. Solo ve un mensaje que ocupe todas las palabras (prueba 139). Nada de lo que sigue dice cuánto mensaje parcial cabe.

### La cuenta entera, en bits por palabra

Cada fila añade algo que se sabe y dice cuánto ahorra al acertar una palabra. Las dos últimas columnas son textos de control con el formato de las estrellas.

| Lo que se sabe al acertar cada palabra | Estrellas | Herbario A | Balneológica | Latín sin cifrar | Escriba sin mensaje |
|:--|:--:|:--:|:--:|:--:|:--:|
| Solo las reglas de signos dentro de la palabra | 11,64 | 11,40 | 10,14 | 17,57 | 12,02 |
| + el vocabulario de los otros pliegos | −0,24 | −0,21 | −0,34 | −4,00 | −0,29 |
| + copiar o retocar lo escrito en la página | −0,10 | −0,05 | −0,09 | −0,33 | −0,43 |
| + el sitio en la línea | −0,31 | −0,26 | −0,23 | 0,00 | −0,18 |
| + las páginas vecinas | 0,00 | 0,00 | 0,00 | −0,02 | 0,00 |
| + la forma de la palabra anterior | −0,05 | −0,01 | −0,06 | −0,16 | −0,10 |
| + qué palabras van delante | **0,000** | **−0,002** | **0,000** | −0,152 | 0,000 |
| + de qué trata la página | 0,000 | −0,001 | 0,000 | −0,007 | 0,000 |
| **Queda sin explicar** | **10,95** | **10,86** | **9,42** | 12,90 | 11,02 |
| Predictor sin teoría | 10,87 | 10,91 | 9,51 | 12,59 | 11,43 |

*Las filas de la escritura siguen el orden de una cuenta añadida tras ver los datos de la prueba 140. En el orden sellado, el sitio en la línea ahorra 0,34, 0,28 y 0,26 bits, y la copia con el retoque, 0,07, 0,03 y 0,06.*

Todo lo que sabemos, aparte de las reglas de signos, ahorra el 6, el 5 y el 7 % de los bits. En el latín de control, el 27 %; en el escriba sin mensaje, el 8 %.

### Qué queda de cada hipótesis

| Hipótesis | Lo que se ha probado y no encaja | Lo que sigue abierto |
|:--|:--|:--|
| **Una lengua escrita con otro alfabeto** | 25 lenguas de la época no dan ninguna señal, y un diccionario estricto tampoco (pruebas 1 a 22 y 77). Tampoco el hebreo ni el italiano por sílabas (prueba 128), ni el latín por sílabas en el Voynich B (prueba 132). Una lengua sin cifrar deja orden entre las palabras, y aquí no lo hay (prueba 141). | Lenguas que no se han medido. Queda un indicio a favor: los párrafos acaban como en una lengua (prueba 109), aunque un texto sin mensaje lo imita con un gesto (prueba 114). |
| **Un mensaje cifrado** | La sustitución simple y casi todos los cifrados de la época probados (pruebas 1, 2 y 7). Un cifrado como el Naibbe, que da la forma de las palabras pero no su secuencia (prueba 28). Cambiar letras por piezas, palabra por palabra, con relleno o sin él (pruebas 125 y 136). Un latín o un italiano letra a letra, hasta con un 80 % de relleno (prueba 135). Un mensaje en todas las palabras con un cifrado que las respete (pruebas 139, 141 y 142). | Un mensaje en la mitad de las palabras o menos. Un cifrado que abrevie o que escriba la misma palabra de muchas maneras. Una lista de cosas sueltas o un código de números. |
| **Un texto sin mensaje** | Copiar y retocar lo ya escrito, como hacen nuestros escribas (pruebas 78 a 131). Imitan muchos rasgos, pero en ellos la copia explica entre 4 y 24 veces más que en el Voynich (prueba 140), y el más completo solo acierta 4,2 de 8 rasgos que no se le enseñaron (prueba 110). | Un procedimiento que fabrique las palabras sin copiar: una tabla, una rejilla o una cuenta. No se ha probado ninguno. |

**Lo que queda firme, sea cual sea la hipótesis.**

- Las palabras se hacen con piezas en sitios fijos, y esas reglas de signos explican casi todo lo que distingue una palabra de otra (prueba 140).
- La línea es la unidad de trabajo. El sitio en la línea es lo que más explica (prueba 140), y la primera letra de cada línea depende de la de la línea anterior, con una tabla que comparten los cinco escribas.
- El herbario parece hecho pliego a pliego: las dos hojas de un pliego se parecen en el texto, la tinta y el verde de las plantas.
- El dibujo no se refleja en el texto.

### Lo que la revisión corrige de lo anterior

- **El orden de las palabras no es «pequeño pero no nulo».** Así salía en las pruebas 95 a 98. Descontados el sitio en la línea y la forma de la palabra anterior, sale nulo; solo el herbario A queda algo por encima de sus propias líneas barajadas (prueba 141).
- **Los escribas sin mensaje no son el Voynich.** Eran el mejor modelo que teníamos. Se le parecen en muchos rasgos, pero están hechos de copia y retoque, y el Voynich no: nuestro modelo los explica a ellos entre 0,3 y 1 bit mejor que el predictor sin teoría, y al manuscrito no (pruebas 140 y 143).
- **Contar rasgos imitados no bastaba como medida.** Un escriba deja 25,2 de 32 rasgos dentro de lo que da el Voynich (prueba 110) y aun así está hecho de otra manera. La cuenta en bits lo deja ver; el marcador de rasgos, no.

### Qué se reconsidera

- **Lo que el texto dice de sí mismo ya está casi todo medido.** De los 10 u 11 bits de cada palabra, todo lo que sabemos aparte de las reglas de signos ahorra entre el 5 y el 7 %; en el latín de control, el 27 %. Dos modelos hechos con ideas distintas se quedan en el mismo punto.
- **Con las cuentas del texto solas no se puede decidir si hay mensaje.** Elegir palabras al azar dentro de las reglas y cifrar bien un mensaje dan los mismos números. Las pruebas han descartado formas concretas de mensaje y formas concretas de texto sin mensaje: las de la tabla de arriba.
- **Seguir con pruebas pequeñas rinde poco.** Las últimas movían decimales de rasgos sueltos. Lo que falta por explicar no está en el orden de las palabras ni en la página: está dentro de la palabra y en la línea.

**Lo que no se puede afirmar.** Que no haya un mensaje, ni que el texto se hiciera sin copiar: solo que la copia explica poco más de lo que ya explican las reglas de signos. Se han medido tres bloques, cada uno de una sola mano: unas 24.500 de las 34.800 palabras que van en párrafos.

### Por dónde se puede seguir

No se ha empezado ninguno de estos caminos; son para elegir.

- **Fabricar las palabras sin copiar.** Buscar el procedimiento más corto que dé palabras con esas reglas y esa variedad: una tabla, una rejilla o una cuenta. Si existe y es sencillo, es la mejor explicación de un texto sin mensaje; si no, el mejor indicio de lo contrario. Se mide con la misma cuenta: los bits que deja sin explicar.
- **La línea como unidad de trabajo.** Es lo que más explica: el sitio en la línea, las iniciales enlazadas y el adorno de la primera línea.
- **Lo que está fuera del texto.** Etiquetas, dibujos, tinta y pliegos. Hasta ahora solo la tinta y los pliegos van con el texto.
- **Parar aquí.** Dejar el repositorio como registro de lo que se ha probado y descartado.

---

## Cambios recientes y conclusiones

*Lo último, arriba. Cada tanda de pruebas añade su apartado y los anteriores se conservan debajo, tal como se escribieron.*

---

### Pruebas 139 a 143 · 24 de diciembre de 2026

![Folio 103r con las palabras de una línea recuadradas una a una](docs/img/pruebas/139_143_orden_f103r.jpg)

*Folio 103r, sección de las estrellas. En azul, las palabras de una línea. En esta tanda se mide cuánto ayuda lo ya escrito a acertar cada palabra: su sitio en la línea ayuda; saber qué palabras van delante, nada (prueba 141). Beinecke MS 408, Yale University Library.*

**Estas cinco pruebas son la cuenta del punto de parada.** La tabla en bits, lo que queda de cada hipótesis y los caminos para seguir están arriba, en [Punto de parada y revisión](#punto-de-parada-y-revisión). Aquí va, como en las demás tandas, lo que dio cada prueba.

**En una frase:** casi toda la información del Voynich está en qué palabra se escribe en cada sitio, y esa elección no depende de las palabras de antes; lo demás que sabemos explica poco, y un predictor sin teoría no encuentra nada que se nos escape.

- **La medida tiene un límite, y se supo antes de usarla.** Se había anunciado una puerta: si no distinguía un texto con un 20 % de palabras con mensaje de uno sin mensaje, no serviría para acotar. No la pasa. Solo distingue un mensaje que ocupe todas
  las palabras, en lengua sin cifrar o con un cifrado letra a letra que no abrevie. Con la mitad ya no lo ve, y con un cifrado que abrevia, solo a veces. Se siguió adelante sabiendo que eso es lo único que puede descartar (prueba 139).
- **Saber qué palabras van delante no ayuda a acertar la siguiente.** En los tres bloques la ganancia es de 0,000 bits por palabra, y como mucho 0,004. En doce textos de lengua sin cifrar, puestos en el mismo formato, va de 0,02 a 0,68. Con un mensaje cifrado en
  todas las palabras, de 0,02 a 1,1. El Voynich tiene menos orden que casi todo nuestro relleno copiado, y tan poco como nuestros escribas sin mensaje (prueba 141).
- **Lo que más explica es el sitio en la línea, no la copia.** El sitio ahorra de 0,26 a 0,34 bits por palabra, más que en ningún texto de control. Copiar o retocar palabras de la misma página ahorra menos que en cualquier lengua, y entre 4 y 24 veces menos que
  en nuestros escribas sin mensaje, que copian demasiado (prueba 140).
- **El vocabulario pesa muy poco.** Conocer las palabras de los otros pliegos ahorra de 0,2 a 0,3 bits. En una lengua, de 2,8 a 4,5. Casi todo lo que distingue una palabra del Voynich de otra cabe en reglas de signos (prueba 140, cuenta añadida tras ver los datos).
- **Unir los signos que más se intercambian no descubre nada.** Son «a» y «o», «ch» y «sh», «l» y «r», «k» y «t». Leerlos como el mismo signo, por separado o los cuatro a la vez, no hace aparecer orden, y la lectura sin clave de la prueba 135 sigue sin dar
  un mensaje. En textos con variantes puestas por nosotros, el mismo método las encuentra y recupera todo el orden (prueba 142).
- **Un predictor sin teoría no ve nada más.** Lee signo a signo, sin saber qué es una palabra ni una copia. En el Voynich acierta lo mismo que nuestro modelo, con menos de 0,1 bits de diferencia. En los textos de control esa diferencia va de −2,1 a +1,6.
  Tampoco gana nada mirando los signos de las palabras de antes (prueba 143).

**Predicciones que fallaron.** Tres de 16, y las tres esperaban más estructura de la que hay: que la medida distinguiría también un cifrado que abrevia (prueba 139), que el retoque ahorraría más que en una lengua (prueba 140) y que al Voynich le quedaría algo de orden que nuestros
escribas no tienen (prueba 141).

**Correcciones.** El orden de las palabras, «pequeño pero no nulo» en las pruebas 95 a 98, sale nulo una vez descontados el sitio en la línea y la forma de la palabra anterior; solo el herbario A queda algo por encima de sus propias líneas barajadas. Los escribas sin
mensaje de las pruebas 78 a 131 se parecen al Voynich en muchos rasgos, pero están hechos de copia y retoque, y el Voynich no: nuestro modelo los explica a ellos mucho mejor que al manuscrito (prueba 143). Y la prueba 139 lleva dos sellos: el primero no llegó a comprobarse porque el programa se
paraba al leer dos textos, antes de escribir ningún resultado; la misma predicción se volvió a sellar con otro nombre.

**Lo que no se puede afirmar.** Que no haya un mensaje. Queda fuera de lo que la medida ve uno que ocupe la mitad de las palabras o menos, uno con un cifrado que abrevie o que escriba la misma palabra de muchas maneras, una lista de cosas sueltas o un código de números.
Tampoco que el texto se hiciera sin copiar: se dice solo que la copia explica poco más de lo que ya explican las reglas de signos. Se han medido tres bloques, cada uno de una sola mano: unas 24.500 de las 34.800 palabras que van en párrafos.

**Lo siguiente.** Nada está en marcha. Los cuatro caminos para elegir están en [Punto de parada y revisión](#punto-de-parada-y-revisión).

---

### Pruebas 129 a 138 · 24 de diciembre de 2026

![Folio 39r con las palabras con «sh» de la primera línea de tres párrafos marcadas](docs/img/pruebas/129_138_sh_f39r.jpg)

*Folio 39r, tres párrafos; un caso claro, elegido como ejemplo. En azul, palabras con «sh», el signo «ch» con un trazo encima, en la primera línea de cada párrafo. Sin contar la primera palabra ni las que llevan signos altos, hay siete con «sh» y una con «ch» en esas tres líneas; en las demás, cinco y diecinueve (prueba 134). Beinecke MS 408, Yale University Library.*

**En una frase:** el Voynich sigue sin leerse; un mensaje en latín o italiano cifrado letra a letra se habría leído aunque cuatro de cada cinco palabras fueran relleno, y parte de lo que distingue a las primeras líneas parece letra de adorno.

- **Un mensaje sencillo escondido entre relleno se habría visto.** Un método nuevo lee sin la clave textos cifrados por nosotros con un 80 % de palabras copiadas. Con el Voynich da lo mismo que con un texto sin mensaje (prueba 135).
- **Cifrar y rellenar tampoco basta para imitar al Voynich.** La mejor mezcla, con todo ajustado a la vez, acierta 20,4 de 32 rasgos; un escriba que solo copia y retoca, 25,8 (pruebas 130 y 136).
- **Las primeras líneas se reconocen en todo el libro, pero no por un vocabulario.** Se reconocen por unos pocos signos: más «p», «f» y «sh» (prueba 129). El «sh» de más parece un adorno de «ch»: es más frecuente al empezar el párrafo, se apaga
  a lo largo de la línea y en la segunda ya no está. Si es así, *chol* y *shol* serían a veces la misma palabra. Las palabras con «p» sí son distintas (prueba 134).
- **El escriba sin mensaje se parece tanto al Voynich A como al B, y no imita a ninguno.** Acierta 24,8 y 24,0 de 32 rasgos, y ajustarlo al A solo le da medio más (prueba 137). Corregirle los cinco fallos que le quedaban
  tampoco lo acercó en lo que nadie había ajustado (prueba 131).
- **Tampoco encaja con un latín cifrado por sílabas**, con un método que lee la mitad de su control. Solo se pudo examinar el Voynich B (prueba 132).
- **Los dibujos del herbario no siguen el orden de los pliegos que sale del texto.** De lo ajeno al texto, solo la tinta va con él (prueba 133).
- **La relación entre la tinta de una hoja y sus signos preferidos no se confirma**, pero tampoco se explica porque unos signos dejen más tinta que otros (prueba 138).

**Predicciones que fallaron.** Tres de 27: dos en la prueba 134, donde se esperaba que el adorno se viera también con todas las palabras, y una en la 137, donde se esperaba que el escriba se pareciera más al B que al A.

**Correcciones.** La prueba 129 decía que en las estrellas no se veía el «sh» de más: sí está, y quedaba tapado por las palabras con «p» y por el peso de los párrafos largos (prueba 134). Y el resultado negativo de la prueba 95 no decía nada
de un cifrado letra a letra con relleno: aquel método no lo habría visto (prueba 135).

**Lo que no se puede afirmar.** Que no haya un mensaje: con un 90 % de relleno, con varias piezas por letra o con abreviaturas, el método nuevo no se ha visto leer nada, y en el Voynich se ha supuesto que las piezas del cifrado son sus grupos de signos más usados. Tampoco que «sh» y «ch» sean la misma letra: unas palabras de apertura
emparejadas una a una con las de siempre darían lo mismo.

**Lo siguiente.** Leer sin la clave cifrados menos sencillos, y ver qué cambia en otras pruebas si «sh» y «ch» se leen como la misma letra en las primeras líneas.

---

### Pruebas 124 a 128 · 23 de diciembre de 2026

![Folio 10r con la primera y la última palabra de cinco líneas marcadas](docs/img/pruebas/124_128_bordes_f10r.jpg)

*Folio 10r. En azul, la primera y la última palabra de cada línea. Ahí se juntan las palabras de un solo uso, que un escriba sin mensaje ya sabe imitar (prueba 124), y ahí se buscó, sin encontrarla, la señal de una pluma recién cargada (prueba 127). Beinecke MS 408, Yale University Library.*

**En una frase:** el Voynich sigue sin leerse; cambiar letras por signos palabra por palabra no lo explica, tampoco el hebreo ni el italiano por sílabas, y dos rasgos más dejan de ser un indicio de lengua.

- **Dos rasgos más dejan de señalar una lengua.** Un escriba sin mensaje consigue también las palabras de un solo uso en los extremos de la línea y las letras que cambian a lo largo de ella. Aun así, no imita al Voynich: acierta 23,5 de los
  32 rasgos con que se ajustó y 4,8 de ocho nuevos (prueba 124).
- **Cifrar palabra por palabra no basta.** El mejor de más de mil cifrados probados acierta 11,8 de 32 rasgos; un escriba sin mensaje, 25,1. Falta lo que depende de las palabras de alrededor: repeticiones, vecinas parecidas e iniciales
  enlazadas. Si hay un mensaje, haría falta algo más, como relleno, u otra clase de cifrado (prueba 125).
- **La «p» de las primeras líneas no es una «k» cambiada, ni letra a letra ni por grupos.** Ningún cambio fijo de «pch» explica las «k» que faltan, y en la segunda línea la «k» ya es normal. Lo que mejor encaja es un vocabulario
  propio, sin demostrar (prueba 126).
- **No se ve que la pluma se recargara al empezar la línea**, tampoco a resolución completa y descontando la forma de las palabras. Una bajada de dos niveles sobre 255 se habría visto casi siempre (prueba 127).
- **No se comporta como hebreo ni como italiano antiguo escrito por sílabas.** El método ya lee el 96 % de un texto hebreo cifrado por nosotros (antes, el 4 %), y el Voynich se queda por debajo de la séptima parte de la señal que darían esos textos. El latín por
  sílabas sigue sin poder comprobarse (prueba 128).

**Predicciones que fallaron.** Una de 15, en la prueba 127: se esperaba que la última palabra de la línea se viera más clara, y no se ve.

**Lo que no se puede afirmar.** Que no haya un mensaje: solo se descartan estas formas de cifrar. Tampoco que el Voynich se fabricara como el escriba de la prueba 124: sus gestos los hemos puesto nosotros.

**Lo siguiente.** Comprobar si las primeras líneas de párrafo tienen un vocabulario propio, y si es el mismo en todas las secciones; y medir otras palabras inventadas para recitar.

---

### Pruebas 114 a 123 · 23 de diciembre de 2026

![Folio 22r con las palabras de las primeras líneas de párrafo que llevan «p» o «f» marcadas](docs/img/pruebas/114_123_pyf_f22r.jpg)

*Folio 22r, dos párrafos. En azul, las palabras con «p» o «f», dos signos altos con lazo que aparecen sobre todo en la primera línea: en las demás líneas de estos dos párrafos no hay ninguna (prueba 119). Beinecke MS 408, Yale University Library.*

**En una frase:** el Voynich sigue sin leerse; dos indicios a favor de un mensaje pierden fuerza, un cifrado como el Naibbe encaja peor, y aparece el primer texto real que junta palabras largas con largas como él: unas voces
mágicas sin sentido.

- **Unas palabras mágicas hacen lo que ninguna lengua medida.** Las del *Ars notoria*, inventadas para recitar, juntan palabras largas con largas como el Voynich. Los nombres de plantas de una lista real no. Son solo 392 palabras: hay
  que repetirlo con otras (prueba 117).
- **Dos indicios de mensaje ya no lo son por sí solos.** Un escriba sin mensaje puede acabar los párrafos en palabras raras y largas con un solo gesto (prueba 114) y tener «palabras de tema» si copia de lo que tiene a la vista (prueba 120).
- **Si hay un cifrado, respeta las palabras.** Los que lo hacen conservan los finales de párrafo de nueve textos reales; el Naibbe, que las parte, pierde la rareza en todos y el largo en ocho (prueba 115).
- **La línea se comporta como un verso, no como prosa cortada al margen.** Unas letras tiran a la izquierda y otras a la derecha, en todas las secciones. Ni la prosa ni los escribas sin mensaje lo hacen (prueba 121).
- **La «p» no es una letra disfrazada en el Voynich B.** En el A ocupa en la primera línea el sitio de la «k», aunque en otras palabras (prueba 119).
- **Tres cosas eran, sobre todo, azar o reglas ya conocidas:** que tantas palabras se partan en dos (prueba 122), los trozos de las palabras dobles (prueba 116) y la mayor parte de las «claves de Neal», que quedan en 1,19 veces lo
  esperado y solo en las estrellas (prueba 123).
- **El trazo no confirma el orden de los pliegos** que sí acompaña a la tinta (prueba 118).

**Predicciones que fallaron.** Siete de 28, en cinco pruebas: una en la 115, dos en la 116, una en la 117, una en la 119 y dos en la 122.

**Lo que no se puede afirmar.** Que el Voynich sea un texto mágico o inventado: una sola lista corta no basta. Tampoco que no haya mensaje: ningún escriba sin mensaje da a la vez los finales, las palabras de tema y el orden dentro de la línea.

**De dónde salen.** Las pruebas 119 a 123 comprueban ideas de otros autores: Stafford, Feaster y Zattera (2022), Montemurro y Zanette (2013), Rozanova y Temerev (2026), y Philip Neal y Nick Pelling.

**Lo siguiente.** Medir otras palabras inventadas para recitar, y buscar un cifrado que respete las palabras y dé a la vez las demás rarezas del texto.

---

### Pruebas 102 a 113 · 22 de diciembre de 2026

![Folio 103r con la última palabra de siete párrafos marcada](docs/img/pruebas/102_113_finales_f103r.jpg)

*Folio 103r. En azul, la palabra que cierra cada párrafo. En todo el libro, y de media, es más larga y más rara que las de en medio de la línea, como en una lengua (pruebas 108 y 109). Beinecke MS 408, Yale University Library.*

**En una frase:** el Voynich sigue sin leerse; un texto sin mensaje puede imitar cada vez más rasgos suyos, pero todavía no todos a la vez, y aparecen dos indicios nuevos: los párrafos acaban como en una lengua y la
tinta acompaña al orden de los pliegos que sale de las palabras.

- **Varios rasgos ya no señalan una lengua.** Un escriba sin mensaje puede dar el orden de palabras del Voynich B (prueba 102), juntar palabras largas con largas si prefiere largos parecidos (prueba 104)
  y tener tantas palabras de un solo uso (prueba 110).
- **Ningún escriba sin mensaje lo imita entero.** El mejor acierta 4,2 de 8 rasgos que no se le enseñaron; las muestras del propio Voynich, 7,8 (pruebas 105 y 110).
- **Las palabras largas van con largas**, y eso no se ve en ninguno de los textos reales medidos, tampoco en el verso ni en manuscritos con sus líneas (pruebas 103 y 112).
- **Casi la mitad de las palabras raras son variantes de palabras comunes**: una letra cambiada o dos palabras juntas. Encaja con copiar retocando y también con cifrar con una tabla (prueba 111).
- **Los párrafos acaban como en una lengua**, con palabras más largas y más raras. Los generadores probados no lo hacen, pero tampoco tenían ningún gesto para ello (pruebas 108 y 109).
- **La tinta cambia a lo largo del orden de los pliegos que sale de las palabras** en el herbario A. Encaja con un trabajo por etapas; no demuestra que ese sea el orden de escritura (pruebas 107 y 113).

**Predicciones que fallaron.** Las tres de la prueba 108: se esperaba que las estrellas cerraran sus párrafos sin nada especial, y la palabra final es distinta en todo el libro. Dos de las cuatro de la 109, por muy
poco. Y la de la 113: se esperaba que la tinta no fuera con el orden.

**Lo que no se puede afirmar.** Que haya un mensaje, ni que no lo haya. Tampoco si el herbario A usa unas pocas costumbres que se repiten (prueba 106, sin decidir).

**Lo siguiente.** Dar al escriba sin mensaje un gesto al cerrar el párrafo y palabras raras en los extremos de la línea, y repetir la relación entre orden y tinta en otra sección.

---

### Pruebas 92 a 101 · 22 de diciembre de 2026

![Folio 88r con las etiquetas de seis raíces marcadas](docs/img/pruebas/092_101_etiquetas_f88r.jpg)

*Folio 88r, sección de farmacia. En azul, las etiquetas junto a las raíces: se comprobó si eran nombres de plantas del herbario, y no lo parecen (prueba 101). Beinecke MS 408, Yale University Library.*

**En una frase:** el Voynich B guarda un poco de orden entre palabras que los generadores sin significado probados casi alcanzan, pero
ninguno de los nuevos intentos de leerlo da resultado; el manuscrito sigue sin descifrarse.

- **No es un cifrado por piezas en las lenguas que se pudieron comprobar.** Si cada trozo de palabra fuera una letra, el método recuperaría
  textos en latín, italiano, occitano, catalán y alemán medio; con el Voynich no encuentra nada (pruebas 96 y 99).
- **El Voynich B tiene un resto de orden propio**, la mitad que una lengua típica. Está en la propia sucesión de palabras y en todas
  sus secciones. El mejor generador sin mensaje se queda a las puertas (pruebas 95, 97 y 98).
- **Cada hoja tiene varias costumbres independientes.** Prefiere unos signos a otros en muchas parejas, pero una preferencia no predice las
  demás. No son unos pocos signos equivalentes (pruebas 94 y 100).
- **Las etiquetas de la farmacia no parecen nombres de plantas** compartidos con el herbario (prueba 101).
- **Las fotos no bastan para saber cómo se fabricó.** Los calcos de pintura son del orden actual del libro, y no se ve qué se hizo primero,
  si el dibujo, la escritura o la pintura (pruebas 92 y 93, propuestas por Astra_6.3).

**Predicciones que fallaron.** En la prueba 100 se esperaba que las costumbres de la hoja estuvieran relacionadas y que la tinta no lo estuviera con
ellas: salió al revés. El vínculo con la tinta desaparece al descontar los signos de cada página y queda sin resolver.

**Lo que no se puede afirmar.** Que el resto de orden del Voynich B sea una lengua: el margen sobre los generadores es menor que el ruido de la
medida. Tampoco que el hebreo o un cifrado por sílabas queden descartados: el método no recupera sus propios controles (prueba 99).

**Lo siguiente.** Ajustar el generador sin mensaje al orden del Voynich B, para ver si ese orden se explica sin significado.

---

### Pruebas 85 a 91 · 22 de diciembre de 2026

![Folios 40v y 33r, las dos hojas de un mismo pliego](docs/img/pruebas/085_091_pliego_f40v_f33r.jpg)

*Folios 40v y 33r. Hoy están separados en el libro, pero son la misma pieza de pergamino, doblada: un pliego. Se comprobó si las dos hojas de cada pliego comparten montaje, texto, pintura y tinta (pruebas 85 a 91). Beinecke MS 408, Yale University Library.*

**En una frase:** el texto, la tinta y el verde de las plantas cambian de pliego en pliego, lo que apunta a que el herbario se hizo pliego a
pliego; el manuscrito sigue sin descifrarse.

- **La tinta también va por pliegos.** Las dos hojas de un pliego se parecen en la tinta tanto como las dos caras de una misma hoja, y las
  páginas que hoy están enfrentadas en el libro, no (prueba 91).
- **Los pliegos parecen escritos sueltos**, no ya cosidos en cuadernillos (prueba 85), y el verde del herbario también cambia de pliego en
  pliego (prueba 87).
- **Lo que une el texto de un pliego es la forma de las palabras**, más que un vocabulario propio (prueba 88). Una sola obra real casi
  nunca da ese resultado; una mezcla de textos en dialectos distintos sí puede darlo.
- **Esa forma no cambia poco a poco** a lo largo del herbario, como lo haría una mano que evoluciona (prueba 90).
- **El principio de línea sigue sin explicarse del todo.** Elegir la primera palabra y añadirle un signo mejora el generador, pero no
  basta (prueba 86).

**Correcciones.** El control de la prueba 88 era demasiado optimista: un libro real de una sola obra también se clasifica como «costumbre
de forma» el 56 % de las veces. En la prueba 90, la regla sellada dio un «sí» a que hay pocas costumbres que se repiten; no resiste otras semillas
y se deja sin decidir.

**Lo que no se puede afirmar.** Que el texto carezca de significado: también lo explicarían una clave que cambia por pliego o fuentes con
ortografías distintas. Tampoco que texto, tinta y pintura cambien a la vez: no se ve vínculo entre ellos, pero con 21 pliegos solo se
vería uno muy fuerte (pruebas 89 y 91).

**Lo siguiente.** Medir la tinta y el texto por pliegos en otras secciones, para saber si la forma de las palabras cambia con la sesión.

---

### Pruebas 72 a 84 · 21 de diciembre de 2026

![Folios 23r y 57r, con dos plantas parecidas](docs/img/pruebas/072_084_plantas_f23r_f57r.jpg)

*Folios 23r y 57r, dos plantas parecidas según los rasgos medidos en las fotos. Se comprobó si las páginas con plantas parecidas tienen también textos parecidos, y no es así (pruebas 79 y 80). Beinecke MS 408, Yale University Library.*

**En una frase:** el manuscrito sigue sin descifrarse y no aparece ninguna lengua debajo, pero el texto parece hecho con
reglas y escrito pliego a pliego.

- **No aparece una lengua.** Con un diccionario estricto en quince lenguas, el Voynich queda al nivel de textos sin
  significado (prueba 77).
- **El texto no se relaciona con el dibujo de las plantas.** Las páginas con plantas parecidas no tienen textos más
  parecidos, ni siquiera con las imágenes a resolución completa (pruebas 79 y 80).
- **El escriba parece haber trabajado pliego a pliego.** Es el resultado más sólido de la tanda: las dos hojas de un pliego
  se parecen en el texto mucho más que otras dos del mismo cuadernillo, escriba y lengua de Currier (prueba 84). El color de
  los dibujos apunta a lo mismo, sin confirmar (prueba 82). Refuerza lo que ya proponían [Layfield y Davis (2026)](https://doi.org/10.4000/16k0a).
- **La inicial de cada línea sigue una regla del margen.** Depende de la inicial de la línea anterior, no de cómo termina
  esa línea (prueba 73).
- **Un procedimiento sin significado imita buena parte del texto, pero no todo.** El mejor generador reproduce de media 14,5
  de 19 rasgos (prueba 78). Falla sobre todo en el principio de línea; añadir un signo ahí lo arregla, pero estropea el
  vocabulario (prueba 83).

**Correcciones.** El enlace entre iniciales de línea no era un hallazgo nuevo: [tavie lo describió en 2024](https://www.voynich.ninja/thread-4343.html). La
prueba 49, sobre la tinta, pasa de «indicio débil» a «no concluyente».

**Lo que no se puede afirmar.** Que el texto carezca de significado: un contenido real que cambiara de tema por pliegos daría
el mismo resultado que un texto inventado copiando del pliego que se tiene delante. Tampoco se sabe en qué orden iban los
pliegos.

**Lo siguiente.** Entender cómo se elige la primera palabra de cada línea y ver si el parecido entre pliegos permite
reconstruir su orden original.

---

## Todas las pruebas, en orden

---

### 1 a 22 · ¿Hay una lengua debajo?

Se comparó el Voynich con lenguas de la época, con cifrados sencillos y con textos sin significado.

![Folio 75r con cinco palabras casi iguales seguidas](docs/img/pruebas/001_022_palabras_repetidas_f75r.jpg)

*Folio 75r. En azul, cinco palabras casi iguales seguidas (qokeedy qokeedy qokedy qokedy qokeedy): ninguna lengua medida repite tanto. Beinecke MS 408, Yale University Library.*

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 1 | Sustitución simple | Descartada |
| 2 | Cifrado verboso con homófonos | Descartada |
| 3 | Texto sin significado | No demostrada, pero es la que mejor encaja |
| 4 | Código silábico | Muy improbable |
| 5 | Autocopia mejorada | No reproduce el Voynich |
| 6 | Etiquetas y dibujos | Relación débil con los dibujos |
| 7 | Cifrados y disfraces de la época | Casi todos descartados |
| 8 | Alemán medieval | Sin indicios de alemán medieval |
| 9 | Occitano e italiano antiguo | Sin indicios de occitano ni de italiano antiguo |
| 10 | Hebreo medieval | Sin indicios de hebreo medieval |
| 11 | Árabe medieval | Sin indicios de árabe medieval |
| 12 | Catalán medieval | Sin indicios de catalán medieval |
| 13 | Veneciano y milanés antiguos | Sin indicios de dialectos del norte de Italia |
| 14 | Arco alpino | Sin indicios de lenguas alpinas |
| 15 | Turco anatolio antiguo | Sin indicios de turco anatolio |
| 16 | El Voynich barajado | El orden de las palabras no aporta nada |
| 17 | El orden de las palabras, por escriba y sección | Orden débil, no nulo |
| 18 | Una copiadora con reglas de línea | Reproduce la línea, no el orden |
| 19 | La clave en páginas apartadas | Sin indicios |
| 20 | El Voynich barajado con otras lenguas | El orden no aporta nada |
| 21 | Otras transliteraciones | La huella se mantiene |
| 22 | Persa y chagatai | Sin indicios |

---

### 23 a 46 · Dibujos, etiquetas y otras explicaciones

Se buscó relación con los dibujos y se probaron generadores, cifrados con reglas, números y textos raros de la época.

![Folio 71r, una rueda del zodíaco con una etiqueta junto a cada figura](docs/img/pruebas/023_046_zodiaco_f71r.jpg)

*Folio 71r, una rueda del zodíaco. Cada figura lleva una estrella y una etiqueta: se comprobó si eran un calendario numerado, y no lo son (prueba 30). Beinecke MS 408, Yale University Library.*

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 23 | Los dibujos del herbario y su texto | Sin relación detectable |
| 24 | Un generador al estilo de Bouchard | Imita el orden, pero deja huella |
| 25 | ¿Espacios falsos? | Explica las letras de contacto, no la forma |
| 26 | Un generador combinado | No hay un punto que encaje |
| 27 | La línea como unidad | Cada línea es una unidad |
| 28 | El cifrado Naibbe | Reproduce la forma, no la secuencia |
| 29 | Latín medieval con sus abreviaturas | Sin indicios, pero explica parte del efecto de línea |
| 30 | ¿Son las etiquetas del zodíaco un calendario? | No es un calendario numerado |
| 31 | Un cifrado que reinicia la clave en cada línea | Explica la línea como unidad, no el resto |
| 32 | Autoclave por línea con autocopia | Se acerca más, pero las nulas diluyen las letras de contacto |
| 33 | Texto llano de entradas cortas | El cruce entre líneas desaparece; el resto no cambia |
| 34 | Tres gestos del escriba | Cada gesto arregla su rasgo, pero se pasa |
| 35 | Galimatías escrito por personas | No tiene los rasgos de línea del Voynich |
| 36 | Tablero conjunto y búsqueda de parámetros | Ajustado, el escriba llega a 9 de 12 rasgos en textos nuevos |
| 37 | ¿A y B, el mismo cifrado con dos claves? | A y B difieren más que dos claves de este cifrado |
| 38 | Una palabra del texto por línea | Líneas demasiado cortas o demasiadas nulas |
| 39 | ¿Un acróstico? | La inicial de cada línea depende de la de la línea anterior (descrito antes por tavie, 2024) |
| 40 | ¿Cada línea, un registro de tabla? | No hay campos fijos visibles |
| 41 | Nomenclátor con palabras de casillas | Conserva la entropía y la secuencia de la lengua |
| 42 | ¿Palabras que son números? | Vocabulario diez veces menor |
| 43 | La tinta al principio y al final de la línea | Sin señal a esta resolución |
| 44 | Las «voces mágicas» del Ars notoria | Parecen nombres de una lengua, no Voynich |
| 45 | La Lingua ignota de Hildegarda | Solo coincide en los finales |
| 46 | Chino clásico con tonos | Iguala la entropía y las repeticiones, pero no el resto |

---

### 47 a 71 · La primera letra de cada línea

Se estudió por qué la inicial de una línea depende de la de la línea anterior.

![Folio 44v con la primera letra de cada línea marcada](docs/img/pruebas/047_071_iniciales_f44v.jpg)

*Folio 44v. En azul, la primera letra de cada línea: se evita repetir la de la línea anterior y se prefieren ciertas parejas (pruebas 47 a 71). Beinecke MS 408, Yale University Library.*

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 47 | El enlace de las iniciales, por escriba y sección | Lo hacen tres escribas en cuatro secciones |
| 48 | El escriba ajustado, frente a cada sección y con rasgos nuevos | Pasa el examen de las secciones; falla el de las iniciales |
| 49 | La tinta palabra a palabra, a 2000 px | No concluyente: no se demuestra recarga al empezar línea |
| 50 | El escriba con una regla de alternancia en la inicial | Una regla sencilla da el signo; la fuerza, no del todo |
| 51 | ¿Comparten los escribas los sustitutos de la inicial? | Sí se comparten; la tabla común predice a otros escribas, pero no toda la fuerza |
| 52 | El enlace de las iniciales en otras transliteraciones | Se mantiene en las tres |
| 53 | ¿Lo explica el lugar de la línea o la maqueta? | No: sobrevive a todos los controles |
| 54 | ¿Qué parte de la línea lleva el enlace? | La primera letra, y nada más |
| 55 | La tabla común en todas las líneas (predicción registrada) | Da la fuerza, pero pierde la evitación |
| 56 | ¿Está el texto escrito en rejilla? | No: solo la primera palabra |
| 57 | ¿Secuencias de iniciales que se repiten en columna? | Nada más allá de las parejas |
| 58 | ¿Lleva la inicial un contador oculto? | No: eco de las parejas y deriva |
| 59 | Corrección del barajado de las iniciales | Cambian las cifras; las conclusiones se mantienen |
| 60 | Las dos reglas de iniciales a la vez (predicción registrada) | La más cercana hasta ahora, pero la predicción no se cumple entera |
| 61 | ¿De dónde sale la tabla de iniciales? | Es una tabla propia del margen |
| 62 | ¿Enlazan las iniciales los copistas medievales? (líneas reales) | No |
| 63 | ¿Y la poesía, con sus versos reales? | No, aunque se detecta la rima |
| 64 | ¿Cruza la cadena los párrafos y las páginas? | Se corta en cada párrafo |
| 65 | ¿Se escribió aparte la columna de iniciales? | No: la tinta va con la línea |
| 66 | Etiquetas, radios y anillos | Solo enlazan las líneas de párrafo |
| 67 | Ajuste fino de la regla combinada (predicción registrada) | Cumple cuatro de cinco predicciones |
| 68 | ¿Forma de los signos u orden de alfabeto? | Ninguna de las dos |
| 69 | ¿Es un mensaje la columna de iniciales? | No, en 26 lenguas |
| 70 | ¿Tiene otra tabla el escriba 2 en el herbario B? | No: la misma tabla, con pocas líneas |
| 71 | ¿Son q, o y d una clase propia? | No: sobre todo frecuencia; pesa más la q |

---

### 72 a 84 · Reglas del escriba, plantas y primeros pliegos

Se afinó la regla de las iniciales y se midió si el texto va con las plantas o con los pliegos. [Imagen y conclusiones](#pruebas-72-a-84--21-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 72 | ¿Tiene el escriba 3 una tabla propia? (predicción sellada) | No informativa (potencia 0,28); sin indicio de tabla del escriba |
| 73 | ¿Depende la inicial del final de la línea anterior? | No: regla de margen; en B el final cambia al cerrar párrafo |
| 74 | ¿Qué tienen en común las líneas que empiezan por q? | Casi nada: son una inicial, no un tipo de línea |
| 75 | ¿Por qué prefieren ciertas iniciales la 2.ª línea y otras longitudes? | Por la línea de arriba y la primera palabra |
| 76 | ¿Cambia la tabla a lo largo del libro? | Deriva lenta solo en el herbario A |
| 77 | Diccionario estricto en todas las lenguas | Sin indicios: el exceso son palabras cortas |
| 78 | Generador sin significado completo, con la regla del margen | 14,5 de 19 rasgos; falla el principio de línea |
| 79 | Rasgos finos de las plantas y vocabulario | Sin relación tras los controles |
| 80 | Detalle de las plantas a resolución completa (predicción sellada) | Sin relación: se cumple la predicción |
| 81 | El último signo al cerrar párrafo, por escriba y sección | Sobre todo de las estrellas del escriba 3 |
| 82 | ¿Se reconocen los pliegos solo por los dibujos? (predicción sellada) · *Propuesta: Astra_6.3* | Indicio sin confirmar en el contorno; el color se parece más dentro del pliego |
| 83 | El generador con un gesto al empezar la línea (predicción sellada) | Arregla el principio de línea, pero estropea el vocabulario |
| 84 | ¿Cambia el texto por pliegos o por páginas seguidas? (predicción sellada) | Por pliegos, sí; por páginas seguidas, no está claro |

---

### 85 a 91 · Los pliegos

Se comprobó si el herbario se escribió y se pintó pliego a pliego. [Imagen y conclusiones](#pruebas-85-a-91--22-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 85 | ¿Cómo estaban montados los pliegos al escribir? (predicción sellada) | Como pliegos sueltos, no como cuadernillos; el orden concreto no se distingue |
| 86 | ¿Cómo se elige la primera palabra de cada línea? (predicción sellada) | Elegir y añadir mejora el gesto de la 83, pero no basta |
| 87 | ¿Se pintó el herbario pliego a pliego? (predicción sellada) | Sí en el tono del verde; son las mismas páginas de la 82 |
| 88 | ¿Qué une el texto de cada pliego? (predicción sellada) | La forma de las palabras más que un vocabulario propio; no descarta el significado |
| 89 | ¿Van juntos el texto y la pintura de los pliegos? (predicción sellada) | Sin vínculo a la vista; solo descarta uno fuerte |
| 90 | ¿La forma cambia de un pliego a otro poco a poco o a saltos? (predicción sellada) | No poco a poco; si son pocas costumbres que se repiten, sin decidir |
| 91 | ¿Cambia la tinta de un pliego a otro, y va con el texto? (predicción sellada) | La tinta va por pliegos; su vínculo con el texto queda sin resolver |

---

### 92 a 101 · Fabricación, cifrado por piezas y orden de las palabras

Se buscaron huellas de cómo se hizo el libro, se intentó leer el texto por piezas y se midió el orden que guarda. [Imagen y conclusiones](#pruebas-92-a-101--22-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 92 | ¿Estuvieron en contacto las dos caras interiores de cada pliego? (predicción sellada) · *Propuesta: Astra_6.3* | Sin señal: los calcos de pintura son del orden actual del libro |
| 93 | ¿Se ve en las fotos qué se hizo primero, dibujo, escritura o pintura? (piloto) · *Propuesta: Astra_6.3* | No es viable con fotos; la escritura esquiva la pintura, pero eso no da el orden |
| 94 | ¿Hay signos equivalentes (homófonos) que se eligen por hoja o por pliego? (predicción sellada) | No son unos pocos: la costumbre de cada hoja mueve muchos signos a la vez y unirlos explica el 18 % del parecido de pliego |
| 95 | ¿Aparece una lengua al quitar las palabras que parecen copiadas? (predicción sellada) | No: el orden baja al filtrar; el Voynich B ya tenía algo de orden más allá de las letras de contacto |
| 96 | ¿Se rompe el Voynich si se ataca como un Naibbe, en latín o italiano? (predicción sellada) | No: el ataque rompe dos Naibbe de prueba (92-94 % de palabras), pero no el Voynich |
| 97 | ¿Reproduce un generador sin significado el orden de palabras del Voynich B? (predicción sellada) | Ninguno de los cuatro, pero por muy poco: el escriba de la prueba 78 llega en el 4 % de sus textos |
| 98 | ¿Dónde está ese orden: en la página, en el sitio de la línea o en una sección? (predicción sellada) | En la propia sucesión de palabras y por todo el B |
| 99 | ¿Encaja con occitano, catalán, alemán medio o hebreo, o con piezas de una sílaba? (predicción sellada) | No con las tres primeras; el hebreo y las sílabas quedan sin comprobar, porque el método no recupera sus controles |
| 100 | ¿Es una sola cosa la costumbre de cada hoja, y va con la tinta? (predicción sellada) | Son varias independientes; el vínculo con la tinta desaparece al descontar los signos y queda sin resolver |
| 101 | ¿Son nombres de plantas las etiquetas de la farmacia? (predicción sellada) | Sin señal: no coinciden con el principio de las páginas del herbario ni de sus párrafos |

---

### 102 a 113 · ¿Puede un texto sin mensaje imitarlo todo?

Se puso a prueba un escriba sin mensaje, rasgo por rasgo, y se buscaron indicios que no pudiera dar. [Imagen y conclusiones](#pruebas-102-a-113--22-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 102 | ¿Alcanza un escriba sin mensaje, ajustado, el orden de palabras del Voynich B? (predicción sellada) | Sí, con una de cuatro variantes: el orden deja de apuntar a una lengua; no explica que las palabras largas vayan con largas |
| 103 | ¿Por qué en el Voynich las palabras largas van con largas? (predicción sellada) | Es la palabra de al lado, en todo el manuscrito, y más del triple que en 26 textos reales; la mitad va con las letras que se tocan |
| 104 | Letras de contacto y espacios de más, juntos, ¿juntan largas con largas? (predicción sellada) | No bastan: dan una cuarta parte del efecto; sí lo alcanza un escriba sin mensaje que prefiere largos parecidos |
| 105 | ¿Puede un escriba sin mensaje imitar todos los rasgos a la vez? (predicción sellada) | Casi en los 24 que se afinan (21,5), pero no en los 8 reservados (3,8): repite demasiado las palabras raras |
| 106 | ¿Usa el herbario A unas pocas costumbres de escritura que se repiten? (predicción sellada) | Sigue sin decidirse: la medida nueva acierta lo mismo que la de la prueba 90 |
| 107 | ¿Se parecen unos pliegos a otros siguiendo algún orden? (predicción sellada) | Con el texto solo no se puede saber; tampoco se ve que el herbario A se acerque al B |
| 108 | Los finales de las estrellas, ¿son la fórmula de una lista de entradas? (predicción sellada) | La palabra final es distinta, pero en todo el libro: no apunta a una lista (fallan las tres predicciones) |
| 109 | En textos reales, ¿la última palabra del párrafo también es más rara y más larga? (predicción sellada) | Sí: en esto el Voynich se comporta como una lengua, y los generadores probados no (fallan dos de cuatro predicciones, por poco) |
| 110 | ¿Hay un escriba sin mensaje que dé tantas palabras de un solo uso como el Voynich? (predicción sellada) | Sí, pero sigue sin imitar al Voynich: 4,2 de 8 rasgos reservados |
| 111 | ¿Dónde están las palabras de un solo uso y a cuáles se parecen? (predicción sellada) | Casi la mitad son variantes de palabras comunes, mucho más que en cualquier texto real medido |
| 112 | ¿Junta el verso palabras de largo parecido más que la prosa? (predicción sellada) | No: ni el verso ni los manuscritos con sus líneas se acercan al Voynich |
| 113 | ¿Va con la tinta el orden de los pliegos recuperado en la 107? (predicción sellada) | Sí: la tinta cambia a lo largo de ese orden (falla la predicción); no demuestra que sea el de escritura |

---

### 114 a 123 · Ideas de otros autores, finales, listas y trazo

Se terminaron las preguntas que dejó la tanda anterior y se comprobaron cinco ideas publicadas por otros autores. [Imagen y conclusiones](#pruebas-114-a-123--23-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 114 | ¿Basta un gesto al cerrar el párrafo para que un texto sin mensaje acabe como el Voynich? (predicción sellada) | En lo principal, sí: juntar dos palabras en uno de cada cinco cierres; pero acierta 4 de 6 rasgos reservados |
| 115 | ¿Conserva un texto real cifrado esos finales de párrafo? (predicción sellada) | Sí, si el cifrado respeta las palabras; el Naibbe pierde la rareza en los nueve textos y el largo en ocho (falla una predicción) |
| 116 | ¿Qué trozos se juntan en las palabras «pegadas», y dónde? (predicción sellada) | No hay regla: son los trozos que daría el azar (fallan dos predicciones) |
| 117 | ¿Juntan las listas palabras de largo parecido, como el Voynich? (predicción sellada) | Las listas de nombres medidas, no; las voces mágicas del Ars notoria, sí: primer texto real que lo hace (falla una predicción) |
| 118 | ¿Va también el grosor del trazo con el orden de los pliegos? (predicción sellada) | No: el trazo no confirma lo que decía la tinta |
| 119 | ¿Son «p» y «f» otras letras disfrazadas en la primera línea? (predicción sellada) | En el B, no; en el A, la «p» ocupa el sitio de la «k», pero en otras palabras (falla una predicción) |
| 120 | ¿Puede un texto sin mensaje tener «palabras de tema»? (predicción sellada) | Sí: basta con copiar de lo que se tiene a la vista |
| 121 | ¿Cambian las letras a lo largo de la línea, y solo en el Voynich? (predicción sellada) | Sí, en todas las secciones; también en el verso, pero no en la prosa ni en los escribas sin mensaje |
| 122 | ¿Qué son los espacios dudosos, y es raro que tantas palabras se partan en dos? (predicción sellada) | Son intermedios de verdad; que se partan es, sobre todo, cosa del azar (fallan dos predicciones) |
| 123 | ¿Hay «claves de Neal» en las primeras líneas? (predicción sellada) | Solo en las estrellas, y mucho más débiles de lo publicado: 1,19 veces lo esperado |

---

### 124 a 128 · El escriba y la línea, cifrados que respetan las palabras, tinta y sílabas

Las cinco preguntas que quedaron abiertas en la tanda anterior. [Imagen y conclusiones](#pruebas-124-a-128--23-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 124 | ¿Puede el escriba sin mensaje hacer también lo que pasa en la línea? (predicción sellada) | Consigue los dos rasgos que le faltaban, pero sigue sin imitar al Voynich: 23,5 de 32 rasgos y 4,8 de ocho nuevos |
| 125 | ¿Hay un cifrado que respete las palabras y dé las demás rarezas del Voynich? (predicción sellada) | Ninguno de los probados: el mejor acierta 11,8 de 32 rasgos, y un escriba sin mensaje, 25,1 |
| 126 | ¿Qué cambia entre la «k» y la «p» en las primeras líneas? (predicción sellada) | No es un cambio fijo de letra ni de grupo; en la segunda línea la «k» ya es normal |
| 127 | ¿Se recargaba la pluma al empezar la línea? A resolución completa (predicción sellada) | No se ve ninguna recarga; una bajada de dos niveles se habría visto casi siempre (falla una predicción) |
| 128 | ¿Encaja el Voynich con el hebreo o con un cifrado por sílabas, con un método que sí los lee? (predicción sellada) | No: el método lee el 96 % del control hebreo y el 74 % del italiano por sílabas, y el Voynich se queda muy lejos de su señal. El latín por sílabas sigue sin poder comprobarse |

---

### 129 a 138 · Primeras líneas, relleno, escribas, latín por sílabas, dibujos y tinta

Las preguntas que quedaron abiertas en la tanda anterior y las que salieron de sus respuestas. [Imagen y conclusiones](#pruebas-129-a-138--24-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 129 | ¿Tienen las primeras líneas del párrafo un vocabulario propio, y es el mismo en todas las secciones? (predicción sellada) | Se reconocen en todo el libro, pero sobre todo por unos pocos signos: más «p», «f» y «sh» |
| 130 | ¿Cuánto relleno copiado necesita un cifrado para parecerse al Voynich, y se podría leer aún? (predicción sellada) | Lo acerca (de 8,4 a 16,9 rasgos de 32) sin alcanzarlo, y el mensaje aún se podría leer con la clave |
| 131 | ¿Se puede corregir lo que aún le falla al escriba sin mensaje? (predicción sellada) | Se corrigen los cinco fallos, pero no se parece más al Voynich en los rasgos que nadie ajustó |
| 132 | ¿Encaja el Voynich con un latín cifrado por sílabas, con un método que sí lo lee? (predicción sellada) | No: el método lee la mitad de su control y el Voynich B da menos señal que dos textos sin mensaje. El A no se pudo examinar |
| 133 | ¿Cambian los dibujos del herbario siguiendo el orden de los pliegos? (predicción sellada) | No: ni la forma de las plantas ni la pintura |
| 134 | El «sh» de más en las primeras líneas, ¿es un adorno de «ch» o son otras palabras? (predicción sellada) | Parece un adorno que se apaga a lo largo de la línea, salvo en las palabras con «p» (fallan dos predicciones) |
| 135 | ¿Habríamos leído, sin la clave, un mensaje cifrado y escondido entre relleno copiado? (predicción sellada) | Sí, hasta con un 80 % de relleno; el Voynich da lo mismo que un texto sin mensaje |
| 136 | ¿Hasta dónde llega la mejor mezcla de cifrado y relleno copiado? (predicción sellada) | Hasta 20,4 de 32 rasgos; un escriba sin mensaje llega a 25,8 |
| 137 | ¿Imita el escriba sin mensaje también el Voynich A, o solo el B? (predicción sellada) | A ninguno: acierta 24,8 y 24,0 de 32 rasgos, y ajustarlo al A apenas lo mejora (falla una predicción) |
| 138 | La tinta de las mismas palabras en hojas distintas, ¿va con la costumbre de cada hoja? (predicción sellada) | No se confirma, y tampoco la explican los signos: quedan 15 pliegos y solo se verían relaciones fuertes |

---

### 139 a 143 · Explicar es predecir: la cuenta entera en bits

Un solo modelo intenta acertar cada palabra en pliegos que no ha visto, y se mide lo que ahorra cada cosa que sabemos. [Imagen y conclusiones](#pruebas-139-a-143--24-de-diciembre-de-2026).

| Prueba | Pregunta | Veredicto |
|:--:|:--|:--|
| 139 | ¿Distingue la medida nueva un texto con mensaje de uno sin mensaje? Solo con controles (predicción sellada) | Solo si el mensaje ocupa todas las palabras; con la mitad o con un 20 % no lo ve, y la puerta anunciada no se pasa (falla una predicción) |
| 140 | ¿Qué explica la escritura del Voynich: el sitio en la línea, la copia o el retoque? (predicción sellada) | El sitio en la línea, más que en ningún control; copiar y retocar, muy poco (falla una predicción) |
| 141 | ¿Ayuda saber qué palabras van delante a acertar la siguiente? (predicción sellada) | No: 0,000 bits por palabra en los tres bloques, menos que cualquier lengua y que un mensaje en todas las palabras (falla una predicción) |
| 142 | Si «a» y «o», «ch» y «sh», «l» y «r», «k» y «t» fueran el mismo signo, ¿aparecería orden o un mensaje? (predicción sellada) | No, ni por separado ni juntos; el método sí recupera variantes puestas por nosotros |
| 143 | ¿Ve un predictor sin teoría algo que nuestro modelo no recoge? (predicción sellada) | No: aciertan lo mismo, con menos de 0,1 bits de diferencia |

![Lo que queda](docs/img/es/remains.jpg)

*Las diapositivas son del vídeo narrado que resume las primeras 71 pruebas (pendiente de actualizar).*

## Hallazgos principales

![Portada](docs/img/es/cover.jpg)

1. **Ninguna lengua detectada con los métodos probados.**
   - El programa de sustitución simple recupera entre el 99,8 % y el 100 % de las palabras de latín y español reales
     cifrados así, pero en el Voynich solo encuentra coincidencias de azar.
   - Un cifrado verboso con homófonos rompe textos reales cifrados de esa manera, pero en el Voynich no hace nada mejor
     que el azar.
   - 25 textos en lenguas próximas a la fecha del manuscrito (hacia 1404-1438) no dan ninguna señal:
     - latín;
     - italiano antiguo y occitano antiguo;
     - alemán medio;
     - hebreo y árabe medievales;
     - catalán;
     - veneciano, milanés y piamontés;
     - alemánico y romanche;
     - turco anatolio antiguo;
     - persa y chagatai.
   - Atacado como un cifrado Naibbe en latín o italiano antiguo, no se rompe, aunque el mismo ataque rompe textos cifrados así
     (prueba 96). Quitar las palabras que parecen relleno copiado tampoco deja ver una lengua (prueba 95).
   - El mismo modelo tampoco encaja con occitano, catalán ni alemán medio. Con hebreo y con piezas de una sílaba no se pudo comprobar
     (prueba 99). Con un método mejor, que sí
     lee sus controles, tampoco encajan el hebreo ni el italiano por sílabas; tampoco el latín por sílabas en el Voynich B (prueba 132); el A no se ha podido examinar.
   - Un mensaje en latín o italiano cifrado letra a letra se lee sin la clave aunque cuatro de cada cinco palabras sean relleno copiado; en el Voynich no sale nada (prueba 135).
   - Las etiquetas de la farmacia no coinciden con las palabras que abren las páginas del herbario, como harían si las dos fueran
     nombres de plantas (prueba 101).
2. **Parece una lengua, casi.** La frecuencia de las palabras sigue la ley de Zipf, pero:
   - las letras son demasiado predecibles (2,11 bits, frente a 3,04-3,32 en las lenguas reales);
   - la misma palabra se repite seguida unas 20 veces más;
   - las palabras se construyen con piezas en posiciones fijas.
3. **La línea es una unidad.**
   - El orden de las palabras aporta solo 0,06-0,14 bits, frente a 0,09-0,54 en las lenguas.
   - Casi todo ese orden está en las letras que se tocan entre palabras vecinas.
   - En Currier B queda algo más, la mitad que en una lengua típica: está en la propia sucesión de palabras y por todas sus
     secciones. Los generadores sin significado probados se quedan a las puertas (pruebas 97 y 98), pero uno ajustado
     lo alcanza sin perder los demás rasgos: esa cantidad de orden no señala una lengua (prueba 102).
   - Una palabra larga atrae a otra larga justo al lado, y una corta a otra corta, en A, en B y en todas las secciones de B. El signo ya lo
     publicaron Gaskell y Bowern (2022); lo nuevo es que no viene de la página ni de la línea, y que su tamaño es más del triple que en
     26 textos reales. La mitad va con las letras que se tocan (prueba 103). Un texto sin mensaje puede alcanzarlo, pero solo con un gesto puesto a
     propósito: preferir palabras de largo parecido a la anterior (prueba 104). El verso y los manuscritos con sus líneas tampoco se acercan (prueba 112). Las voces mágicas del
     *Ars notoria* sí: es el único texto escrito por personas, de los medidos, que lo alcanza (prueba 117).
   - Unas letras tiran al principio de la línea y otras al final, en todas las secciones; pasa también en el verso, pero no en la prosa (prueba 121). Un escriba sin mensaje puede imitarlo si elige las palabras por su primera letra (prueba 124).
   - Afinar el generador sin mensaje con 24 rasgos a la vista no lo acerca al Voynich en otros ocho que no se le enseñaron: acierta 3,8, casi como antes.
     Sobre todo, repite demasiado las palabras raras (prueba 105). Otro escriba sin mensaje sí da tantas palabras de un solo uso, pero sigue
     fallando en la mitad de los rasgos que no se le enseñaron (prueba 110).
   - Casi la mitad de las palabras de un solo uso son una palabra común con una letra cambiada o dos comunes juntas; en los textos reales, una de cada cuatro como mucho. Encaja con copiar
     retocando y también con cifrar con una tabla (prueba 111).
   - La dependencia más fuerte entre palabras está dentro de la línea. Entre una línea y la siguiente no hay ninguna.
   - En Currier B la línea que cierra párrafo acaba más en «y» y menos en «m», sobre todo en las estrellas del escriba 3
     (pruebas 73 y 81). La última palabra de cada párrafo es más rara que las de en medio de línea y empieza y acaba de otra manera, pero en todo el
     libro: no indica que las estrellas sean una lista de entradas (prueba 108). En textos reales pasa algo parecido, y en los generadores sin mensaje
     probados no (prueba 109), salvo que se les dé un gesto para ello (prueba 114). El cifrado de Naibbe lo pierde (prueba 115).
   - Un cifrado que solo cambia letras por piezas, palabra por palabra, no da las repeticiones, ni las vecinas parecidas, ni el enlace de las iniciales (prueba 125).
   - En la primera línea de cada párrafo del Voynich A faltan la mitad de las «k» y sobran «p», pero ningún cambio fijo de letra o de grupo lo explica (pruebas 119 y 126).
4. **Las iniciales de línea se enlazan** (pruebas 39 y 47-76). El efecto lo describió antes tavie, en agosto de 2024
   ([voynich.ninja](https://www.voynich.ninja/thread-4343.html)); hasta el 21-12-2026 este README lo llamaba «nuevo» por error.
   - La primera letra de una línea depende de la de la línea anterior, con 0,09-0,18 bits.
   - Las líneas evitan repetir la inicial anterior: en el herbario A, el 5,7 % de las líneas seguidas empiezan igual,
     frente al 14,1 % que daría el azar (cifra corregida en la prueba 59).
   - Se mantiene con las transliteraciones de Takahashi y Claston y frente a controles de lugar, longitud y maqueta
     (pruebas 52-53). Está solo en el primer signo: no hay rejilla, ni rima, ni contador (pruebas 54 y 56-58).
   - Lo hacen tres de los escribas identificados por Lisa Fagin Davis (2020), en cuatro secciones. Ninguna de las 25
     lenguas lo hace.
   - Las parejas de iniciales preferidas (o-q, d-q, q-c…) son las mismas en todos los escribas y en Currier A y B:
     - la correlación media es 0,44 (z 6,6);
     - una tabla sacada solo del escriba 1 predice las preferencias de los escribas 2 y 3, en una comprobación
       registrada de antemano;
     - esa tabla no es la gramática de dentro de las líneas (r ≤ 0,21): es una regla propia del margen (prueba 61);
     - el herbario B del escriba 2, el único grupo que la regla no reprodujo, tiene la misma tabla: solo tiene pocas
       líneas (prueba 70);
     - q, o y d, los sucesores preferidos más comunes, no son una clase propia; la pieza mayor de la regla es si la
       línea siguiente empieza por q (pruebas 68 y 71);
     - no hay indicio de una tabla propia del escriba 3, y la tabla solo cambia despacio dentro del herbario A
       (pruebas 72 y 76).
   - Es una regla del margen: la inicial no depende de cómo acaba la línea de arriba, mientras que en los manuscritos
     latinos sí (prueba 73).
   - Nadie más lo hace: los manuscritos latinos con sus líneas reales (CREMMA) y siete textos en verso no tienen enlace
     (pruebas 62 y 63). Se corta en cada párrafo, no aparece en etiquetas ni radios, y la tinta no muestra una pasada
     aparte (pruebas 64-66). La columna de iniciales no es un mensaje escondido en ninguna de 26 lenguas (prueba 69).
5. **El modelo que más se acerca es un escriba sistemático.**
   - El escriba cifra con una clave que vuelve a empezar en cada línea y rellena con palabras copiadas.
   - Ajustado con dos textos, reproduce 9 de 12 rasgos en textos nuevos.
   - Con una regla que elige la inicial de la línea con la tabla común (pruebas 55 y 60), alcanza en textos nuevos el
     enlace y la evitación del Voynich. Calibrada con cuatro textos, cumple cuatro de cinco predicciones registradas
     en otros cuatro textos nuevos (prueba 67).
   - Un generador sin significado completo, con esa regla, deja 14,5 de 19 rasgos dentro de las bandas del Voynich
     (sin la regla, 11,7); sigue sin reproducir el efecto de principio de línea (prueba 78).
6. **La tinta.**
   - A 500 px no hay señal al empezar la línea. A resolución completa y descontando la forma de las palabras, tampoco: una bajada de dos niveles se habría visto casi siempre (prueba 127).
   - A 2000 px no se demuestra que la pluma se recargara al empezar línea: comparadas en las mismas líneas, la primera
     palabra se ve más oscura que la última en los rectos, pero no en los versos (corregido el 21-12-2026).
   - La tinta va por pliegos: las dos hojas de un pliego se parecen tanto como las dos caras de una hoja (prueba 91, predicción
     sellada, p 0,0016).
7. **Los dibujos.** Con el color y el reparto de la pintura (prueba 23), con la forma de la planta (prueba 79) y con el
   detalle a resolución completa (prueba 80, predicción sellada), el texto no se parece más entre páginas con plantas
   parecidas una vez controlados lengua, escriba y cuadernillo.
8. **Los pliegos.** Las dos hojas de un pliego se parecen más en el texto que dos hojas cualesquiera del mismo cuadernillo,
   escriba y lengua (prueba 84, predicción sellada, z 6,7): el escriba parece haber trabajado pliego a pliego, como ya
   proponían Layfield y Davis (2026). No dice nada del significado.
   - En las simulaciones, lo que más se le parece son pliegos sueltos, no cuadernillos (prueba 85). El verde y la tinta también van
     por pliegos (pruebas 87 y 91).
   - Los une la forma de las palabras más que un vocabulario propio (prueba 88), y esa forma no cambia poco a poco (prueba 90).
   - Los calcos de pintura son los del orden actual del libro: no se ven entre las caras interiores de los pliegos que hoy no se tocan
     (prueba 92). No descarta que se escribieran sueltos.
   - La escritura esquiva la pintura, pero las fotos no muestran cuál se hizo primero (prueba 93, piloto).
   - No son unos pocos signos equivalentes: cada hoja tiene una costumbre que cambia muchos signos a la vez, y unir las parejas
     explica solo el 18 % del parecido de los pliegos (prueba 94).

![Las iniciales de línea se enlazan: folio 44v](docs/img/es/initials.jpg)

![Las lenguas de la época, una a una](docs/img/es/languages.jpg)

## Dónde leer los resultados

| Archivo | Qué es |
|:--|:--|
| [`docs/intro.es.md`](docs/intro.es.md) | Introducción: el manuscrito, su historia, las hipótesis y todas las pruebas, para empezar por aquí |
| [`video/index.html`](video/index.html) | Infografía de contexto: la historia del manuscrito, las hipótesis principales y los intentos fallidos de descifrarlo |
| [`informes/informe_voynich_es.html`](informes/informe_voynich_es.html) | Informe completo en español: las 143 pruebas, con método, tablas y figuras (HTML autónomo) |
| [`informes/informe_voynich_en.html`](informes/informe_voynich_en.html) | El mismo informe en inglés |
| [`informe_voynich.md`](informe_voynich.md) | Registro de trabajo, prueba a prueba, con cada orden y cada semilla |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Procedencia de cada archivo externo: URL, fecha, licencia o derechos y SHA-256 |
| [`resultados/`](resultados/) | Resultados de cada prueba en CSV |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Índice de las pruebas, una fila por prueba: título y veredicto (español e inglés), fecha, scripts, semillas, archivos de resultados, predicción registrada, orden para repetirla y enlace a cada informe |
| [`resultados/SHA256SUMS`](resultados/SHA256SUMS) | Huella SHA-256 de cada archivo de resultados, comprobable con `shasum -a 256 -c` |

GitHub muestra los archivos HTML como código fuente: para leer los informes, hay que descargarlos y abrirlos en el
navegador.

## Organización del repositorio

```
analisis/      Scripts de Python: uno por prueba (prueba_*.py, hipotesis_*.py), motores comunes y generadores de informes
resultados/    Resultados de cada prueba en CSV y JSON, y algunos recortes de imagen
figuras/       Figuras de estadística básica
informes/      Informes HTML autónomos (español e inglés)
datos/         PROCEDENCIA.md: procedencia de cada archivo externo (los archivos no se incluyen)
docs/img/      Imágenes de los README (docs/img/es/, en español)
video/         Infografía de contexto (original en español y traducción al inglés), que es también la introducción del vídeo
```

## Cómo reproducirlo

**Requisitos:**
- Python 3.11 con numpy 2.4, scipy 1.17, matplotlib 3.10 y Pillow 12.1; las pruebas 99, 128, 132 y 135 necesitan además numba 0.65.
- La prueba 46 necesita además pypinyin 0.56.
- Los vídeos necesitan ffmpeg y la orden `say` de macOS.

**Datos.** Los archivos de origen no se incluyen, por su tamaño (alrededor de 1 GB) y porque varios tienen licencia
propia: CC BY-SA, CC BY-NC-SA, los derechos de las imágenes de la Biblioteca Beinecke y otras. Para reconstruirlos:
1. Descarga cada archivo de [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) en `datos/raw/` o `datos/referencia/`,
   como indica ese archivo.
2. Compruébalo con la huella SHA-256 que figura allí.
3. Ejecuta los scripts `analisis/preparar_*.py` para reconstruir `datos/derivados/`.

Las fuentes principales son:
- la transliteración Landini-Zandbergen ZL3b en EVA ([voynich.nu](https://www.voynich.nu/));
- Project Gutenberg, Wikisource, Sefaria, OpenITI y el Internet Archive para los textos en otras lenguas;
- las imágenes IIIF de la Biblioteca Beinecke.

**Órdenes.** Cada prueba se ejecuta con `python3 -I analisis/<script>.py .` desde la raíz del repositorio. La lista
completa y ordenada, con semillas y tiempos, está en el apartado «Reproducir» de [`informe_voynich.md`](informe_voynich.md).
Los informes se regeneran con:

```bash
python3 -I analisis/generar_informes.py .
```

Las pruebas 51, 55, 60 y 67 registraron su predicción antes de comprobarla, en
`resultados/prueba_sustitutos_prediccion.json`, `resultados/prueba_tabla_todas_prediccion.json`,
`resultados/prueba_reglas_combinadas_prediccion.json` y `resultados/prueba_ajuste_reglas_prediccion.json`. De cada una se guarda una copia del script en ese momento, con la
misma huella SHA-256.
Las cuatro llegaron a git en el mismo commit que sus resultados, así que git por sí solo no prueba que fueran antes; sus
huellas están en [`resultados/PREDICCIONES_SELLADAS.tsv`](resultados/PREDICCIONES_SELLADAS.tsv). Desde la prueba 72,
cada predicción se sella con un commit propio antes de comprobarla (`analisis/sellar_prediccion.py`).

**Índice, huellas y repeticiones.** [`docs/pruebas.csv`](docs/pruebas.csv) recoge cada prueba con sus scripts,
semillas, archivos de resultados y orden. Para comprobar una copia frente a las huellas publicadas y repetir pruebas en
una carpeta temporal:

```bash
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 70 71
```

El 2026-12-21 se repitieron 45 pruebas: 24 salen idénticas byte a byte, 19 iguales salvo la última cifra decimal y dos
(23 y 41) algo distintas, porque en ellas el orden de los conjuntos de Python (PYTHONHASHSEED) decide algunos sorteos;
ningún veredicto cambia. El detalle está en el apartado «Organización y comprobación» de
[`informe_voynich.md`](informe_voynich.md).

La prueba 59 corrigió el barajado con que se mide el enlace de las iniciales (podía emparejar una línea consigo misma).
Las pruebas 47-51 y 55 se publicaron con el barajado anterior; para repetirlas exactas, hay que fijar
`VOYNICH_BARAJADO_ANTERIOR=1`.

## Límites

- Las pruebas solo cubren las lenguas, los cifrados y los generadores descritos. Otras elecciones podrían dar otras
  cifras.
- Las reglas de los cifrados y del escriba son de este proyecto. Algunas variantes se diseñaron después de ver
  resultados anteriores; el informe lo señala en cada caso.
- Las pruebas de tinta miden lo oscura que se ve en las fotografías, no la cantidad de tinta.
- Un resultado negativo significa «sin señal con este método», no que se haya demostrado que no hay nada.

## Créditos

- Imágenes del manuscrito: Beinecke MS 408, Biblioteca de la Universidad de Yale.
- Transliteración: René Zandbergen y Gabriel Landini.
- Identificación de los escribas: Lisa Fagin Davis (2020).
- Cada texto externo y su licencia figuran en `datos/PROCEDENCIA.md`.

Los análisis se escribieron y ejecutaron con ayuda de Claude (Anthropic) como asistente de programación: las pruebas 1 a 138, con Claude Opus 5.5 y 5.6; las pruebas 139 a 143 y la revisión del punto de parada, con Claude Fable 5.2 Extra. Los seis commits que sellan las predicciones de las pruebas 139 a 143 llevan la firma de Claude Opus 5.6 porque la escribe, fija, el script que sella; se hicieron con Fable 5.2 Extra y no se reescriben, para no tocar los sellos.

## Licencia

- **Código** (`analisis/`): [MIT](LICENSE).
- **Informes, textos, figuras y resultados:** [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- **Fuera de estas licencias:** las imágenes del manuscrito, que pertenecen a la Biblioteca de la Universidad de Yale, y
  los textos de terceros, que conservan su propia licencia.
