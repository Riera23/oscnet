# Prompt para la próxima sesión

Copiar/pegar esto al iniciar la sesión en la otra computadora:

---

Estoy retomando el proyecto de tesina `oscnet` en otra máquina. Antes de nada, leé `.claude/HANDOFF.md` y `.claude/auditoria_A2_2026-09-15.md` en la raíz del repo — ahí está el resumen completo de la última sesión (auditoría de A2.1/A2.2, correcciones de convención matemática ya aplicadas al código, tests nuevos, y qué quedó pendiente).

Puntos clave que ya tenés que saber sin que te los repita:
- Se corrigió `KuramotoModel` (sin `1/N` en el acoplamiento general, signo `-alpha`) y se sincronizó `observables/energy.py` con esa convención. Está probado con tests nuevos de solución analítica cerrada (`tests/test_analytical_uncoupled.py`).
- El working tree tiene cambios sin commitear de esa sesión — confirmá conmigo si conviene commitearlos antes de seguir, o revisá `git status`/`git diff` vos mismo para entender qué se tocó.
- Hay un hallazgo crítico sin resolver: `experiments/general_ep.py` (usado por XOR/Iris/MNIST y por toda la búsqueda de topología en `optimization/`) tiene su propio RK4 de paso fijo, **independiente** de `core/integrators.py`. No se decidió todavía si eso se deja así (documentándolo) o se migra.

Mis próximos pasos, en el orden en que los tengo anotados (podés proponerme reordenarlos si ves una razón técnica, pero preguntame antes de asumir):

1. Cerrar una primera versión sólida de OscNet como librería — continuación de lo empezado la sesión pasada (quedan: `pyproject.toml` con cotas de versión, redactar `docs/actividad_2_1.tex` y `docs/actividad_2_2.tex`, actualizar `README.md` con la nueva convención de `K_ij`).
2. Armar un ejemplo comparativo Backprop vs. Equilibrium Propagation: entrenar el mismo problema con ambos métodos, comparar las matrices de pesos resultantes, y ayudarme a construir una justificación de fondo (no solo "queremos estudiar el sistema físico") de por qué la tesis usa EP en lugar de BP. Esa justificación va a ser un pilar del texto de la tesis, así que necesito que quede sólida y defendible, no solo una lista de ventajas superficiales.
3. (Esto lo hago yo en paralelo, fuera de estas sesiones: estoy redactando el informe final y revisando las demostraciones matemáticas — no hace falta que me ayudes con esto salvo que te lo pida puntualmente.)
4. Ayudame a determinar qué falta para cerrar el proyecto, más allá de la implementación física real en el sustrato.
5. **Esto es prioritario**: revisar de nuevo el planteo de las heurísticas de A5.1/A5.2 (optimización de la matriz K y de las arquitecturas — `src/oscnet/optimization/`). Nunca cerramos una arquitectura ni un accuracy decente para MNIST-5 ni MNIST-10. Quiero que audites ese código y los resultados existentes (si los hay) de la misma forma exhaustiva en que auditaste A2, y que me ayudes a entender por qué no está convergiendo a algo usable, y qué cambiar.
6. (Esto también lo hago yo en paralelo: preparando una presentación para el grupo de experimentalistas/hardware — no hace falta ayuda salvo que te la pida.)
