import argparse
from src.data_loader import load_train_data, add_rul_column
from src.health_index import build_features
from src.anomaly_detector import detect_anomalies, get_alert_summary
from src.rul_estimator import estimate_rul
from src.report_generator import generate_report


def main():
    parser = argparse.ArgumentParser(
        description='Predictive Maintenance Alert System — '
                    'Analyze turbofan engine sensor data'
    )
    parser.add_argument('--engine', type=int, default=1,
                        help='Engine ID to analyze (1-100)')
    parser.add_argument('--data', type=str, default='data/train_FD001.txt',
                        help='Path to training data file')
    parser.add_argument('--output', type=str, default=None,
                        help='Output HTML report path')
    
    args = parser.parse_args()
    
    if args.output is None:
        args.output = f'reports/engine_{args.engine}_report.html'
    
    print(f"\nAnalyzing Engine {args.engine}...")
    print("=" * 50)
    
    # Pipeline
    print("\n[1/4] Loading data...")
    df = load_train_data(args.data)
    df = add_rul_column(df)
    
    print("[2/4] Engineering features...")
    df = build_features(df)
    
    print("[3/4] Detecting anomalies...")
    df = detect_anomalies(df)
    get_alert_summary(df)
    
    print("[4/4] Estimating RUL...")
    rul_result = estimate_rul(df, args.engine)
    print(f"  Estimated RUL: {rul_result['estimated_rul']} cycles")
    print(f"  Current Health: {rul_result['current_health']}")
    
    # Generate report
    generate_report(df, args.engine, rul_result, args.output)
    print(f"\nDone! Open {args.output} in your browser.")


if __name__ == '__main__':
    main()