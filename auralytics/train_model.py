"""
Model Training Pipeline - Layer 1
Complete pipeline for training deepfake detection models
"""

import sys
from pathlib import Path
import argparse
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from layer1.dataset_manager import DatasetManager
from layer1.feature_extractor import FeatureExtractor
from layer1.model_trainer import ModelTrainer
from layer1.model_registry import ModelRegistry
from utils.logging_utils import AuralyticsLogger


def train_pipeline(
    dataset_path: str,
    model_name: str = "auralytics_detector",
    model_type: str = "lightgbm",
    test_size: float = 0.2,
    val_size: float = 0.1,
    label_column: str = "label",
    output_dir: str = "models"
):
    """
    Complete training pipeline
    
    Args:
        dataset_path: Path to dataset CSV
        model_name: Name for the trained model
        model_type: Type of model to train
        test_size: Test set proportion
        val_size: Validation set proportion
        label_column: Name of label column in dataset
        output_dir: Directory to save models
    """
    print("=" * 80)
    print("AURALYTICS - LAYER 1: MODEL TRAINING PIPELINE")
    print("=" * 80)
    print()
    
    # Initialize logger
    logger = AuralyticsLogger(case_id=f"TRAINING_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    
    # Step 1: Dataset Management
    print("📊 Step 1: Loading and preprocessing dataset...")
    dataset_manager = DatasetManager(logger=logger)
    
    try:
        df = dataset_manager.load_dataset(dataset_path, validate=True)
        print(f"✅ Dataset loaded: {len(df)} rows, {len(df.columns)} columns")
    except FileNotFoundError:
        print(f"❌ Dataset not found: {dataset_path}")
        print("💡 Please provide a valid dataset path")
        return None
    
    # Display dataset info
    info = dataset_manager.get_dataset_info()
    print(f"   Columns: {', '.join(info['columns'][:10])}{'...' if len(info['columns']) > 10 else ''}")
    print(f"   Memory usage: {info['memory_usage']}")
    print()
    
    # Preprocess dataset
    print("🔧 Preprocessing dataset...")
    df = dataset_manager.preprocess_dataset(
        handle_missing='drop',
        remove_duplicates=True,
        normalize=False
    )
    print(f"✅ Preprocessing complete: {len(df)} rows remaining")
    print()
    
    # Check for label column
    if label_column not in df.columns:
        print(f"⚠️  Warning: Label column '{label_column}' not found in dataset")
        print(f"   Available columns: {', '.join(df.columns)}")
        print("   Attempting to find label column...")
        
        # Try to find label column
        possible_labels = ['label', 'target', 'class', 'y']
        for col in possible_labels:
            if col in df.columns:
                label_column = col
                print(f"   Found label column: {label_column}")
                break
        else:
            print("❌ Could not find label column. Please specify with --label-column")
            return None
    
    # Split dataset
    print("✂️  Splitting dataset...")
    splits = dataset_manager.split_dataset(
        test_size=test_size,
        val_size=val_size,
        stratify_column=label_column
    )
    
    train_df = splits['train']
    val_df = splits['val']
    test_df = splits['test']
    
    print(f"✅ Dataset split:")
    print(f"   Training: {len(train_df)} samples ({splits['info']['train_ratio']:.1%})")
    print(f"   Validation: {len(val_df)} samples ({splits['info']['val_ratio']:.1%})")
    print(f"   Test: {len(test_df)} samples ({splits['info']['test_ratio']:.1%})")
    print()
    
    # Prepare features and labels
    feature_columns = [col for col in df.columns if col != label_column]
    
    X_train = train_df[feature_columns]
    y_train = train_df[label_column]
    X_val = val_df[feature_columns]
    y_val = val_df[label_column]
    X_test = test_df[feature_columns]
    y_test = test_df[label_column]
    
    print(f"📈 Features: {len(feature_columns)} columns")
    print(f"   Label distribution (train): {y_train.value_counts().to_dict()}")
    print()
    
    # Step 2: Model Training
    print(f"🤖 Step 2: Training {model_type} model...")
    trainer = ModelTrainer(model_type=model_type, logger=logger)
    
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
    
    # Step 3: Model Evaluation
    print("📊 Step 3: Evaluating on test set...")
    test_metrics = trainer.evaluate(X_test, y_test)
    
    print(f"✅ Test Results:")
    print(f"   Accuracy: {test_metrics['test_accuracy']:.4f}")
    print(f"   Precision: {test_metrics['test_precision']:.4f}")
    print(f"   Recall: {test_metrics['test_recall']:.4f}")
    print(f"   F1 Score: {test_metrics['test_f1']:.4f}")
    if test_metrics.get('test_roc_auc'):
        print(f"   ROC AUC: {test_metrics['test_roc_auc']:.4f}")
    print()
    
    # Combine all metrics
    all_metrics = {**metrics, **test_metrics}
    
    # Feature importance
    feature_importance = trainer.get_feature_importance(top_n=10)
    if feature_importance:
        print("🔍 Top 10 Important Features:")
        for i, (feature, importance) in enumerate(feature_importance.items(), 1):
            print(f"   {i}. {feature}: {importance:.4f}")
        print()
    
    # Step 4: Model Registry
    print("💾 Step 4: Registering model...")
    registry = ModelRegistry(registry_dir=output_dir, logger=logger)
    
    model_metadata = registry.register_model(
        model=trainer.model,
        model_name=model_name,
        model_type=model_type,
        metrics=all_metrics,
        hyperparameters=metrics.get('hyperparameters', {}),
        feature_names=feature_columns,
        description=f"Deepfake detection model trained on {len(train_df)} samples",
        tags=["deepfake", "tampering", "forensic", "audio"]
    )
    
    print(f"✅ Model registered:")
    print(f"   Model ID: {model_metadata['model_id']}")
    print(f"   Version: {model_metadata['version']}")
    print(f"   Path: {model_metadata['model_path']}")
    print()
    
    # Export model card
    model_card_path = Path(output_dir) / "metadata" / f"{model_metadata['model_id']}_card.json"
    registry.export_model_card(model_metadata['model_id'], str(model_card_path))
    print(f"📄 Model card exported: {model_card_path}")
    print()
    
    # Save audit trail
    audit_path = Path(output_dir) / "metadata" / f"{model_metadata['model_id']}_audit.json"
    logger.save_audit_trail(str(audit_path))
    print(f"📋 Audit trail saved: {audit_path}")
    print()
    
    print("=" * 80)
    print("✅ TRAINING PIPELINE COMPLETE!")
    print("=" * 80)
    print()
    print(f"📊 Summary:")
    print(f"   Model: {model_metadata['model_id']}")
    print(f"   Test Accuracy: {test_metrics['test_accuracy']:.4f}")
    print(f"   Test F1: {test_metrics['test_f1']:.4f}")
    print(f"   Features: {len(feature_columns)}")
    print()
    print(f"💡 To use this model in Layer 2 (Forensic Workflow):")
    print(f"   Update config.py with model_path: '{model_metadata['model_path']}'")
    print()
    
    return model_metadata


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Auralytics Layer 1 - Model Training Pipeline")
    
    parser.add_argument("--dataset", type=str, required=True,
                       help="Path to dataset CSV file")
    parser.add_argument("--model-name", type=str, default="auralytics_detector",
                       help="Name for the trained model")
    parser.add_argument("--model-type", type=str, default="lightgbm",
                       choices=["lightgbm", "xgboost", "random_forest", "logistic"],
                       help="Type of model to train")
    parser.add_argument("--test-size", type=float, default=0.2,
                       help="Test set proportion (0.0-1.0)")
    parser.add_argument("--val-size", type=float, default=0.1,
                       help="Validation set proportion (0.0-1.0)")
    parser.add_argument("--label-column", type=str, default="label",
                       help="Name of label column in dataset")
    parser.add_argument("--output-dir", type=str, default="models",
                       help="Directory to save models")
    
    args = parser.parse_args()
    
    try:
        train_pipeline(
            dataset_path=args.dataset,
            model_name=args.model_name,
            model_type=args.model_type,
            test_size=args.test_size,
            val_size=args.val_size,
            label_column=args.label_column,
            output_dir=args.output_dir
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

