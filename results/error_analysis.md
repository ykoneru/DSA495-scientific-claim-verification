# Held-out error analysis

Success means at least one annotated evidence document occurs in the top five. Examples use the smallest claim ID in each nonempty category, a reproducible selection rule. These examples are illustrative, not a random sample or a new performance estimate. Non-annotated retrievals may still be relevant.

All quoted sentences below are copied from SciFact abstracts. Source: Wadden et al. (2020), https://github.com/allenai/scifact. Abstracts: ODC-By 1.0; claims/annotations: CC BY 4.0.


## Both Succeed (105 claims)

Claim 42: **A high microerythrocyte count raises vulnerability to severe anemia in homozygous alpha (+)- thalassemia trait subjects.**

Annotated evidence IDs: [18174210].

Gold paper `18174210`: **Increased Microerythrocyte Count in Homozygous α+-Thalassaemia Contributes to Protection against Severe Malarial Anaemia**

Existing human annotation: CONTRADICT; not predicted by this system.

- Human-selected evidence sentence 1: Individuals homozygous for alpha(+)-thalassaemia have microcytosis and an increased erythrocyte count.

- Human-selected evidence sentence 9: We estimated that the haematological profile in children homozygous for alpha(+)-thalassaemia reduces the risk of SMA during acute malaria compared to children of normal genotype (relative risk 0.52; 95% confidence interval [CI] 0.24-1.12, p = 0.09).   


Existing human annotation: CONTRADICT; not predicted by this system.

- Human-selected evidence sentence 10: CONCLUSIONS The increased erythrocyte count and microcytosis in children homozygous for alpha(+)-thalassaemia may contribute substantially to their protection against SMA.


### Keyword top five

1. **Increased Microerythrocyte Count in Homozygous α+-Thalassaemia Contributes to Protection against Severe Malarial Anaemia** — document `18174210`, cosine 0.348813.
   - Query-similar sentence 1 (zero-based; cosine 0.8030): Individuals homozygous for alpha(+)-thalassaemia have microcytosis and an increased erythrocyte count.
   - Query-similar sentence 10 (zero-based; cosine 0.7038): CONCLUSIONS The increased erythrocyte count and microcytosis in children homozygous for alpha(+)-thalassaemia may contribute substantially to their protection against SMA.
2. **Direct visualization of the endomitotic cell cycle in living megakaryocytes: differential patterns in low and high ploidy cells.** — document `22948960`, cosine 0.291472.
   - Query-similar sentence 6 (zero-based; cosine 0.2387): This is the first study to document chromosomal segregation patterns during endomitosis ex vivo and to indicate their potential differential regulation in low and high ploidy cells.
   - Query-similar sentence 3 (zero-based; cosine 0.2101): Ex vivo time-lapse microscopy analysis indicated that chromosomal condensation occurs at early mitosis in all MKs.
3. **Mapping of a gene for severe pediatric gastroesophageal reflux to chromosome 13q14.** — document `12428137`, cosine 0.275897.
   - Query-similar sentence 3 (zero-based; cosine 0.2546): DESIGN A genome-wide scan of families affected by severe pediatric GER using polymorphic microsatellite markers spaced at an average of 8 centimorgans (cM), followed by haplotyping and by pairwise and multipoint linkage analyses.   

   - Query-similar sentence 8 (zero-based; cosine 0.2447): A gene for severe pediatric GER was mapped to a 13-cM region on chromosome 13q between microsatellite markers D13S171 and D13S263.
4. **Rembrandt Scholz** — document `74137632`, cosine 0.273139.
   - Query-similar sentence 10 (zero-based; cosine 0.2440): In Lithuania, up to two-thirds of the gain in temporary life expectancy were attributable to falling mortality from ischaemic heart disease whereas medical care otherwise seems to have had a negative impact.
   - Query-similar sentence 0 (zero-based; cosine 0.1508): This paper examines the potential impact of changes in medical care on changing population health in Lithuania, Hungary and Romania, with west Germany included for comparison.
5. **A family of phosphoinositide 3-kinases in Drosophila identifies a new mediator of signal transduction** — document `14328288`, cosine 0.268497.
   - Query-similar sentence 1 (zero-based; cosine 0.0934): Additionally, a PI 3-kinase activity which generates phosphatidylinositol 3-phosphate has been shown to be required for protein trafficking in yeast.   

   - Query-similar sentence 6 (zero-based; cosine 0.0927): CONCLUSIONS A family of PI 3-kinases in Drosophila, including a novel class represented by PI3K_68D, is described.

