# Measurement

abtest 1.0.0.

## Normal functions vs SciPy

The erfc-based normal CDF/SF and the Acklam inverse match SciPy to within **1.6e-09**: **match**.

## Worked z-test

Control 10% vs variant 12.5% on 2000 users each gives z = **2.502**, two-sided p = **0.01235**; lift and p cross-check against SciPy (**4/4** checks).

## Decision accuracy

Over six labelled experiments (three with a real effect, three null) the significance decision has precision **100%** and recall **100%**.

## Regression trap

**5/5** edge cases pass: zero-visitor variant dropped, conversions bounded by visitors, identical arms give p = 1, empty control errors, zero control rate is division-safe.
