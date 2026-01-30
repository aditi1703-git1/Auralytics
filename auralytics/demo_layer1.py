"""
Layer 1 Demo - Model Training & Data Intelligence
Demonstrates the complete training pipeline with synthetic data
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from layer1.dataset_manager import DatasetManager
from layer1.feature_extractor import FeatureExtractor
from layer1.model_trainer import ModelTrainer
from layer1.model_registry import ModelRegistry
from utils.logging_utils import AuralyticsLogger


def generate_synthetic_dataset(n_samples: int = 1000, n_features: int = 50) -> pd.DataFrame:
    """
    Generate synthetic dataset for demonstration
    
    Args:
        n_samples: Number of samples
        n_features: Number of features
        
    Returns:
        DataFrame with features and labels
    """
    print(f"🔧 Generating synthetic dataset ({n_samples} samples, {n_features} features)...")
    
    np.random.seed(42)
    
    # Generate features
    data = {}
    for i in range(n_features):
        data[f'feature_{i}'] = np.random.randn(n_samples)
    
    # Generate labels (binary classification)
    # Make it somewhat realistic - features influence labels
    feature_sum = sum(data[f'feature_{i}'] for i in range(min(5, n_features)))
    labels = (feature_sum > 0).astype(int)
    
    # Add some noise
    noise_indices = np.random.choice(n_samples, size=int(n_samples * 0.1), replace=False)
    labels[noise_indices] = 1 - labels[noise_indices]
    
    data['label'] = labels
    
    df = pd.DataFrame(data)
    
    print(f"✅ Synthetic dataset generated")
    print(f"   Label distribution: {df['label'].value_counts().to_dict()}")
    
    return df


def demo_layer1():
    """Demonstrate Layer 1 functionality"""
    
    print("=" * 80)
    print("AURALYTICS - LAYER 1 DEMO")
    print("Model Training & Data Intelligence")
    print("=" * 80)
    print()
    
    # Initialize logger
    logger = AuralyticsLogger(name="LAYER1_DEMO", case_id="LAYER1_DEMO")
    
    # ========================================================================
    # STEP 1: Dataset Management
    # ========================================================================
    print("📊 STEP 1: Dataset Management")
    print("-" * 80)
    
    # Generate synthetic dataset
    df = generate_synthetic_dataset(n_samples=1000, n_features=50)
    
    # Save to CSV
    dataset_path = Path("data/demo_dataset.csv")
    dataset_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(dataset_path, index=False)
    print(f"💾 Dataset saved to: {dataset_path}")
    print()
    
    # Initialize DatasetManager
    dataset_manager = DatasetManager(logger=logger)
    
    # Load dataset
    df = dataset_manager.load_dataset(str(dataset_path), validate=True)
    print(f"✅ Dataset loaded: {len(df)} rows, {len(df.columns)} columns")
    
    # Get dataset info
    info = dataset_manager.get_dataset_info()
    print(f"   Memory usage: {info['memory_usage']}")
    print()
    
    # Preprocess
    df = dataset_manager.preprocess_dataset(
        handle_missing='drop',
        remove_duplicates=True,
        normalize=False
    )
    print(f"✅ Preprocessing complete: {len(df)} rows")
    print()
    
    # Split dataset
    splits = dataset_manager.split_dataset(
        test_size=0.2,
        val_size=0.1,
        stratify_column='label'
    )
    
    print(f"✅ Dataset split:")
    print(f"   Training: {len(splits['train'])} samples ({splits['info']['train_ratio']:.1%})")
    print(f"   Validation: {len(splits['val'])} samples ({splits['info']['val_ratio']:.1%})")
    print(f"   Test: {len(splits['test'])} samples ({splits['info']['test_ratio']:.1%})")
    print()
    
    # ========================================================================
    # STEP 2: Prepare Features and Labels
    # ========================================================================
    print("📈 STEP 2: Preparing Features and Labels")
    print("-" * 80)
    
    feature_columns = [col for col in df.columns if col != 'label']
    
    X_train = splits['train'][feature_columns]
    y_train = splits['train']['label']
    X_val = splits['val'][feature_columns]
    y_val = splits['val']['label']
    X_test = splits['test'][feature_columns]
    y_test = splits['test']['label']
    
    print(f"✅ Features: {len(feature_columns)} columns")
    print(f"   Label distribution (train): {y_train.value_counts().to_dict()}")
    print()
    
    # ========================================================================
    # STEP 3: Model Training
    # ========================================================================
    print("🤖 STEP 3: Model Training")
    print("-" * 80)
    
    # Try LightGBM, fallback to Random Forest if not available
    trainer = ModelTrainer(model_type="lightgbm", logger=logger)
    
    print(f"Training {trainer.model_type} model...")
    
    metrics = trainer.train(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val
    )
    
    print(f"✅ Training complete!")
    print(f"   Training time: {metrics['training_time_seconds']:.2f} seconds")
    print(f"   Train accuracy: {metrics['train_accuracy']:.4f}")
    print(f"   Train F1: {metrics['train_f1']:.4f}")
    if 'val_accuracy' in metrics:
        print(f"   Val accuracy: {metrics['val_accuracy']:.4f}")
        print(f"   Val F1: {metrics['val_f1']:.4f}")
    print()
    
    # ========================================================================
    # STEP 4: Model Evaluation
    # ========================================================================
    print("📊 STEP 4: Model Evaluation")
    print("-" * 80)
    
    test_metrics = trainer.evaluate(X_test, y_test)
    
    print(f"✅ Test Results:")
    print(f"   Accuracy: {test_metrics['test_accuracy']:.4f}")
    print(f"   Precision: {test_metrics['test_precision']:.4f}")
    print(f"   Recall: {test_metrics['test_recall']:.4f}")
    print(f"   F1 Score: {test_metrics['test_f1']:.4f}")
    if test_metrics.get('test_roc_auc'):
        print(f"   ROC AUC: {test_metrics['test_roc_auc']:.4f}")
    print()
    
    # Feature importance
    feature_importance = trainer.get_feature_importance(top_n=10)
    if feature_importance:
        print("🔍 Top 10 Important Features:")
        for i, (feature, importance) in enumerate(feature_importance.items(), 1):
            print(f"   {i}. {feature}: {importance:.4f}")
        print()
    
    # ========================================================================
    # STEP 5: Model Registry
    # ========================================================================
    print("💾 STEP 5: Model Registry")
    print("-" * 80)
    
    registry = ModelRegistry(registry_dir="models", logger=logger)
    
    # Combine all metrics
    all_metrics = {**metrics, **test_metrics}
    
    # Register model
    model_metadata = registry.register_model(
        model=trainer.model,
        model_name="demo_detector",
        model_type=trainer.model_type,
        metrics=all_metrics,
        hyperparameters=metrics.get('hyperparameters', {}),
        feature_names=feature_columns,
        description="Demo model for Layer 1 demonstration",
        tags=["demo", "synthetic", "test"]
    )
    
    print(f"✅ Model registered:")
    print(f"   Model ID: {model_metadata['model_id']}")
    print(f"   Version: {model_metadata['version']}")
    print(f"   Path: {model_metadata['model_path']}")
    print(f"   Hash: {model_metadata['model_hash'][:16]}...")
    print()
    
    # Export model card
    model_card_path = Path("models/metadata") / f"{model_metadata['model_id']}_card.json"
    registry.export_model_card(model_metadata['model_id'], str(model_card_path))
    print(f"📄 Model card exported: {model_card_path}")
    print()
    
    # ========================================================================
    # STEP 6: Model Loading and Prediction
    # ========================================================================
    print("🔮 STEP 6: Model Loading and Prediction")
    print("-" * 80)
    
    # Load the model back
    loaded_model, loaded_metadata = registry.get_latest_model("demo_detector")
    print(f"✅ Model loaded: {loaded_metadata['model_id']}")
    print()
    
    # Make predictions on test set
    test_sample = X_test.iloc[:5]
    predictions = loaded_model.predict(test_sample)
    probabilities = loaded_model.predict_proba(test_sample)
    
    print("🎯 Sample Predictions:")
    for i in range(len(test_sample)):
        print(f"   Sample {i+1}: Predicted={predictions[i]}, "
              f"Probability=[{probabilities[i][0]:.3f}, {probabilities[i][1]:.3f}]")
    print()
    
    # ========================================================================
    # STEP 7: Model Comparison
    # ========================================================================
    print("📊 STEP 7: Model Management")
    print("-" * 80)
    
    # List all models
    models = registry.list_models()
    print(f"✅ Total models in registry: {len(models)}")
    for model in models[:3]:  # Show first 3
        print(f"   - {model['model_id']} ({model['status']})")
    print()
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    print("=" * 80)
    print("✅ LAYER 1 DEMO COMPLETE!")
    print("=" * 80)
    print()
    print("📊 Summary:")
    print(f"   Dataset: {len(df)} samples, {len(feature_columns)} features")
    print(f"   Model: {model_metadata['model_id']}")
    print(f"   Test Accuracy: {test_metrics['test_accuracy']:.4f}")
    print(f"   Test F1: {test_metrics['test_f1']:.4f}")
    print()
    print("💡 Next Steps:")
    print("   1. Train on real audio dataset using train_model.py")
    print("   2. Use trained model in Layer 2 (R3 Tampering Detection)")
    print("   3. Compare multiple models using ModelRegistry")
    print()
    print("📁 Generated Files:")
    print(f"   - Dataset: {dataset_path}")
    print(f"   - Model: {model_metadata['model_path']}")
    print(f"   - Model Card: {model_card_path}")
    print()


if __name__ == "__main__":
    try:
        demo_layer1()
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

