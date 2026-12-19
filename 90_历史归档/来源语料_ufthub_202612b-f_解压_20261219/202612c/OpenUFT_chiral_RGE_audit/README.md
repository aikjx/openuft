# OpenUFT — chiral mass and gauge running audit
## Scope
Only c=1; [hbar]=ML and [G]=L/M. Energies in GeV are numerical reference values; M_P=sqrt(hbar/G).
A known chiral mass mechanism removes the necessity of tying electric charge to a KK momentum mass. Tree-level m_e=y_e v/sqrt(2). This does not predict y_e.
## Gauge group
Spin(10) spinor 16 decomposes under SU(5) as 10 + anti-5 + 1. One SM generation plus conjugate right-handed neutrino. The six standard anomaly checks in verify.py use left-handed Weyl fields and Q=T3+Y.
## One-loop running
a_i=1/alpha_i; a_i(mu)=a_i(MZ)-b_i ln(mu/MZ)/(2 pi).
SU(5) normalization a1=(3/5) cos^2(theta_W)/alpha_EM.
Illustrative rounded inputs MZ=91.1876 GeV, alpha_EM^-1=127.95, sin^2=0.23122, alpha_s=.118.
SM b=(41/10,-19/6,-7). No common crossing.
## Illustrative thresholds (fitted, not predictions)
One Dirac (1,3,0) and one Majorana (8,1,0), written SU(3),SU(2),Y. Contributions delta b2=8/3 and delta b3=2. Choose U=1e16 GeV and solve the two masses from equality. No full Spin(10) completion, matching, proton decay or two-loop check. This is an EFT existence example only.
## Limits
Gravity is not unified. G, hbar, alpha, Yukawa matrices, and new thresholds are not predicted. The GUT scale is chosen, not derived. No repository modification or experimental verification.
## Reproduce
python verify.py
## References
https://link.springer.com/article/10.1140/epjc/s10052-023-11928-7
https://academic.oup.com/ptep/article/2024/8/08C101/7687822
https://link.springer.com/article/10.1140/epjc/s10052-020-08679-0
https://academic.oup.com/ptep/article/2021/3/033B01/6105209
