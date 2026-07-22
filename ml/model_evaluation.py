import pandas as pd
import numpy as np
import pickle
from sklearn.metrics import roc_curve, auc, precision_recall_curve
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def evaluate_model(model_path, scaler_path, features_path, X_test, y_test):
    """Evaluate the trained model"""
    
    # Load model
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)
    
    # Predict
    X_test_scaled = scaler.transform(X_test)
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    # ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
    roc_auc = auc(fpr, tpr)
    
    plt.figure(figsize=(10, 6))
    plt.plot(fpr, tpr, label=f'ROC Curve (AUC = {roc_auc:.3f})')
    plt.plot([0, 1], [0, 1], 'k--', label='Random')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve - Churn Prediction')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('/app/models/roc_curve.png')
    logger.info("ROC curve saved to /app/models/roc_curve.png")
    
    # Precision-Recall Curve
    precision, recall, _ = precision_recall_curve(y_test, y_pred_proba)
    
    plt.figure(figsize=(10, 6))
    plt.plot(recall, precision, label='Precision-Recall Curve')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Precision-Recall Curve - Churn Prediction')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('/app/models/precision_recall_curve.png')
    logger.info("Precision-Recall curve saved to /app/models/precision_recall_curve.png")
    
    # Confusion Matrix
    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_test, y_pred)
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
    plt.title('Confusion Matrix - Churn Prediction')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.savefig('/app/models/confusion_matrix.png')
    logger.info("Confusion matrix saved to /app/models/confusion_matrix.png")
    
    return {
        'roc_auc': roc_auc,
        'fpr': fpr.tolist(),
        'tpr': tpr.tolist()
    }
