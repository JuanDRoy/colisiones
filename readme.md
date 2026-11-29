# Collisions — Computational Physics Simulations

[Español](README.es.md) | English

A collection of numerical simulations of collisions. Each one generates
synthetic experimental data with measurement noise, applies the conservation
laws of classical mechanics, and compares the recovered values against the
known ground-truth ones.

The goal is to show which conservation laws hold under which conditions:
linear momentum is always conserved, while kinetic energy and angular momentum
are only conserved in specific cases.

---

## The simulations

1. **Vector sum of momenta** — two perpendicular momentum vectors, five
   repetitions, comparison between vector sum and scalar sum.
2. **Elastic vs inelastic 2D collision** — the coefficient of restitution `e`
   swept from 0 to 1, showing how much energy survives each case.
3. **Ballistic pendulum** — a bullet embeds in a hanging block; the velocity
   is recovered from the maximum height.
4. **Billiards with rotation** — two balls collide obliquely; friction
   generates spin and shifts the outgoing angles.

Each simulation runs five repetitions per configuration and stores its results
in its own folder under `resultados/`.

---

## Results

### 1. Vector sum of momenta

![Vector sum](resultados/opcion_01_momento_vectorial/diagrama_rep_1.png)

The reconstructed magnitude matches the original within a few percent. The
scalar sum overestimates it by 30–40 %, showing that vector addition cannot be
replaced by adding magnitudes.

### 2. Elastic vs inelastic collision

![Energy vs e](resultados/opcion_02_elasticas_inelasticas/grafica_energia_vs_e.png)

Momentum is conserved in every case (error below 1 %). Kinetic energy is not:
at `e = 1` all of it survives, at `e = 0` roughly 44 % is dissipated. The
measured `e` recovers the true value within one standard deviation.

### 3. Ballistic pendulum

![Error vs v](resultados/opcion_03_pendulo_balistico/grafica_error_vs_v.png)

Momentum is conserved exactly. Only 0.5 % of the initial energy survives the
collision — the rest is dissipated. The recovered velocity has a relative
error `δv/v = ½·δh/h`, so the method is precise at high velocities and
unreliable at low ones.

### 4. Billiards with rotation

![Deviation](resultados/opcion_04_billar_rotacion/grafica_desviacion.png)

Without friction the outgoing angles follow the line of centres exactly. With
friction the second ball is thrown off that line and acquires spin. Total
angular momentum is conserved in all cases.

---

## Conclusions

- **Linear momentum is conserved in every collision.** It is the most robust
  of the three conservation laws and the only one that holds without
  qualification.
- **Kinetic energy is only conserved in elastic collisions.** The surviving
  fraction is set by the coefficient of restitution and the mass ratio. The
  energy that disappears becomes heat, sound and deformation.
- **Angular momentum is conserved even with friction**, provided the spin of
  each body is included. Ignoring spin produces an apparent violation.
- **Uncertainty propagates with predictable scaling.** A relative error in a
  measured position translates into a relative error in the reconstructed
  velocity that depends on the sensitivity of the formula. Every simulation
  reports the uncertainty, not just the central value.
- **Friction changes the outcome, not the conservation laws.** It rotates the
  trajectories and generates spin, but momentum and angular momentum are
  still conserved.

---

## Free to use

This is free and unencumbered software released into the public domain under
The Unlicense. You can copy, modify, publish, use, sell, or distribute it for
any purpose, commercial or not, without any attribution or restriction.

See `LICENSE` for the full text.