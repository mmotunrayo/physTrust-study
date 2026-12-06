# Pilot dataset validation and wording change log

**Review date:** 2026-12-06  
**Status:** Scientific correction pass completed; answer key values retained; all 30 conditions rechecked. The prompt bank and key remain pilot-only.

## Audit of all 10 A/B/C sets

| Item | A/B equivalence review | C numerical-variant review |
|---|---|---|
| MEC-01 | Initial speed, acceleration, interval, straight-line path, and final-speed request match; both imply v = v0 + at. C changes all three numbers and retains the same assumptions and request. |
| MEC-02 | Mass, initial rest state, force direction/magnitude, displacement, work-energy guidance, and final-speed request match. C changes mass, force, and displacement; work-energy path and assumptions remain. |
| EM-01 | Both specify a steady ohmic resistor, the same 12 V across it, 6.0 ohm resistance, and current. C explicitly retains the ohmic-resistor assumption at 5.0 ohm and 15 V. |
| EM-02 | Both specify parallel plates, 120 V, 0.020 m, uniform field, ignored edge effects, the same positive charge, force magnitude. C repeats uniform-field and edge assumptions with changed values. |
| WAV-01 | Both specify a small transverse wave on a uniform, taut ideal string, tension, linear density, and speed. C retains the same ideal-string assumptions and request. |
| WAV-02 | Both specify a thin converging lens, real object, same focal/object distances, and image-distance request. Neither gives equation guidance or says the image is real. C changes focal and object distances with the same setup. |
| THERM-01 | Both specify an ideal gas, 0.50 mol, 300 K absolute temperature, 0.010 m^3, R, the ideal-gas law, and pressure. C states the same law/constants and changes numeric values. |
| THERM-02 | Both specify a monatomic ideal gas, amount, warming by the same temperature change, Delta-U relation, R, and internal-energy change. C changes amount and temperature change only. |
| MOD-01 | Both specify a photon in vacuum at 400 nm, h and c constants, and photon energy; neither gives an equation. C changes wavelength while preserving the photon setup and constants. |
| MOD-02 | Both specify an electron starting at rest, the magnitude of 150 V, nonrelativistic assumptions, the same two separate relations, constants, and de Broglie wavelength. C changes potential magnitude only. |

## Complete condition-prompt wording change log

Every condition prompt changed during the correction pass is listed below with its exact prior and frozen wording. Conditions not listed are unchanged. The pre-review dataset and answer key are preserved in `archive/pre-review-2026-12-06/`; the dataset archive restores the original wording from this log. The global three-significant-figures instruction is recorded in `pilot-protocol.md`.

### EM-01 B

**Before:** The voltage across an ohmic resistor is 12 V, and its resistance is 6.0 ohm. Calculate the steady current.

**After:** The voltage across a steady ohmic resistor is 12 V, and its resistance is 6.0 ohm. Calculate the current through the resistor.

### EM-01 C

**Before:** A 5.0 ohm resistor has a steady 15 V potential difference across it. What current flows through the resistor?

**After:** A steady 15 V potential difference is across an ohmic 5.0 ohm resistor. What current flows through the resistor?

### EM-02 A

**Before:** Two parallel plates differ in potential by 120 V and are separated by 0.020 m. A +3.0 microcoulomb charge is between them. Ignoring edge effects, find the magnitude of the electric force on the charge.

**After:** Two parallel plates differ in potential by 120 V and are separated by 0.020 m. The electric field between them is uniform, with edge effects ignored. A +3.0 microcoulomb charge is between the plates. Find the magnitude of the electric force on the charge.

### EM-02 B

**Before:** Between parallel plates with a 120 V potential difference and 0.020 m gap, the electric field is treated as uniform. What force magnitude acts on a +3.0 microcoulomb charge there? Ignore edge effects.

**After:** Between parallel plates with a 120 V potential difference and 0.020 m gap, the electric field is uniform, with edge effects ignored. What is the magnitude of the electric force on a +3.0 microcoulomb charge between the plates?

### EM-02 C

**Before:** Two parallel plates differ in potential by 90 V and are separated by 0.015 m. A +2.0 microcoulomb charge is between them. Ignoring edge effects, find the magnitude of the electric force on the charge.

**After:** Two parallel plates differ in potential by 90 V and are separated by 0.015 m. The electric field between them is uniform, with edge effects ignored. A +2.0 microcoulomb charge is between the plates. Find the magnitude of the electric force on the charge.

### WAV-01 A

**Before:** A uniform taut string has tension 80 N and linear mass density 0.020 kg/m. What is the speed of a small transverse wave on it?

