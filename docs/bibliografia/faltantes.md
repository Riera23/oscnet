# Bibliografía citada sin PDF verificable en `docs/bibliografia/`

Relevado el 2026-10-19: de las 80 claves de `docs/libro/referencias.bib`
efectivamente citadas con `\cite` en `docs/libro/` (capítulos + apéndices),
solo 8 tienen PDF real en `docs/bibliografia/`:

- `acebron2005` — Acebrón, Bonilla, Pérez Vicente, Ritort, Spigler (2005).
- `ashwin2016` — Ashwin, Coombes, Nicks (2016).
- `csaba2020` — Csaba & Porod (2020).
- `todrisanial2024` — Todri-Sanial et al. (2024).
- `hoppensteadt2000` — Hoppensteadt & Izhikevich (2000).
- `grollier2020` — Grollier, Querlioz, Stiles.
- `scellier2017` — Scellier & Bengio (2017).
- `wang2024` — Wang, Wanjura, Marquardt et al. (2024).

Las otras **72 claves ya tienen datos bibliográficos completos cargados en
`referencias.bib`** (de una pasada de investigación anterior, con autor,
título, año, DOI cuando corresponde) pero **sin un PDF local que permita
verificar que lo citado en el texto coincide con lo que dice la fuente**,
que es lo que pidió el usuario explícitamente. No son citas inventadas desde
cero: son datos bibliográficos ya consignados que faltan verificar contra el
documento real. `docs/libro/bib_dudosas.txt` ya señala tres casos
puntuales de baja confianza en los datos (`wang2021`, `csaba2015`,
`todri2018`), pero ninguna de esas tres claves dudosas está citada hoy en el
cuerpo del libro (se revisó con `grep`): no son un riesgo activo, quedan
solo como nota histórica en ese archivo.

Lista completa de las 72, agrupada por tema, con el dato tal como figura hoy
en `referencias.bib` (clave: autor (año). título.):

## Síntesis / dinámica no lineal / osciladores acoplados

- `winfree1980`: Winfree, A. T. (1980). *The Geometry of Biological Time*.
- `kuramoto1984`: Kuramoto, Y. (1984). *Chemical Oscillations, Waves, and Turbulence*.
- `pikovsky2001`: Pikovsky, Rosenblum, Kurths (2001). *Synchronization: A Universal Concept in Nonlinear Sciences*.
- `strogatz2000`: Strogatz, S. H. (2000). *From Kuramoto to Crawford...*.
- `sakaguchi1986`: Sakaguchi & Kuramoto (1986). *A soluble active rotator model showing phase transitions via mutual entrainment*.
- `pecora1998`: Pecora & Carroll (1998). *Master stability functions for synchronized coupled systems*.
- `mirollo1990`: Mirollo & Strogatz (1990). *Synchronization of pulse-coupled biological oscillators*.
- `wiesenfeld1996`: Wiesenfeld, Colet, Strogatz (1996). *Synchronization transitions in a disordered Josephson series array*.
- `kosterlitz1973`: Kosterlitz & Thouless (1973). *Ordering, metastability and phase transitions in two-dimensional systems*.
- `epstein1998`: Epstein & Pojman (1998). *An Introduction to Nonlinear Chemical Dynamics*.
- `guckenheimer1983`: Guckenheimer & Holmes (1983). *Nonlinear Oscillations, Dynamical Systems, and Bifurcations of Vector Fields*.
- `hirsch2004`: Hirsch, Smale, Devaney (2004). *Differential Equations, Dynamical Systems, and an Introduction to Chaos*.
- `kuznetsov1998`: Kuznetsov, Y. A. (1998). *Elements of Applied Bifurcation Theory*.
- `sanders2007`: Sanders, Verhulst, Murdock (2007). *Averaging Methods in Nonlinear Dynamical Systems*.
- `khalil2002`: Khalil, H. K. (2002). *Nonlinear Systems*.
- `lasalle1960`: LaSalle, J. P. (1960) (teorema de invariancia de LaSalle).
- `ermentrout2010`: Ermentrout & Terman (2010). *Mathematical Foundations of Neuroscience*.
- `hornjohnson2013`: Horn & Johnson (2013). *Matrix Analysis*.
- `mohar1997`: Mohar, B. (1997) (aplicaciones del laplaciano de grafos).

