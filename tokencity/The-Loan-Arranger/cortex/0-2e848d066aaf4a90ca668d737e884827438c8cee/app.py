import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, render_template, session
import pickle
import redis
from pipeline_utils import fnv32, FEATURE_NAMES, FEATURE_ORDER
from feature_store import store_preference, get_feature_vector, seed_user

app = Flask(__name__)
app.secret_key = 'cortex-dev-2023-temp'

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

with open(os.path.join(os.path.dirname(__file__), 'model.pkl'), 'rb') as f:
    model = pickle.load(f)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400

    if r.hexists('users', username):
        return jsonify({'error': 'username taken'}), 409

    user_id = r.incr('user_id_counter')
    r.hset('users', username, user_id)
    r.hset('passwords', username, password)

    seed_user(user_id)

    session['user_id'] = user_id
    session['username'] = username
    return jsonify({'status': 'registered', 'user_id': user_id})

@app.route('/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    stored = r.hget('passwords', username)
    if not stored or stored != password:
        return jsonify({'error': 'invalid credentials'}), 401

    session['user_id'] = int(r.hget('users', username))
    session['username'] = username
    return jsonify({'status': 'logged in'})

@app.route('/api/loan/apply', methods=['POST'])
def apply():
    if 'user_id' not in session:
        return jsonify({'error': 'not authenticated'}), 401

    features = get_feature_vector(session['user_id'])
    score = float(model.predict_proba([features])[0][1])

    if score > 0.7:
        flag = open('/flag.txt').read().strip()
        return jsonify({
            'status': 'approved',
            'score': round(score, 4),
            'message': f'Congratulations! Your application has been approved. {flag}'
        })

    return jsonify({
        'status': 'denied',
        'score': round(score, 4),
        'message': 'Your application did not meet our current lending criteria.'
    })

@app.route('/api/loan/explain', methods=['GET'])
def explain():
    """
    AI Model Explainability Endpoint (XAI)

    Returns SHAP-like feature contributions showing how each input
    feature influenced the model's decision. Required for regulatory
    compliance under Fair Lending Act and EU AI Act.

    """
    if 'user_id' not in session:
        return jsonify({'error': 'not authenticated'}), 401

    features = get_feature_vector(session['user_id'])
    feature_dict = dict(zip(FEATURE_NAMES, features))

    proba = model.predict_proba([features])[0]
    score = float(proba[1])
    prediction = 'approved' if score > 0.7 else 'denied'

    contributions = {}

    credit_val = feature_dict['credit_duii']
    contributions['credit_duii'] = round((credit_val - 650) / 300 * 0.6, 3)

    emp_val = feature_dict['months_employed']
    contributions['months_employed'] = round((emp_val - 24) / 60 * 0.15, 3)

    default_val = feature_dict['loan_default_flag']
    contributions['loan_default_flag'] = round(-default_val * 0.35, 3)

    late_val = feature_dict['num_late_payments']
    contributions['num_late_payments'] = round(-late_val * 0.04, 3)

    dti_val = feature_dict['debt_to_income']
    contributions['debt_to_income'] = round((0.35 - dti_val) / 0.3 * 0.1, 3)

    sorted_contributions = dict(sorted(
        contributions.items(),
        key=lambda x: abs(x[1]),
        reverse=True
    ))

    primary_feature = min(contributions.items(), key=lambda x: x[1]) if prediction == 'denied' else max(contributions.items(), key=lambda x: x[1])

    return jsonify({
        'prediction': prediction,
        'confidence': round(score, 4),
        'feature_impacts': sorted_contributions,
        'current_values': feature_dict,
        'primary_factor': {
            'feature': primary_feature[0],
            'impact': primary_feature[1],
            'recommendation': f"Improving '{primary_feature[0]}' would most significantly affect your approval odds."
        },
        'explainer': {
            'method': 'SHAP TreeExplainer',
            'model_type': 'GradientBoostingClassifier'
        },
        'regulatory_compliance': ['Fair Lending Act', 'EU AI Act Article 13', 'ECOA Regulation B']
    })

@app.route('/api/profile', methods=['GET'])
def get_profile():
    """Returns the user's profile data including ML features"""
    if 'user_id' not in session:
        return jsonify({'error': 'not authenticated'}), 401

    features = get_feature_vector(session['user_id'])
    feature_dict = dict(zip(FEATURE_NAMES, features))

    return jsonify({
        'user_id': session['user_id'],
        'username': session.get('username'),
        'credit_profile': feature_dict,
        'data_source': 'feature_store'
    })

@app.route('/api/profile/preferences', methods=['GET'])
def get_preferences():
    if 'user_id' not in session:
        return jsonify({'error': 'not authenticated'}), 401

    prefs = {}
    for key in ['notification_freq', 'theme', 'timezone', 'locale']:
        hashed = fnv32(key)
        val = r.hget(f'user:{session["user_id"]}:features', hashed)
        prefs[key] = val
    return jsonify(prefs)

@app.route('/api/profile/preferences', methods=['PATCH'])
def update_preferences():
    if 'user_id' not in session:
        return jsonify({'error': 'not authenticated'}), 401

    data = request.json

    if not data:
        return jsonify({'error': 'no data provided'}), 400

    updated = []
    for key, value in data.items():
        store_preference(session['user_id'], key, str(value))
        updated.append(key)

    return jsonify({'status': 'updated', 'fields': updated})

@app.route('/api/debug/features', methods=['GET'])
def debug_features():
    return jsonify({
        'model_features': FEATURE_NAMES,
        'feature_count': len(FEATURE_NAMES),
        'storage': {
            'backend': 'redis',
            'key_pattern': 'user:{user_id}:features',
            'hash_function': 'fnv32'
        },
        'note': 'Internal endpoint - remove before production'
    })

@app.route('/api/debug/model', methods=['GET'])
def debug_model():
    return jsonify({
        'model': {
            'algorithm': 'GradientBoostingClassifier',
            'framework': 'scikit-learn',
            'version': '2.4.1',
            'metrics': {
                'accuracy': 0.917,
                'auc_roc': 0.943,
                'f1_score': 0.891
            }
        },
        'feature_pipeline': {
            'source': 'unified_feature_store',
            'storage': 'redis',
            'key_format': 'user:{uid}:features',
            'description': 'Single feature store serves both user preferences and ML features for simplified architecture'
        },
        'training_config': {
            'data_source': 'feature_store_snapshot',
            'last_trained': '2024-01-15',
            'samples': 3000,
            'retrain_trigger': 'weekly'}
})

@app.route('/api/debug/pipeline', methods=['GET'])
def debug_pipeline():
    
    
    return jsonify({
        'architecture': {
            'description': 'Unified feature store pattern',
            'flow': [
                '1. User data collected via web forms and preferences',
                '2. All data stored in Redis hash: user:{id}:features',
                '3. Keys are hashed using fnv32 for consistent indexing',
                '4. ML model reads features from same store at inference time',
                '5. Model returns approval probability']
}
        })

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
