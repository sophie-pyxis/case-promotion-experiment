**English** | [Português](pt-BR/references.md)

# Sources: Which discount pays?

Each source is here because it supports a choice in this repository. Checked on 26 December 2026. "Opened" says what was read.

| Source | Type | What it supports here | Opened |
| --- | --- | --- | --- |
| Deng, A., Xu, Y., Kohavi, R. and Walker, T. (2013). *Improving the sensitivity of online controlled experiments by utilizing pre-experiment data*. WSDM 2013. [doi:10.1145/2433396.2433413](https://doi.org/10.1145/2433396.2433413) | Peer-reviewed paper | CUPED, and the rule to use only information from before the launch (ADR 0007) | Relevant parts of the full text |
| Lan, K. K. G. and DeMets, D. L. (1983). *Discrete sequential boundaries for clinical trials*. Biometrika 70(3), 659-663. [doi:10.1093/biomet/70.3.659](https://doi.org/10.1093/biomet/70.3.659) | Peer-reviewed paper | The alpha-spending function and its table for five looks (ADR 0005) | Relevant parts of the full text |
| Fabijan, A. et al. (2019). *Diagnosing sample ratio mismatch in online controlled experiments*. KDD 2019. [doi:10.1145/3292500.3330722](https://doi.org/10.1145/3292500.3330722) | Peer-reviewed paper | The split check; about 6% of experiments at one large company had the fault | Relevant parts of the full text |
| Waudby-Smith, I., Arbour, D., Sinha, R., Kennedy, E. H. and Ramdas, A. (2024). *Time-uniform central limit theory and asymptotic confidence sequences*. The Annals of Statistics 52(6). [doi:10.1214/24-AOS2408](https://doi.org/10.1214/24-AOS2408) | Peer-reviewed paper | The always-valid interval (ADR 0005) | Relevant parts of the [preprint](https://arxiv.org/abs/2103.06476) |
| Neslin, S. A., Henderson, C. and Quelch, J. (1985). *Consumer promotions and the acceleration of product purchases*. Marketing Science 4(2), 147-165. [doi:10.1287/mksc.4.2.147](https://doi.org/10.1287/mksc.4.2.147) | Peer-reviewed paper | Pull-forward: promotions move purchases in time (ADR 0004) | Abstract |
| Rosenbaum, P. R. and Rubin, D. B. (1983). *The central role of the propensity score in observational studies for causal effects*. Biometrika 70(1), 41-55. [doi:10.1093/biomet/70.1.41](https://doi.org/10.1093/biomet/70.1.41) | Peer-reviewed paper | What to do when a test is impossible (ADR 0001) | Relevant parts of the full text |
| Whitehouse, J. (2024). *Modern martingale methods: theory and applications*. Carnegie Mellon University. [doi:10.1184/R1/28498625](https://doi.org/10.1184/R1/28498625.v1) | PhD thesis | Theory behind intervals that hold at every moment (ADR 0005) | Abstract and record |
| Kohavi, R., Tang, D. and Xu, Y. (2020). *Trustworthy online controlled experiments*. Cambridge University Press. [doi:10.1017/9781108653985](https://doi.org/10.1017/9781108653985) | Book | Metrics, checks, and how tests fail | [Site of the book](https://experimentguide.com/) and record |
| Lakens, D. *Improving your statistical inferences*, chapter 10, Sequential analysis. [lakens.github.io](https://lakens.github.io/statistical_inferences/10-sequential.html) | Signed online textbook | The error of 14.2% after five looks, quoted from Armitage and others (1969) | Chapter |
| European Medicines Agency. *ICH Topic E9, Statistical principles for clinical trials*, section 4.5. [Document](https://www.ema.europa.eu/en/documents/scientific-guideline/ich-e-9-statistical-principles-clinical-trials-step-5_en.pdf) | Regulator text | Interim looks and the stopping rule belong in the plan (ADR 0005) | Relevant parts of the full text |
| ISO/IEC/IEEE 42010:2022. *Software, systems and enterprise: Architecture description*. [Catalogue](https://www.iso.org/standard/74393.html) | Standard | Readers, concerns and views in the architecture document | Catalogue page |
| ISO/IEC 25010:2023. *Product quality model*. [Catalogue](https://www.iso.org/standard/78176.html) | Standard | Names of the quality attributes | Catalogue page |
| Casper, T. C. *ldbounds: Lan-DeMets method for group sequential boundaries*, package guide, page 9. [CRAN](https://cran.r-project.org/web/packages/ldbounds/vignettes/ldbounds.pdf) | Official documentation | The published limits 4.8769, 3.3569, 2.6803, 2.2898 and 2.0310 used in a test | Relevant parts of the full text |
| R Core Team. *p.adjust: Adjust p-values for multiple comparisons*. [Manual](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html) | Official documentation | Holm's method is valid under arbitrary assumptions and better than plain Bonferroni | Page |
| SciPy community. *scipy.stats.chisquare*. [Manual](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chisquare.html) | Official documentation | The test of the split, with equal shares as default | Page |
| The Open Group. *The TOGAF Standard, 10th Edition*. [opengroup.org](https://www.opengroup.org/togaf) | Framework | Phases in the architecture document | Page |
| Brown, S. *The C4 model for visualising software architecture*. [c4model.com](https://c4model.com) | Signed technical article | Context and component levels of the figures | Page |
| Nygard, M. (2011). *Documenting architecture decisions*. [cognitect.com](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) | Signed technical article | Format of the decision records | Page |

## From the author

The picture of the control chart on the page comes from my article [*Six Sigma: o que um gráfico de controle revela quando a média parece estável*](https://dev.to/sophie-pyxis/six-sigma-o-que-um-grafico-de-controle-revela-quando-a-media-parece-estavel-3klg) (in Portuguese). A control chart and a planned test share one idea: the limits come before the data. The other pictures of the article were left out, because they explain process control and not experiments.