## Cómputo con osciladores / sustratos físicos no convencionales

- `chua1971`: Chua, L. O. (1971). *Memristor — the missing circuit element*.
- `strukov2008`: Strukov, Snider, Stewart, Williams (2008). *The missing memristor found*.
- `joglekar2009`: Joglekar & Wolf (2009). *The elusive memristor...*.
- `ignatov2015`: Ignatov, Ziegler, Hansen, Petraru, Kohlstedt (2015). *A memristive spiking neuron with firing rate coding*.
- `raychowdhury2019`: Raychowdhury et al. (2019). *Computing with networks of oscillatory dynamical systems*.
- `shukla2014`: Shukla et al. (2014). *Synchronized charge oscillations in correlated electron systems*.
- `kiss2007`: Kiss, Rusin, Kori, Hudson (2007). *Engineering complex dynamical structures...*.
- `matheny2019`: Matheny et al. (2019). *Exotic states in a simple network of nanoelectromechanical oscillators*.
- `inagaki2016`: Inagaki et al. (2016). *A coherent Ising machine...*.
- `mcmahon2016`: McMahon et al. (2016). *A fully programmable 100-spin coherent Ising machine...*.
- `torrejon2017`: Torrejon et al. (2017). *Neuromorphic computing with nanoscale spintronic oscillators*.
- `romera2018`: Romera et al. (2018). *Vowel recognition with four coupled spin-torque nano-oscillators*.
- `rageau2025`: Rageau & Grollier (2025). *Training and synchronizing oscillator networks with equilibrium propagation*.
- `yi2018`: Yi et al. (2018). *Biological plausibility and stochasticity in scalable VO2 active memristor...*.
- `dillavou2022`: Dillavou, Stern, Liu, Durian (2022). *Demonstration of decentralized physics-driven learning*.
- `stern2021`: Stern, Hexner, Rocks, Liu (2021). *Supervised learning in physical networks: from machine learning to learning machines*.

## Equilibrium Propagation / aprendizaje basado en energía / backprop clásico

- `bengiofischer2015`: Bengio & Fischer (2015). *Early inference in energy-based models approximates back-propagation*.
- `ernoult2019`: Ernoult, Grollier, Querlioz, Bengio, Scellier (2019). *Updates of Equilibrium Prop match gradients of backprop through time in an RNN*.
- `ernoult2020`: Ernoult, Grollier, Querlioz, Bengio, Scellier (2020). *Equilibrium Propagation with continual weight updates*.
- `scellier2018vf`: Scellier, Goyal, Binas, Mesnard, Bengio (2018). *Generalization of Equilibrium Propagation to vector field dynamics*.
- `kendall2020`: Kendall, Pantone, Manickavasagam, Bengio, Scellier (2020). *Training end-to-end analog neural networks with Equilibrium Propagation*.
- `laborieux2021`: Laborieux, Ernoult, Scellier, Bengio, Grollier, Querlioz (2021). *Scaling Equilibrium Propagation to deep ConvNets*.
- `movellan1991`: Movellan, J. R. (1991). *Contrastive Hebbian learning...*.
- `xieseung2003`: Xie & Seung (2003). *Equivalence of backpropagation and contrastive Hebbian learning in a layered network*.
- `pineda1987`: Pineda, F. J. (1987). *Generalization of back-propagation to recurrent neural networks*.
- `almeida1987`: Almeida, L. B. (1987). *A learning rule for asynchronous perceptrons with feedback in a combinatorial environment*.
- `hopfield1982`: Hopfield, J. J. (1982). *Neural networks and physical systems with emergent collective computational abilities*.
- `amit1985`: Amit, Gutfreund, Sompolinsky (1985). *Storing infinite numbers of patterns in a spin-glass model of neural networks*.
- `minsky1969`: Minsky & Papert (1969). *Perceptrons: An Introduction to Computational Geometry*.
- `lecun1998`: LeCun, Bottou, Bengio, Haffner (1998). *Gradient-based learning applied to document recognition*.
- `lillicrap2016`: Lillicrap, Cownden, Tweed, Akerman (2016). *Random synaptic feedback weights support error backpropagation for deep learning*.
- `grossberg1987`: Grossberg, S. (1987). *Competitive learning: From interactive activation to adaptive resonance*.
- `izhikevich2007`: Izhikevich, E. M. (2007). *Dynamical Systems in Neuroscience*.
- `hoppensteadt1999`: Hoppensteadt & Izhikevich (1999). *Oscillatory neurocomputers with dynamic connectivity*.

