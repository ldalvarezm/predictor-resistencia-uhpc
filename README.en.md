# UHPC/UHPFRC compressive strength predictor

[Versión en español](README.md)

Machine learning model that estimates the compressive strength (MPa) of ultra-high-performance concrete from the mix design, curing, age and test specimen. It includes validation by study, SHAP interpretation and a Streamlit app. It is the second project in a series on data science applied to civil engineering; the first, on conventional concrete, is [predictor-resistencia-concreto](https://github.com/ldalvarezm/predictor-resistencia-concreto) and its app is at <https://predictor-concreto.streamlit.app/>.

## Live app

<https://predictor-uhpc.streamlit.app/>

![Streamlit app with the initial values](reports/figures/app_01_valores_iniciales.png)

A support tool for comparing mix design alternatives: it warns when an input falls outside what the model has seen and does not replace laboratory tests. The app interface is in Spanish.

## Result in one sentence

For a mix from a study the model has not seen, the typical error is about 25 MPa (RMSE 25.3 MPa; R² of 0.57 with all ages and 0.21 at 28 days). It is useful for **comparing alternatives against each other** (within each study it ranks mixes well), not for giving an absolute value.

## Why validation matters so much

Rows in this kind of data are not independent: the same mix design appears with several curing regimes and ages, and mixes from the same paper share materials and test method. With the Random Forest, on the training set (5 folds and 5 seeds):

| Validation scheme | RMSE (MPa) | R² |
|---|---|---|
| Random (by rows) | 12.20 | 0.91 |
| By mix (exact mix design) | 13.70 | 0.89 |
| **By study** | **23.82** | **0.66** |

Random validation gives half the error that appears when predicting a new study. Most of the gap appears when moving from mix to study, so every decision in the project was made with validation by study.

## Results on the held-out test set

34 of the 168 studies were set aside (seed 2026, before exploring or tuning anything) and evaluated **once**, with the model already fixed and versioned. Brackets show the 95% interval from resampling studies.

| | XGBoost | Physical baseline |
|---|---|---|
| RMSE, all ages | 25.34 MPa [18.02, 31.83] | 30.11 [23.06, 36.93] |
| R², all ages | 0.57 [0.34, 0.73] | 0.39 [0.08, 0.57] |
| RMSE, 28 days | 29.86 MPa [17.69, 36.89] | 34.74 [22.90, 42.39] |
| R², 28 days | 0.21 [-0.25, 0.54] | -0.07 [-0.68, 0.32] |

The model reduces the RMSE of the baseline (a regression on water/binder, age and curing) by 4.78 MPa [2.59, 7.10]. At 28 days the R² interval includes negative values: it cannot be ruled out that the model explains very little of the variation between studies.

![Observed versus predicted on the held-out test set](reports/figures/prueba_01_observado_vs_predicho.png)

**Where the error is.** 60% of the squared error is an offset specific to each study (the model gets the ranking of mixes right, but not the level of each study), and two studies (17% of the pairs) account for 52% of the error. Within each study, at 28 days, the Spearman correlation between observed and predicted has a median of 0.71 and is positive in 24 of 26 studies.

## What the model learned

- **Importance (SHAP).** At 28 days, curing (32%) and fibres (23%) dominate. With all ages, age dominates (30%).
- **One-variable curves (consistent with physics).** Raising water/binder lowers strength (about 14 MPa per +0.1); thermal curing adds about 32 MPa and autoclave about 61 MPa compared with ambient curing; steel fibre adds about 26 MPa up to 0.15 fibre/binder and then saturates.
- **A reading that did not hold.** The error was thought to come from trees not extrapolating. The data do not support that as the main cause, and it was corrected in writing (`docs/diagnostico_prueba.md`).

![SHAP contributions](reports/figures/shap_01_resumen.png)

## Limitations

- **Error of about 25 MPa** for a new study (about 30 at 28 days). Most of it is a study-level offset that the model cannot know.
- **Little data beyond 28 days for thermal and autoclave curing** (0 to 10 studies per age). Their predictions at other ages are extrapolations.
- **The model does not extrapolate:** more steel fibre than seen in the data (fibre/binder above 0.23) does not raise the prediction.
- **The admixture is not identified.** The model uses it, but in the data its effect cannot be separated from that of other variables. It should not be read as "more admixture, less strength".
- **The specimen (shape and size) is used as a control.** Almost no study compares two sizes, so no size effect is estimated.
- **Glass and carbon fibres:** only 6 and 2 mixes, each from a single study.
- **Heterogeneous data.** Studies report quantities with different criteria; kg/m³ was assumed and mostly ratios are used (water/binder and fractions). Mixes with atypical total mass were flagged, not removed.
- **Small test set:** 33 studies with strength values, hence the wide intervals.
- **The app model was retrained on all the data** (training and test): it has no external evaluation. The figures above are those of the test of the earlier model, with the same hyperparameters.
- **These are associations learned from the literature, not causal relationships.**
- **The app warns** when an input falls outside what the model has seen (at least one warning is raised for 17.8% of the mixes in the data themselves).

## Data

The dataset by Malik et al. was used:

> Malik, U. J., Lee, C. K., Mohotti, D. and Mo, H. (2025). *Global Dataset of UHPC Mix Designs with Supplementary Cementitious Materials, Nano Additives, and Sustainable Fillers*. Mendeley Data, v2. DOI [10.17632/czb7ww5pkz.2](https://doi.org/10.17632/czb7ww5pkz.2). License CC BY 4.0.

It gathers 2188 mixes from 168 publications from 27 countries; 166 of those publications contribute compressive strength (3915 mix-age pairs). The original files are in `data/raw/`, unmodified, with their hashes in `docs/hashes_raw.txt`.

Two other datasets were downloaded, compared and discarded (`docs/comparacion_datasets.md`):
- **Mahjoubi and Bao** (Stevens): 41% of its strengths have three or more decimals (a sign of model-generated values), its variables have no names and it carries no study or age.
- **Kashem et al.**: it has no study column and 37% of its rows coincide with rows of the main dataset.

According to the Mendeley Data page of each one, all three are licensed CC BY 4.0 (`docs/licencias.md`).

## Method in brief

1. **Data audit** before using them: structure, studies, duplicates, units and total mass per m³.
2. **Cleaning without imputation:** gaps stay as gaps and doubtful rows are flagged instead of deleted.
3. **Split by study**, fixed before exploring, and the test set used once.
4. **Variables as ratios** (water/binder, fractions of additions, fibre/binder).
5. **Validation in three schemes** (random, by mix and by study), with 5 seeds and 5 folds.
6. **Comparison with a physical baseline** and among three algorithms (Random Forest, XGBoost and LightGBM): by study they give the same result (RMSE 23.8 to 23.9 MPa).
7. **Tuning with Optuna and nested validation by study.**
8. **Held-out test, error diagnosis, SHAP and one-variable sweeps.**
9. **App using the same calculation functions as the training**, tested with the 3915 real pairs.

Each step has its own document in `docs/` (in Spanish), with the expectations written **before** seeing the results and whether they were met or not.

## Repository structure

```
app/            Streamlit app, its tests and the lightweight requirements.txt
data/raw/       original files of the three datasets
data/processed/ split by study (split_estudios.csv)
docs/           one document per stage: decisions, results and limits (in Spanish)
models/         final model, app model, baseline and metadata
notebooks/      analysis in order (01 to 16)
reports/        results as CSV and figures
src/            code: loading, cleaning, variables, validation and app
```

## How to run the app

To run it on your computer (a hosted version is linked above) you need Python 3.13. In PowerShell:

```powershell
git clone https://github.com/ldalvarezm/predictor-resistencia-uhpc.git
cd predictor-resistencia-uhpc
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

To check the app without opening the browser: `python app/prueba_app.py`.

## Reproducing the analysis

```powershell
pip install -r requirements-lock.txt
```

The version record corresponds to Windows with Python 3.13.17. The notebooks in `notebooks/` are run in order. **Do not rerun** the tuning and saving cells of notebook 08 or the training cells of notebook 14: they would regenerate the models and change their hashes (`docs/hashes_modelo_final.txt` and `docs/hashes_modelo_app.txt`). Nor should the split be redrawn.

## License

The code is released under the MIT license (`LICENSE`). The data have their own license (CC BY 4.0) and must be cited as indicated above.

## Author

Luis Daniel Alvarez Medina, civil engineer. GitHub: [@ldalvarezm](https://github.com/ldalvarezm). LinkedIn: [luis-daniel-alvarez-medina](https://www.linkedin.com/in/luis-daniel-alvarez-medina-10a0ab2a2/).