from api.deps import load_models, get_vectorizer
from api.predict import predict_issue
import api.predict as predict_mod

# Patch predict_duplicates to avoid index not built error
original = predict_mod.predict_duplicates
predict_mod.predict_duplicates = lambda **kwargs: []

models = load_models('models/v20261216')
# Extract the inner models dict (like the API does via model_state["models"])
inner_models = models['models']
vectorizer = get_vectorizer(models)

result = predict_issue(
    title='Application crashes after login',
    body='When I enter my credentials, the application closes unexpectedly.',
    repo='rust-lang/rust',
    vectorizer=vectorizer,
    models=inner_models,
    top_k=3
)
print('RESULT:', result)
print('KEYS:', list(result.keys()) if result else 'None')

# Restore
predict_mod.predict_duplicates = original