## Metaheurísticas / búsqueda de arquitectura

- `kirkpatrick1983`: Kirkpatrick, Gelatt, Vecchi (1983). *Optimization by simulated annealing*.
- `goldberg1989`: Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*.
- `eibensmith2015`: Eiben & Smith (2015). *Introduction to Evolutionary Computing*.
- `kennedyeberhart1997binary`: Kennedy & Eberhart (1997). *A discrete binary version of the particle swarm algorithm*.
- `deb2002nsga2`: Deb, Pratap, Agarwal, Meyarivan (2002). *A fast and elitist multiobjective genetic algorithm: NSGA-II*.
- `stanleymiikkulainen2002neat`: Stanley & Miikkulainen (2002). *Evolving neural networks through augmenting topologies*.
- `elsken2019nas`: Elsken, Metzen, Hutter (2019). *Neural architecture search: A survey*.
- `realregularized2019`: Real, Aggarwal, Huang, Le (2019). *Regularized evolution for image classifier architecture search*.
- `jamieson2016hyperband`: Jamieson & Talwalkar (2016). *Non-stochastic best arm identification and hyperparameter optimization*.
- `kingma2014`: Kingma & Ba (2014). *Adam: A method for stochastic optimization*.

## Software / herramientas numéricas (citas de infraestructura, no de teoría)

- `bradbury2018jax`: Bradbury et al. (2018). *JAX*.
- `hindmarsh2005sundials`: Hindmarsh et al. (2005). *SUNDIALS*.
- `virtanen2020`: Virtanen et al. (2020). *SciPy*.
- `pedregosa2011`: Pedregosa et al. (2011). *Scikit-learn*.
- `dormand1980`: Dormand & Prince (1980). *A family of embedded Runge-Kutta formulae*.
- `kidger2021`: Kidger, P. (2021). *On Neural Differential Equations*.

## Datasets

- `fisher1936`: Fisher, R. A. (1936). *The use of multiple measurements in taxonomic problems* (Iris).
- `uci`: repositorio UCI (Iris).

## Qué hacer con esta lista

1. El usuario consigue los PDFs y los agrega a `docs/bibliografia/`
   (recordar: esta carpeta está en `.gitignore`, así que agregarlos no
   genera cambios para commitear).
2. Al llegar cada PDF, verificar que el fragmento citado en el cuerpo del
   libro coincida con lo que dice la fuente real — no alcanza con que el
   PDF exista.
3. Para las citas de software/infraestructura (JAX, SciPy, SUNDIALS,
   scikit-learn) puede alcanzar con la documentación oficial o el paper de
   referencia del proyecto en vez de un PDF de libro; no son el foco de la
   verificación de rigor matemático de la Fase 3.
4. Si alguna obra resulta no conseguible o no existir tal como está
   consignada, reemplazar la cita por una equivalente verificable o quitar
   la afirmación que dependía de ella — nunca dejarla sin resolver.
