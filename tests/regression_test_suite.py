"""
Regression testing suite for the Python Code Agent.

This module provides regression testing capabilities to ensure that
changes to the agent don't break existing functionality.
"""

import unittest
import json
import os
import hashlib
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

from python_code_agent.agent import PythonCodeAgent
from python_code_agent.models import AgentConfiguration
from tests.test_end_to_end_framework import EndToEndTestFramework, TestResult


@dataclass
class RegressionBaseline:
    """Represents a regression testing baseline."""
    version: str
    timestamp: str
    test_results: List[Dict[str, Any]]
    performance_metrics: Dict[str, float]
    quality_metrics: Dict[str, float]
    configuration: Dict[str, Any]


@dataclass
class RegressionComparison:
    """Represents a comparison between baseline and current results."""
    baseline_version: str
    current_timestamp: str
    overall_regression: bool
    performance_regression: bool
    quality_regression: bool
    new_failures: List[str]
    fixed_tests: List[str]
    performance_changes: Dict[str, float]
    quality_changes: Dict[str, float]
    detailed_comparison: List[Dict[str, Any]]


class RegressionTestSuite:
    """Comprehensive regression testing suite."""
    
    def __init__(self, baseline_dir: str = "regression_baselines"):
        self.baseline_dir = Path(baseline_dir)
        self.baseline_dir.mkdir(exist_ok=True)
        self.framework = EndToEndTestFramework()
        
        # Regression thresholds
        self.performance_regression_threshold = 0.2  # 20% slower is regression
        self.quality_regression_threshold = 0.1     # 10% quality drop is regression
        self.success_rate_regression_threshold = 0.05  # 5% success rate drop is regression
    
    def create_baseline(self, version: str, config: Optional[AgentConfiguration] = None) -> str:
        """Create a new regression baseline."""
        print(f"Creating regression baseline for version: {version}")
        
        # Setup and run comprehensive tests
        self.framework.setup_agent(config)
        results = self.framework.run_all_scenarios()
        benchmarks = self.framework.run_performance_benchmarks()
        report = self.framework.generate_report()
        
        # Extract key metrics
        performance_metrics = {
            'avg_execution_time_ms': report['summary']['avg_execution_time_ms'],
            'success_rate': report['summary']['success_rate']
        }
        
        # Add benchmark metrics
        for scenario_name, benchmark in benchmarks.items():
            if 'performance' in benchmark:
                perf = benchmark['performance']
                performance_metrics[f"{scenario_name}_avg_time"] = perf.get('avg_time_ms', 0)
                performance_metrics[f"{scenario_name}_success_rate"] = perf.get('success_rate', 0)
        
        # Create baseline
        baseline = RegressionBaseline(
            version=version,
            timestamp=datetime.now().isoformat(),
            test_results=[asdict(result) for result in results],
            performance_metrics=performance_metrics,
            quality_metrics=report.get('quality_metrics', {}),
            configuration=config.__dict__ if config else {}
        )
        
        # Save baseline
        baseline_file = self.baseline_dir / f"baseline_{version}_{int(time.time())}.json"
        with open(baseline_file, 'w') as f:
            json.dump(asdict(baseline), f, indent=2, default=str)
        
        print(f"Baseline saved to: {baseline_file}")
        return str(baseline_file)
    
    def load_baseline(self, baseline_file: str) -> RegressionBaseline:
        """Load a regression baseline from file."""
        with open(baseline_file, 'r') as f:
            data = json.load(f)
        
        return RegressionBaseline(**data)
    
    def get_latest_baseline(self) -> Optional[str]:
        """Get the path to the most recent baseline file."""
        baseline_files = list(self.baseline_dir.glob("baseline_*.json"))
        if not baseline_files:
            return None
        
        # Sort by modification time
        latest_file = max(baseline_files, key=lambda f: f.stat().st_mtime)
        return str(latest_file)
    
    def run_regression_test(self, baseline_file: Optional[str] = None, 
                          config: Optional[AgentConfiguration] = None) -> RegressionComparison:
        """Run regression test against baseline."""
        if baseline_file is None:
            baseline_file = self.get_latest_baseline()
            if baseline_file is None:
                raise ValueError("No baseline found. Create a baseline first.")
        
        print(f"Running regression test against baseline: {baseline_file}")
        
        # Load baseline
        baseline = self.load_baseline(baseline_file)
        
        # Run current tests
        self.framework.setup_agent(config)
        current_results = self.framework.run_all_scenarios()
        current_benchmarks = self.framework.run_performance_benchmarks()
        current_report = self.framework.generate_report()
        
        # Compare results
        comparison = self._compare_results(baseline, current_results, current_benchmarks, current_report)
        
        return comparison
    
    def _compare_results(self, baseline: RegressionBaseline, current_results: List[TestResult],
                        current_benchmarks: Dict[str, Any], current_report: Dict[str, Any]) -> RegressionComparison:
        """Compare current results with baseline."""
        
        # Create lookup for baseline results
        baseline_lookup = {result['scenario_name']: result for result in baseline.test_results}
        
        # Analyze test results
        new_failures = []
        fixed_tests = []
        detailed_comparison = []
        
        for current_result in current_results:
            scenario_name = current_result.scenario_name
            baseline_result = baseline_lookup.get(scenario_name)
            
            if baseline_result:
                baseline_success = baseline_result['success']
                current_success = current_result.success
                
                comparison_detail = {
                    'scenario': scenario_name,
                    'baseline_success': baseline_success,
                    'current_success': current_success,
                    'baseline_time_ms': baseline_result.get('execution_time_ms', 0),
                    'current_time_ms': current_result.execution_time_ms,
                    'time_change_percent': 0,
                    'regression': False
                }
                
                # Calculate time change
                if baseline_result.get('execution_time_ms', 0) > 0:
                    time_change = (current_result.execution_time_ms - baseline_result['execution_time_ms']) / baseline_result['execution_time_ms']
                    comparison_detail['time_change_percent'] = time_change * 100
                
                # Check for regressions
                if baseline_success and not current_success:
                    new_failures.append(scenario_name)
                    comparison_detail['regression'] = True
                elif not baseline_success and current_success:
                    fixed_tests.append(scenario_name)
                
                detailed_comparison.append(comparison_detail)
            else:
                # New test scenario
                detailed_comparison.append({
                    'scenario': scenario_name,
                    'baseline_success': None,
                    'current_success': current_result.success,
                    'baseline_time_ms': None,
                    'current_time_ms': current_result.execution_time_ms,
                    'time_change_percent': None,
                    'regression': False,
                    'new_test': True
                })
        
        # Compare performance metrics
        performance_changes = {}
        performance_regression = False
        
        current_performance = {
            'avg_execution_time_ms': current_report['summary']['avg_execution_time_ms'],
            'success_rate': current_report['summary']['success_rate']
        }
        
        # Add benchmark metrics
        for scenario_name, benchmark in current_benchmarks.items():
            if 'performance' in benchmark:
                perf = benchmark['performance']
                current_performance[f"{scenario_name}_avg_time"] = perf.get('avg_time_ms', 0)
                current_performance[f"{scenario_name}_success_rate"] = perf.get('success_rate', 0)
        
        for metric_name, current_value in current_performance.items():
            baseline_value = baseline.performance_metrics.get(metric_name, 0)
            if baseline_value > 0:
                change = (current_value - baseline_value) / baseline_value
                performance_changes[metric_name] = change
                
                # Check for performance regression
                if metric_name.endswith('_time') or metric_name == 'avg_execution_time_ms':
                    if change > self.performance_regression_threshold:
                        performance_regression = True
                elif metric_name.endswith('_rate') or metric_name == 'success_rate':
                    if change < -self.success_rate_regression_threshold:
                        performance_regression = True
        
        # Compare quality metrics
        quality_changes = {}
        quality_regression = False
        
        current_quality = current_report.get('quality_metrics', {})
        for metric_name, current_value in current_quality.items():
            baseline_value = baseline.quality_metrics.get(metric_name, 0)
            if baseline_value > 0:
                change = (current_value - baseline_value) / baseline_value
                quality_changes[metric_name] = change
                
                # Check for quality regression
                if change < -self.quality_regression_threshold:
                    quality_regression = True
        
        # Overall regression assessment
        overall_regression = (
            len(new_failures) > 0 or 
            performance_regression or 
            quality_regression
        )
        
        return RegressionComparison(
            baseline_version=baseline.version,
            current_timestamp=datetime.now().isoformat(),
            overall_regression=overall_regression,
            performance_regression=performance_regression,
            quality_regression=quality_regression,
            new_failures=new_failures,
            fixed_tests=fixed_tests,
            performance_changes=performance_changes,
            quality_changes=quality_changes,
            detailed_comparison=detailed_comparison
        )
    
    def save_regression_report(self, comparison: RegressionComparison, filepath: str) -> None:
        """Save regression comparison report to file."""
        with open(filepath, 'w') as f:
            json.dump(asdict(comparison), f, indent=2, default=str)
        
        print(f"Regression report saved to: {filepath}")
    
    def print_regression_summary(self, comparison: RegressionComparison) -> None:
        """Print a summary of regression test results."""
        print("\n" + "=" * 60)
        print("REGRESSION TEST SUMMARY")
        print("=" * 60)
        print(f"Baseline Version: {comparison.baseline_version}")
        print(f"Test Timestamp: {comparison.current_timestamp}")
        print(f"Overall Regression: {'YES' if comparison.overall_regression else 'NO'}")
        print(f"Performance Regression: {'YES' if comparison.performance_regression else 'NO'}")
        print(f"Quality Regression: {'YES' if comparison.quality_regression else 'NO'}")
        
        if comparison.new_failures:
            print(f"\nNew Failures ({len(comparison.new_failures)}):")
            for failure in comparison.new_failures:
                print(f"  - {failure}")
        
        if comparison.fixed_tests:
            print(f"\nFixed Tests ({len(comparison.fixed_tests)}):")
            for fixed in comparison.fixed_tests:
                print(f"  - {fixed}")
        
        if comparison.performance_changes:
            print(f"\nPerformance Changes:")
            for metric, change in comparison.performance_changes.items():
                direction = "↑" if change > 0 else "↓"
                print(f"  {metric}: {direction} {abs(change)*100:.1f}%")
        
        if comparison.quality_changes:
            print(f"\nQuality Changes:")
            for metric, change in comparison.quality_changes.items():
                direction = "↑" if change > 0 else "↓"
                print(f"  {metric}: {direction} {abs(change)*100:.1f}%")
        
        print("=" * 60)
    
    def cleanup_old_baselines(self, keep_count: int = 5) -> None:
        """Clean up old baseline files, keeping only the most recent ones."""
        baseline_files = list(self.baseline_dir.glob("baseline_*.json"))
        
        if len(baseline_files) <= keep_count:
            return
        
        # Sort by modification time (newest first)
        baseline_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        
        # Remove old files
        for old_file in baseline_files[keep_count:]:
            old_file.unlink()
            print(f"Removed old baseline: {old_file}")


