import joblib

STAGE_MODEL_PATH = "eda/models/stage_model.pkl"
STAGE_VEC_PATH   = "eda/models/stage_vectorizer.pkl"

GEN_MODEL_PATH   = "eda/models/genuineness_model.pkl"
GEN_VEC_PATH     = "eda/models/genuineness_vectorizer.pkl"

INTENT_MODEL_PATH = "eda/models/intent_model.pkl"
INTENT_VEC_PATH   = "eda/models/intent_vectorizer.pkl"


class MLPipeline:
    def __init__(self):
        self.stage_model = joblib.load(STAGE_MODEL_PATH)
        self.stage_vec   = joblib.load(STAGE_VEC_PATH)

        self.genuine_model = joblib.load(GEN_MODEL_PATH)
        self.genuine_vec   = joblib.load(GEN_VEC_PATH)

        self.intent_model = joblib.load(INTENT_MODEL_PATH)
        self.intent_vec   = joblib.load(INTENT_VEC_PATH)


ml_pipeline = MLPipeline()
