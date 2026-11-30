# Collisions — Computational Physics Simulations

[Español](README.es.md) | English

A collection of numerical simulations of collisions and explosions. Each one
generates synthetic experimental data with measurement noise, applies the
conservation laws of classical mechanics, and compares the recovered values
against the known ground-truth ones.

The goal is to show which conservation laws hold under which conditions:
linear momentum is always conserved; kinetic energy is only conserved in
elastic collisions and is *released* in explosions; and angular momentum is
conserved only when the spin of every body is included.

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
5. **Explosion / fragmentation** — the inverse of a collision: a single body
   splits into fragments. Momentum is conserved, but kinetic energy *grows*
   by the released energy `Q`.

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

### 5. Explosion / fragmentation

![Momentum vectors](resultados/opcion_05_explosion/grafica_momentos_2d.png)

A body at rest (or moving) splits into fragments. **Momentum is conserved
exactly** — the residual `|Σp|` is at the level of the measurement noise
(≈ 1 % of each fragment's momentum) — while **kinetic energy grows** by the
released energy `Q`, the opposite of what happens in a collision. The left
panel shows the three fragment momenta emanating from the origin; the right
panel shows the head-to-tail polygon, which closes on the origin because
`Σp = 0` in the centre-of-mass frame. Sweeping the mass fraction `m₁/M` at
fixed `Q` produces opposite, symmetric velocities, and sweeping `Q` at fixed
masses gives `v ∝ √Q`.

![Q recovery](resultados/opcion_05_explosion/grafica_verificacion.png)

The recovered `Q = ½ m₁v₁² + ½ m₂v₂²` falls on the `y = x` line within one
standard deviation of the noise, confirming that the energy balance
`K_final = K_inicial + Q` holds to within the experimental uncertainty.

---

## Conclusions

- **Linear momentum is conserved in every collision and every explosion.** It
  is the most robust of the three conservation laws and the only one that
  holds without qualification.
- **Kinetic energy is only conserved in elastic collisions.** The surviving
  fraction is set by the coefficient of restitution and the mass ratio. The
  energy that disappears becomes heat, sound and deformation.
- **Energy can also be released, not only dissipated.** In an explosion the
  same conservation law (momentum) that governs a collision still holds, but
  kinetic energy *increases* by `Q`. Collisions and explosions are mirror
  images of each other, distinguished only by the sign of the energy transfer.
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