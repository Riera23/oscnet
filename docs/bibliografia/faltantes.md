# Bibliografía citada sin PDF verificable en `docs/bibliografia/`

Tercera actualización, 2026-10-19 (tarde): tras la última tanda de PDFs
agregados, **39 de las 80 claves citadas en `docs/libro/` ya tienen PDF
real** en `docs/bibliografia/` (más el dataset Iris, `iris.zip`, que
respalda la clave `uci`). Quedan **41 sin PDF local** (lista completa abajo,
generada automáticamente).

Para regenerar esta lista en cualquier momento (por ejemplo, después de
agregar más PDFs):

```bash
python docs/bibliografia/generar_enlaces_faltantes.py            # imprime clave + link
python docs/bibliografia/generar_enlaces_faltantes.py --open     # los abre en el navegador, de a 8
```

Al identificar un PDF nuevo, agregá su clave al conjunto `BACKED` al
principio de `generar_enlaces_faltantes.py`.

## Notas de esta pasada

- `Izhikevich_Chapter_2.pdf` solo cubre el capítulo 2 de *Dynamical Systems
  in Neuroscience* (clave `izhikevich2007`) — alcanza si lo citado en el
  trabajo proviene de ese capítulo; si alguna cita puntual necesita otro
  capítulo del libro, revisar antes de darla por verificada.
- `MA 481.Differential Equations.SP2018.Prosper.pdf` es el programa de una
  materia universitaria, no un paper ni un libro citable — no respalda
  ninguna clave, queda como archivo sin uso en la carpeta.
- `2108.04447v1.pdf`, `Amplitude_response_of_coupled_oscillator.pdf` y
  `Frequency Plateaus in a Chain of Weakly Coupled Oscillators.pdf` (de la
  pasada anterior) tampoco calzan con ninguna clave citada hoy; las dos
  últimas (Ermentrout/Kopell) siguen como candidatas a reemplazar la cita
  `ermentrout2010`, que hoy apunta a un libro distinto (*Mathematical
  Foundations of Neuroscience*, Ermentrout & Terman) del que no se bajó
  ningún capítulo.

## Las 41 claves sin PDF (clave → enlace: DOI si está, si no búsqueda en Scholar)

- `almeida1987` → https://scholar.google.com/scholar?q=A+learning+rule+for+asynchronous+perceptrons+with+feedback+in+a+combinatorial+environment+Almeida
- `andersson2019` (CasADi) → https://doi.org/10.1007/s12532-018-0139-4
- `bengiofischer2015` → https://scholar.google.com/scholar?q=Early+inference+in+energy-based+models+approximates+back-propagation+Bengio+Fischer
- `bradbury2018jax` (JAX) → https://scholar.google.com/scholar?q=JAX+composable+transformations+of+Python+NumPy+programs+Bradbury
- `chua1971` → https://doi.org/10.1109/TCT.1971.1083337
- `deb2002nsga2` → https://scholar.google.com/scholar?q=A+fast+and+elitist+multiobjective+genetic+algorithm+NSGA-II+Deb
- `dillavou2022` → https://doi.org/10.1103/physrevapplied.18.014040
- `dormand1980` → https://doi.org/10.1016/0771-050X(80)90013-3
- `elsken2019nas` → https://scholar.google.com/scholar?q=Neural+architecture+search+A+survey+Elsken+Metzen+Hutter
- `epstein1998` → https://scholar.google.com/scholar?q=An+Introduction+to+Nonlinear+Chemical+Dynamics+Epstein+Pojman
- `ermentrout2010` → ver nota arriba; https://scholar.google.com/scholar?q=Mathematical+Foundations+of+Neuroscience+Ermentrout+Terman
- `ernoult2020` → https://scholar.google.com/scholar?q=Equilibrium+Propagation+with+continual+weight+updates+Ernoult
- `fisher1936` → https://doi.org/10.1111/j.1469-1809.1936.tb02137.x
- `goldberg1989` → https://scholar.google.com/scholar?q=Genetic+Algorithms+in+Search+Optimization+and+Machine+Learning+Goldberg
- `grossberg1987` → https://scholar.google.com/scholar?q=Competitive+learning+From+interactive+activation+to+adaptive+resonance+Grossberg
- `guckenheimer1983` → https://scholar.google.com/scholar?q=Nonlinear+Oscillations+Dynamical+Systems+and+Bifurcations+of+Vector+Fields+Guckenheimer+Holmes
- `hindmarsh2005sundials` (SUNDIALS) → https://doi.org/10.1145/1089014.1089020
- `hirsch2004` → https://scholar.google.com/scholar?q=Differential+Equations+Dynamical+Systems+and+an+Introduction+to+Chaos+Hirsch+Smale+Devaney
- `hoppensteadt1999` → https://doi.org/10.1103/PhysRevLett.82.2983
- `hornjohnson2013` → https://scholar.google.com/scholar?q=Matrix+Analysis+Horn+Johnson
- `inagaki2016` → https://doi.org/10.1126/science.aah4243
- `joglekar2009` → https://doi.org/10.1088/0143-0807/30/4/001
- `kendall2020` → https://scholar.google.com/scholar?q=Training+end-to-end+analog+neural+networks+with+Equilibrium+Propagation+Kendall
- `kidger2021` → https://scholar.google.com/scholar?q=On+Neural+Differential+Equations+Kidger
- `kingma2014` (Adam) → https://scholar.google.com/scholar?q=Adam+A+method+for+stochastic+optimization+Kingma+Ba
- `kirkpatrick1983` → https://doi.org/10.1126/science.220.4598.671
- `kiss2007` → https://doi.org/10.1126/science.1140858
- `kuramoto1984` → https://scholar.google.com/scholar?q=Chemical+Oscillations+Waves+and+Turbulence+Kuramoto
- `lecun1998` → https://doi.org/10.1109/5.726791
- `matheny2019` → https://doi.org/10.1126/science.aav7932
- `mcmahon2016` → https://doi.org/10.1126/science.aah5178
- `mirollo1990` → https://doi.org/10.1137/0150098
- `pedregosa2011` (scikit-learn) → https://scholar.google.com/scholar?q=Scikit-learn+Machine+learning+in+Python+Pedregosa
- `raychowdhury2019` → https://doi.org/10.1109/JPROC.2018.2878854
- `romera2018` → https://doi.org/10.1038/s41586-018-0632-y
- `scellier2018vf` → https://scholar.google.com/scholar?q=Generalization+of+Equilibrium+Propagation+to+vector+field+dynamics+Scellier
- `strukov2008` → https://doi.org/10.1038/nature06932
- `torrejon2017` → https://doi.org/10.1038/nature23011
- `virtanen2020` (SciPy) → https://doi.org/10.1038/s41592-019-0686-2
- `wiesenfeld1996` → https://doi.org/10.1103/PhysRevLett.76.404

## Qué hacer con esta lista

1. Guardar cada PDF conseguido en `docs/bibliografia/` (carpeta en
   `.gitignore`, no genera cambios para commitear).
2. Al llegar cada PDF, verificar que el fragmento citado en el cuerpo del
   libro coincida con lo que dice la fuente real.
3. Para las de software/infraestructura (JAX, SciPy, SUNDIALS,
   scikit-learn, CasADi, Adam) puede alcanzar con la documentación oficial.
4. Si alguna obra resulta no conseguible, reemplazar la cita por una
   equivalente verificable o quitar la afirmación que dependía de ella.
