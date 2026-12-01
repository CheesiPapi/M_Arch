# Precision Optical Metrology: Computational Modeling, Fraunhofer Diffraction, and Multi-Method Wavelength Calibration

## 1. Introduction and Objectives

Accurate optical metrology requires both rigorous geometric alignment and independent calibration of experimental parameters. In Fraunhofer diffraction experiments, directly measuring the aperture-to-detector distance ($L$) with a ruler or rail scale introduces systematic error because the etched slit plane inside its mount and the active photodiode surface inside the detector housing are physically inaccessible. Furthermore, commercial diode lasers frequently deviate from their nominal manufacturer-rated wavelengths due to manufacturing tolerances and thermal drift.

This study integrates computational modeling, statistical fit validation, and multi-method experimental metrology to:
1. Develop and validate a nonlinear least-squares fitting pipeline in Python using Monte Carlo pull-distribution testing.
2. Calibrate the effective aperture-to-detector distance ($L$) using a reference Helium-Neon (HeNe) laser ($\lambda = 632.8\text{ nm}$).
3. Characterize the true wavelengths of three nominal diode lasers ($445\text{ nm}$, $520\text{ nm}$, and $685\text{ nm}$) across single-, double-, and multiple-slit ($N = 2\text{--}5$) geometries.
4. Independently verify these wavelengths using a calibrated diffraction grating and a commercial spectrometer calibrated against a Mercury-Argon (Hg-Ar) atomic emission lamp.

---

## 2. Experimental Apparatus and Methodology

* **Beam Conditioning and Distance Calibration (Part A):** A red HeNe laser ($\lambda = 632.8\text{ nm}$) is expanded and collimated via a Galilean or Newtonian telescope to a diameter of $\sim 4\text{ mm}$—wide enough for uniform plane-wave illumination across the slits, yet under $5\text{ mm}$ to avoid clipping on the slit mask housing. Linear intensity profiles will be recorded with a PASCO Wireless Diffraction System and Capstone software, ensuring optical symmetry, non-saturated peaks, and fine spatial resolution. A double-slit scan ($a = 0.040\text{ mm}$, $d = 0.25\text{ mm}$) will anchor $L$ via nonlinear fitting.
* **Multi-Wavelength and Multi-Slit Scans (Parts B–D):** Three expanded and collimated HEXA-BEAM diode lasers ($445\text{ nm}$, $520\text{ nm}$, and $685\text{ nm}$ nominal) will be scanned with $L$ held fixed across double slits ($a = 0.040\text{ mm}, d = 0.25\text{ mm}$ and $a = 0.080\text{ mm}, d = 0.50\text{ mm}$) and single slits ($a = 0.020\text{ mm}$ and $a = 0.160\text{ mm}$). Using the nominal $520\text{ nm}$ laser, $N$-slit interference will be measured for $N = 2, 3, 4,$ and $5$ ($a = 0.040\text{ mm}, d = 0.125\text{ mm}$).
* **Independent Spectroscopic Calibration (Part E):** The HeNe laser will be used to determine the groove spacing ($d_{\text{grating}}$) of a transmission grating, which will then measure the three diode laser wavelengths via $d_{\text{grating}} \sin\theta_m = m\lambda$. Separately, the lasers will be measured on an Ocean Optics spectrometer (Jaz or USB4000). To correct for factory calibration drift, an Hg-Ar lamp spectrum will be recorded on the same instrument, mapping pixel indices ($p$) to literature wavelengths via a polynomial fit that is then applied to the raw pixel-space laser spectra.

---

## 3. Computational Modeling and Statistical Validation

Over a detector scan range of $x \in [-40, 40]\text{ mm}$ at $L \approx 1050\text{ mm}$, the maximum diffraction angle is $\theta_{\max} \approx 2.2^\circ$, validating the paraxial (small-angle) approximation $\sin\theta \approx (x - b)/L$. Defining the spatial frequency variable $u = (x - b)/(\lambda L)$, the normalized $N$-slit Fraunhofer intensity profile is modeled in Python using the normalized sinc function ($\text{sinc}(z) = \sin(\pi z)/(\pi z)$):

$$I_{\text{norm}}(x) = \underbrace{\text{sinc}^2(a u)}_{\text{single-slit envelope}} \cdot \underbrace{\left(\frac{\text{sinc}(N d u)}{\text{sinc}(d u)}\right)^2}_{\text{N-slit interference}}$$