Observed: annotated documents found in the top five: [18174210].


### Semantic top five

1. **GENOTYPING OF THALASSEMIA IN MICROCYTIC HYPOCHROMIC ANEMIA PATIENTS FROM SOUTHWEST REGION OF IRAN** — document `40913091`, cosine 0.750066.
   - Query-similar sentence 10 (zero-based; cosine 0.7202): Molecular genotyping of α -thalassemia and s-thalassemia help to diagnose unexplained microcytosis, and thus prevent unnecessary iron supplementation.
   - Query-similar sentence 1 (zero-based; cosine 0.6801): Methodology: In total out of 850, 340 subjects with microcytic hypochromic anemia [MCV<80fl; MCH<27pg] from Southwest part of Iran, were studied in Research Center of Thalassemia and Hemoglobinopathies (RCTH) which is the only center working on hematology and oncology in Southwest (Khuzestan) region of Iran.
2. **Microcytosis, iron deficiency and thalassaemia in a multi-ethnic community: a pilot study.** — document `27889071`, cosine 0.670289.
   - Query-similar sentence 5 (zero-based; cosine 0.6676): Among ethnic minorities, microcytosis was present in 35% of males (one tenth were iron-deficient), and 45% of females (less than half were iron-deficient): an exclusion diagnosis of "probable alpha thalassaemia" could be made in the remainder.
   - Query-similar sentence 0 (zero-based; cosine 0.4982): The high prevalence of microcytosis (defined here as mean cell haemoglobin<27 pg) with no other abnormality is a principal cause of confusion in screening for haemoglobin disorders.
3. **Increased Microerythrocyte Count in Homozygous α+-Thalassaemia Contributes to Protection against Severe Malarial Anaemia** — document `18174210`, cosine 0.622328.
   - Query-similar sentence 1 (zero-based; cosine 0.8030): Individuals homozygous for alpha(+)-thalassaemia have microcytosis and an increased erythrocyte count.
   - Query-similar sentence 10 (zero-based; cosine 0.7038): CONCLUSIONS The increased erythrocyte count and microcytosis in children homozygous for alpha(+)-thalassaemia may contribute substantially to their protection against SMA.
4. **Thalassemia and malaria: new insights into an old problem.** — document `45218443`, cosine 0.558570.
   - Query-similar sentence 4 (zero-based; cosine 0.5741): Population and molecular genetic analysis of thalassemia variants, and microepidemiological studies of the relationship between alpha-thalassemia and malaria in the southwest Pacific, have provided unequivocal evidence for protection.
   - Query-similar sentence 2 (zero-based; cosine 0.4837): Epidemiological studies undertaken in the 1950s on hemoglobin S in Africa provided support for the "malaria hypothesis," but until recently it has proved extremely difficult to verify it for the thalassemias.
5. **Hemoglobin concentration in white, black, and Oriental children: is there a need for separate criteria in screening for anemia?** — document `4449524`, cosine 0.543873.
   - Query-similar sentence 4 (zero-based; cosine 0.4692): The differences still averaged 0.5 g/dl (P less than 0.001) after exclusion of all those with abnormal hemoglobin by electrophoresis (Hgb S and C) and those whose mean corpuscular volume was more than 5% below the normal mean for age (to exclude iron deficiency or thalassemia minor).
   - Query-similar sentence 1 (zero-based; cosine 0.4603): This difference could be a racial characteristic of blacks, or it might be due to a higher frequency of genetic traits such as thalassemia minor and hemoglobinopathies, or to environmental factors such as iron deficiency.

Observed: annotated documents found in the top five: [18174210].

Possible explanation (interpretation, not a causal test): For claim 42, keyword search puts the evidence paper first, and MiniLM puts it third. The claim and paper use similar words about small red blood cells and thalassemia, which may help keyword search. The dataset labels the paper CONTRADICT, so finding it does not mean the claim is supported.


## Semantic Only (64 claims)

Claim 3: **1,000 genomes project enables mapping of genetic sequence variation consisting of rare variants with larger penetrance effects than common variants.**

