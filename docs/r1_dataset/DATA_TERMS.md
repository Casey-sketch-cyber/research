# Data sources, transformations and attribution

The study software is provided under the MIT license in LICENSE. The authors make their original numerical tables and generated data available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent of the rights they hold. Keep the source attributions and describe any further changes. Source-specific terms remain applicable.

## Residential geometry

- Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna. [Swiss Dwellings, version 3.0.0](https://doi.org/10.5281/zenodo.7788422). Archilyse AG, 2022. CC BY 4.0. The public record provides the archive and metadata.
- Mohamed Abouagour and Eleftherios Garyfallidis. [ResPlan](https://github.com/m-agour/ResPlan), 2025. [Source files and provider labels](https://github.com/m-agour/ResPlan/tree/e2b78fe069aee1ab1e1828a612743f308e3c32a7) and [license](https://github.com/m-agour/ResPlan/blob/main/LICENSE). CC BY 4.0 covers the data contributions controlled by the providers. Their software is distributed under MIT terms. The license does not extend to the original real-estate renderings.

The study converts geometry to local metric coordinates, maps room functions, screens and deduplicates plans and derives opaque keys and area summaries. It measures bedroom dimensions, fits furniture and scores scheduled layouts. Illustrative normalized geometry and placements are transformed examples. The 20 orthographic views are study renderings made from the fitted layouts of two generated shells and a transformed Swiss Dwellings example. The compact archive distributes print-size versions of these views. No original listing image is included. The compact roster includes all eligible deduplicated units for selection analyses. The distribution of the full source pool is available separately in the counts files.

## Other materials

- Jasmine Collins and colleagues. [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html). CC BY 4.0. The study summarizes product dimensions for a plausibility check. It includes neither listing images nor 3D product models.
- Hong Kong Census and Statistics Department, via [DATA.GOV.HK, 2021 Population Census on subdivided units](https://data.gov.hk/en-data/dataset/hk-censtatd-census_geo-2021-population-census-su-by-dcd). Any use of those source tables is subject to the [portal terms](https://data.gov.hk/en/terms-and-conditions). The modeled Hong Kong units are generated shape templates. Their fitted scores describe the design grid without census weights.
- The room comparison uses numerical quantities attributed in `results/expR/source_values.csv` to [Bu and Che Mat](https://doi.org/10.13189/cea.2026.140514). The bedroom criterion adapts dimensional rules from [Özer and Jacoby](https://doi.org/10.1080/09613218.2022.2070452). Neither publication's images are reproduced here.

The input hashes, geometry generation and selection steps are documented in the full project's `docs/REPRODUCING.md`. Public sources are accessible from their respective records without an individual author request.