For single-slit configurations ($N = 1$), the interference factor reduces to unity. Experimental intensity profiles are modeled with four free parameters—distance $L$ (or wavelength $\lambda$), lateral offset $b$, ambient baseline $I_{\text{bg}}$, and peak amplitude $A$:

$$I(x) = I_{\text{bg}} + A \cdot I_{\text{norm}}(x)$$

Before analyzing experimental data, the `scipy.optimize.curve_fit` routine was validated via a 200-trial Monte Carlo simulation using synthetic HeNe double-slit data ($L_{\text{true}} = 1050.0\text{ mm}$, $b_{\text{true}} = 0.7\text{ mm}$, $I_{\text{bg,true}} = 0.05$, $A_{\text{true}} = 0.9$, $a = 0.040\text{ mm}$, $d = 0.25\text{ mm}$) with additive Gaussian noise ($\sigma = 0.01$). A representative trial recovered $L = 1049.79 \pm 0.19\text{ mm}$, $b = 0.7003 \pm 0.0008\text{ mm}$, $I_{\text{bg}} = 0.04956 \pm 0.00025$, and $A = 0.9003 \pm 0.0011$, closely matching the ground-truth inputs. Across all 200 trials, the pull statistic $g = (L_{\text{fit}} - L_{\text{true}})/\sigma_L$ yielded a mean of $\mu_g = -0.016$ and a standard deviation of $\sigma_g = 1.06$. Because $\mu_g \approx 0$ and $\sigma_g \approx 1$, the nonlinear least-squares estimator is confirmed to be unbiased with statistically reliable covariance-derived uncertainties.

---

## 4. Simulated Diffraction Profiles and Expected Outcomes

Figure 1 illustrates the simulated Fraunhofer intensity distributions across the planned multi-wavelength and multi-slit geometries (Parts B–D) at $L = 1050\text{ mm}$ over $x \in [-40, 40]\text{ mm}$:

* **Double Slits — Panel (a):** Comparing $685\text{ nm}$, $520\text{ nm}$, and $445\text{ nm}$ across $(a = 0.040\text{ mm}, d = 0.25\text{ mm})$ and $(a = 0.080\text{ mm}, d = 0.50\text{ mm})$ demonstrates two simultaneous scaling effects: shorter wavelengths compress both the interference fringe spacing ($\propto \lambda L / d$) and the diffraction envelope ($\propto \lambda L / a$), while doubling $a$ and $d$ halves the spatial scale of the entire pattern while preserving the ratio of fringes within the central envelope.
* **Single Slits — Panel (b):** The narrow slit ($a = 0.020\text{ mm}$) produces a broad central maximum spanning tens of millimeters, whereas the wider slit ($a = 0.160\text{ mm}$) concentrates the intensity into a sharp central peak with closely spaced minima. Because single slits lack high-frequency interference fringes, wavelength fits to single-slit data are expected to yield larger uncertainties than double-slit fits.
* **Multiple Slits — Panel (c):** Increasing $N$ from $2$ to $5$ at $520\text{ nm}$ ($a = 0.040\text{ mm}$, $d = 0.125\text{ mm}$) leaves the positions of the principal maxima unchanged, while their widths narrow proportionally to $1/N$ and $N - 2$ secondary maxima emerge between consecutive principal orders.

Once experimental scans are collected, applying the validated fitting pipeline to the HeNe double-slit data will establish $L \pm \delta L$ without the systematic offset of direct physical measurement. Holding $L$ fixed will then allow direct extraction of $\lambda \pm \delta\lambda$ for each diode laser across the slit configurations. Finally, recalibrating the Ocean Optics spectrometer with the Hg-Ar lamp is expected to remove factory wavelength drift, bringing the spectrometer readings into agreement with both the calibrated diffraction grating and the Fraunhofer slit measurements within experimental uncertainty.

---

## 5. Conclusion

Combining a Monte Carlo-validated Fraunhofer fitting framework ($\mu_g = -0.016$, $\sigma_g = 1.06$) with HeNe distance calibration and Hg-Ar spectrometer calibration establishes a self-consistent methodology for optical characterization. The simulated diffraction profiles clearly predict the wavelength, aperture, and $N$-slit scaling behaviors to be measured in the laboratory, providing a verified computational foundation for cross-checking Fraunhofer diffraction against grating and calibrated fiber-optic spectroscopy.