Annotated evidence IDs: [14717500].

Gold paper `14717500`: **Rare Variants Create Synthetic Genome-Wide Associations**

Existing human annotation: SUPPORT; not predicted by this system.

- Human-selected evidence sentence 2: We propose as an alternative explanation that variants much less common than the associated one may create "synthetic associations" by occurring, stochastically, more often in association with one of the alleles at the common site versus the other allele.

- Human-selected evidence sentence 5: We show that they are not only possible, but inevitable, and that under simple but reasonable genetic models, they are likely to account for or contribute to many of the recently identified signals reported in genome-wide association studies.

Existing human annotation: SUPPORT; not predicted by this system.

- Human-selected evidence sentence 7: In conclusion, uncommon or rare genetic variants can easily create synthetic associations that are credited to common variants, and this possibility requires careful consideration in the interpretation and follow up of GWAS signals.


### Keyword top five

1. **Rare and common variants: twenty arguments** — document `2739854`, cosine 0.432461.
   - Query-similar sentence 0 (zero-based; cosine 0.5232): Genome-wide association studies have greatly improved our understanding of the genetic basis of disease risk.
   - Query-similar sentence 2 (zero-based; cosine 0.3508): Here I review 20 arguments for and against each of these models of the genetic basis of complex traits and conclude that both classes of effect can be readily reconciled.
2. **Common and rare variants in multifactorial susceptibility to common diseases** — document `23389795`, cosine 0.336030.
   - Query-similar sentence 2 (zero-based; cosine 0.6990): The identification of rare variants involves the careful selection of candidate genes to examine, the availability of highly efficient resequencing techniques and the appropriate assessment of the functional consequences of the implicated variant.
   - Query-similar sentence 0 (zero-based; cosine 0.6098): Here, we give a historical overview of the search for genetic variants that influence the susceptibility of an individual to a chronic disease, from RA Fisher's seminal work to the current excitement of whole-genome association studies (WGAS).
3. **Natural variation in the parameters of innate immune cells is preferentially driven by genetic factors** — document `3672261`, cosine 0.326673.
   - Query-similar sentence 3 (zero-based; cosine 0.5879): Genome-wide association studies of 166 immunophenotypes identified 15 loci that showed enrichment for disease-associated variants.
   - Query-similar sentence 1 (zero-based; cosine 0.3455): To identify the relative effects of environmental and genetic factors on variation in the parameters of innate and adaptive immune cells in homeostatic conditions, we combined standardized flow cytometry of blood leukocytes and genome-wide DNA genotyping of 1,000 healthy, unrelated people of Western European ancestry.
4. **Anxiety** — document `4695046`, cosine 0.320444.
   - Query-similar sentence 3 (zero-based; cosine 0.2404): Narrative overview of key design features and end points, together with a random effects quantitative synthesis of comparable studies.   

   - Query-similar sentence 1 (zero-based; cosine 0.1917): DATA SOURCES Embase, Medline, PsycLIT, Cinahl, Cochrane Controlled Trials Register, and hand searches of key journals.   

5. **Thrombocytopenia as an Indicator of Malaria in Adult Population** — document `18344910`, cosine 0.308611.
   - Query-similar sentence 6 (zero-based; cosine 0.1348): Of them 82 patients (68%) had falciparum malaria while 39 patients (32%) had vivax infection.
   - Query-similar sentence 8 (zero-based; cosine 0.1314): The presence of thrombocytopenia may be a predictor of malaria in adult population.

Observed: annotated documents found in the top five: [].


### Semantic top five

1. **Rare and common variants: twenty arguments** — document `2739854`, cosine 0.648120.
   - Query-similar sentence 0 (zero-based; cosine 0.5232): Genome-wide association studies have greatly improved our understanding of the genetic basis of disease risk.
   - Query-similar sentence 2 (zero-based; cosine 0.3508): Here I review 20 arguments for and against each of these models of the genetic basis of complex traits and conclude that both classes of effect can be readily reconciled.