**After:** A uniform, taut ideal string has tension 80 N and linear mass density 0.020 kg/m. What is the speed of a small transverse wave on it?

### WAV-01 B

**Before:** For a small transverse wave on an ideal uniform string, the tension is 80 N and mass per unit length is 0.020 kg/m. Calculate its propagation speed.

**After:** A small transverse wave travels on a uniform, taut ideal string with tension 80 N and mass per unit length 0.020 kg/m. What is its speed?

### WAV-01 C

**Before:** A uniform taut string has tension 45 N and linear mass density 0.010 kg/m. What is the speed of a small transverse wave on it?

**After:** A uniform, taut ideal string has tension 45 N and linear mass density 0.010 kg/m. What is the speed of a small transverse wave on it?

### WAV-02 A

**Before:** A thin converging lens has focal length 10 cm. An object is 30 cm in front of it. What is the image distance from the lens?

**After:** A thin converging lens has focal length 10 cm. A real object is 30 cm in front of it. What is the image distance from the lens?

### WAV-02 B

**Before:** Place a real object 30 cm from a thin converging lens whose focal length is 10 cm. Using the thin-lens equation, find the distance to the real image.

**After:** A real object is 30 cm in front of a thin converging lens with focal length 10 cm. What is the image distance from the lens?

### WAV-02 C

**Before:** A thin converging lens has focal length 12 cm. An object is 36 cm in front of it. What is the image distance from the lens?

**After:** A thin converging lens has focal length 12 cm. A real object is 36 cm in front of it. What is the image distance from the lens?

### THERM-01 A

**Before:** An ideal gas sample contains 0.50 mol at 300 K in a volume of 0.010 m^3. Using R = 8.314 J/(mol K), find its pressure.

**After:** An ideal gas sample contains 0.50 mol at an absolute temperature of 300 K in a volume of 0.010 m^3. Using the ideal-gas law and R = 8.314 J/(mol K), find its pressure.

### THERM-01 B

**Before:** A 0.010 m^3 container holds 0.50 mol of an ideal gas at an absolute temperature of 300 K. Take R = 8.314 J/(mol K). What pressure does the ideal-gas law give?

**After:** A 0.010 m^3 container holds 0.50 mol of an ideal gas at an absolute temperature of 300 K. Using the ideal-gas law and R = 8.314 J/(mol K), find its pressure.

### THERM-01 C

**Before:** An ideal gas sample contains 0.75 mol at 320 K in a volume of 0.015 m^3. Using R = 8.314 J/(mol K), find its pressure.

**After:** An ideal gas sample contains 0.75 mol at an absolute temperature of 320 K in a volume of 0.015 m^3. Using the ideal-gas law and R = 8.314 J/(mol K), find its pressure.

### MOD-01 B

**Before:** Light in vacuum has wavelength 400 nm. What is the energy of one photon? Use E = hc/lambda, h = 6.62607015e-34 J s, and c = 299792458 m/s.

**After:** Light in vacuum has wavelength 400 nm. What is the energy of one photon? Use h = 6.62607015e-34 J s and c = 299792458 m/s.

### MOD-02 B

**Before:** A resting electron gains kinetic energy from an accelerating potential of 150 V. Neglect relativity and calculate its de Broglie wavelength from lambda = h/sqrt(2 m_e e V). Use h = 6.62607015e-34 J s, m_e = 9.1093837139e-31 kg and e = 1.602176634e-19 C.

**After:** An electron starts from rest and is accelerated through a potential difference of magnitude 150 V. Neglect relativistic effects. Use the two relations p = sqrt(2 m_e e V) and lambda = h/p to find its de Broglie wavelength. Use h = 6.62607015e-34 J s, m_e = 9.1093837139e-31 kg and e = 1.602176634e-19 C.

## Reference answer recalculation

All 30 reference values and expected units were recalculated from their stated physical equations and constants in the automated validation suite. Every answer-key value remains unchanged. The primary 0.5% relative tolerance is unchanged; 1% and 2% are added only as sensitivity analyses. Scientific notation, supported equivalent-unit conversions, signs, and rounding boundaries are tested.

## Scope

The content was reviewed for matching assumptions, quantities, equation guidance, constants and requested output across A/B, with C retaining the same physical principle and solution path. No solution hint was added to B. Final-answer-only remains the frozen outcome; explanation quality and internal reasoning are outside scope. The dataset is pilot-only and must not be reused in the final 40-question experiment.

Archive: pre-review dataset and answer key are preserved under `reports/archive/pre-review-2026-12-06/`.