class TestRegressionSuite(unittest.TestCase):
    """Unit tests for the regression testing suite."""
    
    def setUp(self):
        """Set up test fixtures."""
        import tempfile
        self.temp_dir = tempfile.mkdtemp()
        self.regression_suite = RegressionTestSuite(baseline_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_baseline_creation_and_loading(self):
        """Test baseline creation and loading."""
        # Create a mock baseline
        baseline = RegressionBaseline(
            version="test_v1.0",
            timestamp=datetime.now().isoformat(),
            test_results=[],
            performance_metrics={"avg_time": 100.0},
            quality_metrics={"syntax_valid": 1.0},
            configuration={}
        )
        
        # Save baseline
        baseline_file = os.path.join(self.temp_dir, "test_baseline.json")
        with open(baseline_file, 'w') as f:
            json.dump(asdict(baseline), f, indent=2, default=str)
        
        # Load baseline
        loaded_baseline = self.regression_suite.load_baseline(baseline_file)
        
        self.assertEqual(loaded_baseline.version, "test_v1.0")
        self.assertEqual(loaded_baseline.performance_metrics["avg_time"], 100.0)
        self.assertEqual(loaded_baseline.quality_metrics["syntax_valid"], 1.0)
    
    def test_baseline_file_discovery(self):
        """Test finding the latest baseline file."""
        # Initially no baselines
        latest = self.regression_suite.get_latest_baseline()
        self.assertIsNone(latest)
        
        # Create a baseline file
        baseline_file = os.path.join(self.temp_dir, "baseline_v1.0_123456.json")
        with open(baseline_file, 'w') as f:
            json.dump({"version": "v1.0"}, f)
        
        # Should find the baseline
        latest = self.regression_suite.get_latest_baseline()
        self.assertIsNotNone(latest)
        self.assertTrue(latest.endswith("baseline_v1.0_123456.json"))
    
    def test_cleanup_old_baselines(self):
        """Test cleanup of old baseline files."""
        # Create multiple baseline files
        for i in range(10):
            baseline_file = os.path.join(self.temp_dir, f"baseline_v{i}_123456.json")
            with open(baseline_file, 'w') as f:
                json.dump({"version": f"v{i}"}, f)
        
        # Verify all files exist
        baseline_files = list(Path(self.temp_dir).glob("baseline_*.json"))
        self.assertEqual(len(baseline_files), 10)
        
        # Cleanup, keeping only 3
        self.regression_suite.cleanup_old_baselines(keep_count=3)
        
        # Verify only 3 files remain
        remaining_files = list(Path(self.temp_dir).glob("baseline_*.json"))
        self.assertEqual(len(remaining_files), 3)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Regression Testing Suite')
    parser.add_argument('--create-baseline', type=str, help='Create a new baseline with version')
    parser.add_argument('--run-regression', action='store_true', help='Run regression test')
    parser.add_argument('--baseline-file', type=str, help='Specific baseline file to use')
    parser.add_argument('--cleanup', action='store_true', help='Cleanup old baselines')
    parser.add_argument('--unit-tests', action='store_true', help='Run unit tests')
    
    args = parser.parse_args()
    
    if args.unit_tests:
        # Run unit tests
        unittest.main(argv=[''], exit=False, verbosity=2)
    else:
        # Run regression testing operations
        suite = RegressionTestSuite()
        
        if args.create_baseline:
            print(f"Creating baseline for version: {args.create_baseline}")
            baseline_file = suite.create_baseline(args.create_baseline)
            print(f"Baseline created: {baseline_file}")
        
        elif args.run_regression:
            print("Running regression test...")
            try:
                comparison = suite.run_regression_test(args.baseline_file)
                suite.print_regression_summary(comparison)
                
                # Save detailed report
                report_file = f"regression_report_{int(time.time())}.json"
                suite.save_regression_report(comparison, report_file)
                
                # Exit with error code if regression detected
                if comparison.overall_regression:
                    print("\n⚠️  REGRESSION DETECTED!")
                    exit(1)
                else:
                    print("\n✅ No regression detected.")
                    exit(0)
                    
            except Exception as e:
                print(f"Regression test failed: {e}")
                exit(1)
        
        elif args.cleanup:
            print("Cleaning up old baselines...")
            suite.cleanup_old_baselines()
            print("Cleanup completed.")
        
        else:
            parser.print_help()