2. **Common and rare variants in multifactorial susceptibility to common diseases** — document `23389795`, cosine 0.641221.
   - Query-similar sentence 2 (zero-based; cosine 0.6990): The identification of rare variants involves the careful selection of candidate genes to examine, the availability of highly efficient resequencing techniques and the appropriate assessment of the functional consequences of the implicated variant.
   - Query-similar sentence 0 (zero-based; cosine 0.6098): Here, we give a historical overview of the search for genetic variants that influence the susceptibility of an individual to a chronic disease, from RA Fisher's seminal work to the current excitement of whole-genome association studies (WGAS).
3. **Understanding mechanisms underlying human gene expression variation with RNA sequencing** — document `4378885`, cosine 0.632866.
   - Query-similar sentence 6 (zero-based; cosine 0.6188): Our results illustrate the power of high-throughput sequencing for the joint analysis of variation in transcription, splicing and allele-specific expression across individuals.
   - Query-similar sentence 4 (zero-based; cosine 0.5750): Using the genotypes from the HapMap project, we identified more than a thousand genes at which genetic variation influences overall expression levels or splicing.
4. **Rare Variants Create Synthetic Genome-Wide Associations** — document `14717500`, cosine 0.619480.
   - Query-similar sentence 7 (zero-based; cosine 0.6357): In conclusion, uncommon or rare genetic variants can easily create synthetic associations that are credited to common variants, and this possibility requires careful consideration in the interpretation and follow up of GWAS signals.
   - Query-similar sentence 0 (zero-based; cosine 0.6239): Genome-wide association studies (GWAS) have now identified at least 2,000 common variants that appear associated with common diseases or related traits (http://www.genome.gov/gwastudies), hundreds of which have been convincingly replicated.
5. **Resequencing studies of nonmodel organisms using closely related reference genomes: optimal experimental designs and bioinformatics approaches for population genomics.** — document `45200347`, cosine 0.607935.
   - Query-similar sentence 8 (zero-based; cosine 0.5403): Studies without species-specific reference genome should thus aim for low read depth and avoid genotype calling whenever individual genotypes are not essential.
   - Query-similar sentence 6 (zero-based; cosine 0.5398): Genotype–haplotype calling returns more accurate estimates irrespective of the divergence to the reference genome, but requires moderate depth (8–20X).

Observed: annotated documents found in the top five: [14717500].

Possible explanation (interpretation, not a causal test): For claim 3, MiniLM finds the evidence paper at rank 4, but keyword search misses it. The paper explains how rare genetic variants can create signals that seem to come from common variants. MiniLM may pick up this connection even when the wording is different. This is a possible reason for the result, not something we tested.


## Keyword Only (1 claims)

Claim 70: **Activation of PPM1D suppresses p53 function.**

Annotated evidence IDs: [4414547, 5956380].

Gold paper `4414547`: **Mosaic PPM1D mutations are associated with predisposition to breast and ovarian cancer**

Existing human annotation: SUPPORT; not predicted by this system.

- Human-selected evidence sentence 5: Functional studies demonstrate that the mutations result in enhanced suppression of p53 in response to ionizing radiation exposure, suggesting that the mutant alleles encode hyperactive PPM1D isoforms.

Gold paper `5956380`: **Exome sequencing identifies somatic gain-of-function PPM1D mutations in brainstem gliomas**

Existing human annotation: SUPPORT; not predicted by this system.

- Human-selected evidence sentence 5: PPM1D mutations were mutually exclusive with TP53 mutations in BSG and attenuated p53 activation in vitro.

- Human-selected evidence sentence 6: PPM1D mutations were truncating alterations in exon 6 that enhanced the ability of PPM1D to suppress the activation of the DNA damage response checkpoint protein CHK2.


### Keyword top five

1. **Regulation of autophagy by cytoplasmic p53** — document `11903247`, cosine 0.425210.
   - Query-similar sentence 5 (zero-based; cosine 0.6162): Inhibition of p53 degradation prevented the activation of autophagy in several cell lines, in response to several distinct stimuli.
   - Query-similar sentence 1 (zero-based; cosine 0.6122): Here we show that deletion, depletion or inhibition of p53 can induce autophagy in human, mouse and nematode cells subjected to knockout, knockdown or pharmacological inhibition of p53.
2. **`Gain of function' phenotype of tumor-derived mutant p53 requires the oligomerization/nonsequence-specific nucleic acid-binding domain** — document `35684881`, cosine 0.399726.
   - Query-similar sentence 0 (zero-based; cosine 0.6525): Tumor-derived p53 mutants can transcriptionally activate a number of promoters of genes involved in cellular proliferation.
   - Query-similar sentence 7 (zero-based; cosine 0.6108): For the EGFR and MDR-1 promoters, all these mutants have significantly lower transactivation ability than intact p53-281G.
3. **Regulation of p53 in response to DNA damage** — document `43880096`, cosine 0.393919.
   - Query-similar sentence 6 (zero-based; cosine 0.6634): Recent work has suggested that this regulation is brought about largely through DNA damage triggering a series of phosphorylation, de-phosphorylation and acetylation events on the p53 polypeptide.
   - Query-similar sentence 4 (zero-based; cosine 0.6561): Activation of p53 in response to DNA damage is associated with a rapid increase in its levels and with an increased ability of p53 to bind DNA and mediate transcriptional activation.
4. **Deubiquitination of p53 by HAUSP is an important pathway for p53 stabilization** — document `4389394`, cosine 0.374361.
   - Query-similar sentence 1 (zero-based; cosine 0.7065): Stabilization of p53 is crucial for its tumour suppressor function.
   - Query-similar sentence 0 (zero-based; cosine 0.6788): The p53 tumour suppressor is a short-lived protein that is maintained at low levels in normal cells by Mdm2-mediated ubiquitination and subsequent proteolysis.
5. **Exome sequencing identifies somatic gain-of-function PPM1D mutations in brainstem gliomas** — document `5956380`, cosine 0.367912.
   - Query-similar sentence 5 (zero-based; cosine 0.7968): PPM1D mutations were mutually exclusive with TP53 mutations in BSG and attenuated p53 activation in vitro.
   - Query-similar sentence 3 (zero-based; cosine 0.6608): This study led to the discovery of tumor-specific mutations in PPM1D, encoding wild-type p53-induced protein phosphatase 1D (WIP1), in 37.5% of the BSGs that harbored hallmark H3F3A mutations encoding p.

Observed: annotated documents found in the top five: [5956380].


### Semantic top five

1. **Unravelling mechanisms of p53-mediated tumour suppression** — document `9483851`, cosine 0.681424.
   - Query-similar sentence 0 (zero-based; cosine 0.7143): p53 is a crucial tumour suppressor that responds to diverse stress signals by orchestrating specific cellular responses, including transient cell cycle arrest, cellular senescence and apoptosis, which are all processes associated with tumour suppression.
   - Query-similar sentence 2 (zero-based; cosine 0.7012): In this Opinion article, we discuss the roles of classical p53 functions, as well as emerging p53-regulated processes, in tumour suppression.
2. **Regulation of p53 in response to DNA damage** — document `43880096`, cosine 0.658165.
   - Query-similar sentence 6 (zero-based; cosine 0.6634): Recent work has suggested that this regulation is brought about largely through DNA damage triggering a series of phosphorylation, de-phosphorylation and acetylation events on the p53 polypeptide.
   - Query-similar sentence 4 (zero-based; cosine 0.6561): Activation of p53 in response to DNA damage is associated with a rapid increase in its levels and with an increased ability of p53 to bind DNA and mediate transcriptional activation.
3. **Deubiquitination of p53 by HAUSP is an important pathway for p53 stabilization** — document `4389394`, cosine 0.656406.
   - Query-similar sentence 1 (zero-based; cosine 0.7065): Stabilization of p53 is crucial for its tumour suppressor function.
   - Query-similar sentence 0 (zero-based; cosine 0.6788): The p53 tumour suppressor is a short-lived protein that is maintained at low levels in normal cells by Mdm2-mediated ubiquitination and subsequent proteolysis.
4. **Identification of a novel p53 functional domain that is necessary for mediating apoptosis.** — document `9169645`, cosine 0.633190.
   - Query-similar sentence 4 (zero-based; cosine 0.6656): A more extensive deletion, which eliminates the N-terminal 63 amino acids, renders p53 completely inert in mediating apoptosis.
   - Query-similar sentence 0 (zero-based; cosine 0.6538): The ability of p53 to induce apoptosis requires its sequence-specific DNA binding activity; however, the transactivation-deficient p53(Gln22-Ser23) can still induce apoptosis.
5. **Putting p53 in Context** — document `27949347`, cosine 0.629378.
   - Query-similar sentence 1 (zero-based; cosine 0.6716): Functionally, p53 is activated by a host of stress stimuli and, in turn, governs an exquisitely complex anti-proliferative transcriptional program that touches upon a bewildering array of biological responses.
   - Query-similar sentence 2 (zero-based; cosine 0.6359): Despite the many unveiled facets of the p53 network, a clear appreciation of how and in what contexts p53 exerts its diverse effects remains unclear.

Observed: annotated documents found in the top five: [].

Possible explanation (interpretation, not a causal test): For claim 70, keyword search finds one of the two evidence papers at rank 5. MiniLM misses both and returns other papers about p53. It may focus more on the general topic than the specific link between PPM1D and p53. This is the only keyword-only success. Since keyword search finds one of two evidence papers, its Recall@5 is 0.5.


## Both Fail (18 claims)

Claim 133: **Assembly of invadopodia is triggered by focal generation of phosphatidylinositol-3,4-biphosphate and the activation of the nonreceptor tyrosine kinase Src.**

Annotated evidence IDs: [16280642].

Gold paper `16280642`: **Sequential signals toward podosome formation in NIH-src cells**

Existing human annotation: SUPPORT; not predicted by this system.

- Human-selected evidence sentence 3: The expression of various phosphoinositide-binding domains revealed that the podosomes in Src-transformed NIH3T3 (NIH-src) cells are enriched with PtdIns(3,4)P2, suggesting an important role of this phosphoinositide in podosome formation.

- Human-selected evidence sentence 4: Live-cell imaging analysis revealed that Src-expression stimulated podosome formation at focal adhesions of NIH3T3 cells after PtdIns(3,4)P2 accumulation.


### Keyword top five

1. **Rapid induction of Alternative Lengthening of Telomeres by depletion of the histone chaperone ASF1** — document `12156187`, cosine 0.611982.
   - Query-similar sentence 3 (zero-based; cosine 0.2293): The induction of ALT characteristics in this setting led to the simultaneous suppression of telomerase.
   - Query-similar sentence 4 (zero-based; cosine 0.1926): We determined that ALT induction is positively regulated by the proteins RAD17 and BLM and negatively regulated by EXO1 and DNA2.
2. **Staphylococcus aureus and Candida albicans infection (animal experiments).** — document `35321950`, cosine 0.603128.
   - Query-similar sentence 3 (zero-based; cosine 0.1665): Furthermore, these observations also demonstrate the importance of controlling the bacterial flora of mice for pure mycological studies.
   - Query-similar sentence 2 (zero-based; cosine 0.0663): In view of the facts that the proteolytic end-products of C. albicans can offer a good substratum for the growth of S. aureus and the latter may be isolated from the intestinal tract of apparently healthy mice, possibly as a constituent of the transient microflora, the co-existence of these two important aetiologic agents of endogenous infections as encountered during this study appears to be of great clinical interest.
3. **Pathogenesis of diseases associated with antineutrophil cytoplasm autoantibodies.** — document `27789588`, cosine 0.599078.
   - Query-similar sentence 2 (zero-based; cosine 0.2444): In the present review, we first focus on the mechanisms triggering the development of ANCA, including the potential role of microbial superantigens and the possible defect(s) in the progression of apoptosis or in the removal of apoptotic cells.
   - Query-similar sentence 4 (zero-based; cosine 0.1803): Mechanisms of neutrophil activation by ANCA include the engagement of Fcgamma receptors, the possible mechanisms of neutrophil-mediated tissue damage, and the neutrophil-endothelial interaction.
4. **Activation of the estrogen receptor through phosphorylation by mitogen-activated protein kinase.** — document `4662264`, cosine 0.598222.
   - Query-similar sentence 1 (zero-based; cosine 0.3317): This Ser118 is phosphorylated by mitogen-activated protein kinase (MAPK) in vitro and in cells treated with epidermal growth factor (EGF) and insulin-like growth factor (IGF) in vivo.
   - Query-similar sentence 3 (zero-based; cosine 0.3247): Thus, the activity of the amino-terminal AF-1 of the ER is modulated by the phosphorylation of Ser118 through the Ras-MAPK cascade of the growth factor signaling pathways.
5. **Notch promotes survival of pre–T cells at the β-selection checkpoint by regulating cellular metabolism** — document `24387017`, cosine 0.592383.
   - Query-similar sentence 3 (zero-based; cosine 0.4093): Furthermore, the trophic effects of Notch signaling were mediated by the pathway of phosphatidylinositol-3-OH kinase and the kinase Akt, such that expression of active Atk overcame the requirement for Notch in β-selection.
   - Query-similar sentence 7 (zero-based; cosine 0.4051): In the fourth sentence of the second paragraph of the introduction, the name of the second kinase mentioned, "PI(3)K-dependent kinase 1," was incorrect; this should read "phosphoinositide-dependent kinase 1.

Observed: annotated documents found in the top five: [].


### Semantic top five

1. **Molecular mechanisms of invadopodium formation: the role of the N-WASP–Arp2/3 complex pathway and cofilin** — document `86694016`, cosine 0.602424.
   - Query-similar sentence 7 (zero-based; cosine 0.6260): These results indicate that EGF receptor signaling regulates invadopodium formation through the N-WASP–Arp2/3 pathway and cofilin is necessary for the stabilization and maturation of invadopodia.
   - Query-similar sentence 4 (zero-based; cosine 0.5897): Time-lapse analysis revealed that invadopodia are formed de novo at the cell periphery and their lifetime varies from minutes to several hours.
2. **Cortactin regulates cofilin and N-WASp activities to control the stages of invadopodium assembly and maturation** — document `12640810`, cosine 0.586810.
   - Query-similar sentence 2 (zero-based; cosine 0.6962): We have dissected the stages of invadopodium assembly and maturation and show that invadopodia use cortactin phosphorylation as a master switch during these processes.
   - Query-similar sentence 1 (zero-based; cosine 0.6742): The mechanisms regulating invadopodium assembly and maturation are not understood.
3. **Changes in the levels of inositol phosphates after agonist-dependent hydrolysis of membrane phosphoinositides.** — document `22025252`, cosine 0.526536.
   - Query-similar sentence 12 (zero-based; cosine 0.5435): The absence of inositol 1:2-cyclic phosphate could indicate that, at very short times after stimulation, phosphatidylinositol is not catabolized by its specific phosphodiesterase, or that any cyclic derivative liberated is rapidly hydrolysed by inositol 1:2-cyclic phosphate 2-phosphohydrolase.
   - Query-similar sentence 11 (zero-based; cosine 0.5411): These results suggest that the earliest event in the stimulus-response pathway is the hydrolysis of polyphosphoinositides by a phosphodiesterase to yield inositol 1,4,5-trisphosphate and inositol 1,4-bisphosphate, which are subsequently hydrolysed to inositol 1-phosphate and inositol.
4. **Dynamic interactions of cortactin and membrane type 1 matrix metalloproteinase at invadopodia: defining the stages of invadopodia formation and function.** — document `6969753`, cosine 0.510250.
   - Query-similar sentence 2 (zero-based; cosine 0.6566): Little is known about the formation, function, and regulation of invadopodia.
   - Query-similar sentence 3 (zero-based; cosine 0.5588): Here, we show that invadopodia have two distinct aspects: (a) structural for organizing the cellular actin cytoskeleton to form membrane protrusions and (b) functional for using proteolytic enzyme(s) for ECM degradation.
5. **Membrane lipids in invadopodia and podosomes: Key structures for cancer invasion and metastasis** — document `17934082`, cosine 0.506442.
   - Query-similar sentence 4 (zero-based; cosine 0.5972): However, it remains largely unknown how these components are assembled into invadopodia/podosomes and how the assembly process is spatially and temporally regulated.
   - Query-similar sentence 5 (zero-based; cosine 0.5964): This review will summarize recent progress on the molecular mechanisms of invadopodia/podosome formation, with strong emphasis on the roles of lipid rafts and phosphoinositides.

Observed: annotated documents found in the top five: [].

Possible explanation (interpretation, not a causal test): For claim 133, neither method finds the evidence paper in its top five. The claim uses invadopodia, while the paper uses podosomes and PtdIns(3,4)P2. That wording difference may make the connection harder for MiniLM to find. Common words like "of" and "the" may raise the keyword scores of unrelated papers. These are possible reasons, not tested causes. Some papers without evidence annotations may still be useful.
