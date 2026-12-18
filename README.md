# One Piece Bounty Predictor

An end-to-end machine learning project that predicts character bounties in the One Piece universe using natural language processing, transformer embeddings and domain-specific feature engineering.

The project estimates bounties based on characters' abilities, achievements, affiliations, influence and perceived threat to the World Government.

## Live Demo

[Launch the Streamlit application](https://bounty-predictor-kqq9crh6hqwbsvovl92yyp.streamlit.app/)

Explore predicted bounties for 1,544 characters through an interactive application featuring dynamically generated wanted posters and comparisons against known bounties.

## Dataset

- 1,544 characters collected from the One Piece Wiki.
- 52,000+ cleaned sentences describing character abilities, history and relationships.
- 127 characters with confirmed numerical bounty labels.
- Explicit bounty references removed from input text to mitigate target leakage.
- Group-aware development and test splits to reduce leakage between closely related characters.

## Methodology

1. **Data collection:** Automated extraction using the MediaWiki API.
2. **Preprocessing:** Text cleaning, deduplication and bounty reference removal.
3. **Baseline modelling:** TF-IDF features and classical regression models.
4. **Semantic representation:** Transformer embeddings using all-MiniLM-L6-v2.
5. **Feature engineering:** 54 structured features capturing combat abilities, leadership, affiliations and political threat.
6. **Model optimisation:** Hyperparameter tuning and nested group-aware cross-validation.
7. **LLM experimentation:** Context-aware character profiling using Qwen2.5-7B-Instruct.
8. **Deployment:** Interactive Streamlit application with precomputed predictions and dynamic wanted posters.

## Results

The final model combines TF-IDF, transformer embeddings, text-length features and structured threat features using Ridge regression.

Performance on the held-out test set of 26 characters:

| Metric | Result |
|---|---:|
| Mean Absolute Error | 340.05M |
| Median Absolute Error | 123.68M |
| RMSE | 594.89M |
| R² | 0.378 |
| MAE improvement over median baseline | 28.77% |

All error values are measured in berries, the fictional currency of One Piece.

## Technologies

Python, pandas, NumPy, scikit-learn, PyTorch, Hugging Face Transformers, NLTK, BeautifulSoup, Streamlit and Pillow.

## Limitations and Future Work

- Limited number of labelled characters and a highly skewed bounty distribution.
- Predictions are influenced by the quantity and quality of available character information.
- Keyword-based features cannot fully capture combat context or narrative complexity.
- Future versions will explore context-aware feat extraction, opponent-relative strength estimation and uncertainty quantification.

## Disclaimer

This is an unofficial, non-commercial fan project developed for educational and portfolio purposes. Predictions are hypothetical and do not represent official bounty values.

Character information and imagery are sourced from the One Piece Wiki and One Piece API. One Piece and its characters belong to their respective rights holders.
