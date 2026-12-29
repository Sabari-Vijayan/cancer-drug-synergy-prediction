"""Local Streamlit interface for the UniSyn practice model."""

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


REPO_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = REPO_ROOT / "artifacts" / "uni_syn_practice_model.joblib"

st.set_page_config(page_title="UniSyn practice predictor", page_icon="🧪")
st.title("Drug synergy practice predictor")
st.write(
    "Choose two drugs and a cancer cell line to estimate the "
    "`synergy_zip` score with the saved practice model."
)
st.warning(
    "Practice/demo only. This model uses a small random sample and a random "
    "row split. It is not for clinical use or final research conclusions."
)


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


if not MODEL_PATH.is_file():
    st.error(f"Model file not found: {MODEL_PATH}")
    st.info(
        "First train the practice model with scripts/train_practice_model.py."
    )
    st.stop()

try:
    model = load_model()
except Exception as error:
    st.error(f"Could not load the model: {error}")
    st.info(
        "Use compatible scikit-learn and XGBoost versions. Joblib models "
        "should be loaded in the same package versions used to save them."
    )
    st.stop()

# Offer only values recorded by this fitted OneHotEncoder.
encoder = model.named_steps["columntransformer"].named_transformers_["names"]
drug_options = sorted(set(encoder.categories_[0]) & set(encoder.categories_[1]))
cell_options = sorted(encoder.categories_[2])

if not drug_options or not cell_options:
    st.error("Could not read trained drug/cell-line options from the model.")
    st.stop()

with st.form("prediction_form"):
    first_col, second_col = st.columns(2)
    with first_col:
        drug_a = st.selectbox("Drug A", drug_options, index=0)
    with second_col:
        drug_b = st.selectbox(
            "Drug B",
            drug_options,
            index=min(1, len(drug_options) - 1),
        )
    cell_line = st.selectbox("Cancer cell line", cell_options)
    submitted = st.form_submit_button("Predict synergy")

if submitted:
    if drug_a == drug_b:
        st.error("Choose two different drugs.")
    else:
        drug_1, drug_2 = sorted([drug_a, drug_b])
        model_input = pd.DataFrame(
            [{
                "drug_1": drug_1,
                "drug_2": drug_2,
                "cell_line_name": cell_line,
            }]
        )
        score = float(model.predict(model_input)[0])
        st.metric("Estimated synergy_zip score", f"{score:.3f}")
        st.caption(
            "This is a model estimate for practice. A score alone does not "
            "establish biological or clinical benefit."
        )
        with st.expander("Show model input"):
            st.dataframe(model_input, hide_index=True, use_container_width=True)
