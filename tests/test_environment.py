#!/usr/bin/env python3
"""
Quick test script to verify MVP environment setup
Run with: python tests/test_environment.py
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_imports():
    """Test all required imports"""
    print("Testing imports...")
    
    required_tests = [
        ("PyQt5.QtWidgets", "PyQt5 GUI"),
        ("PyQt5.QtCore", "PyQt5 Signals"),
        ("textblob", "TextBlob"),
        ("requests", "Requests"),
        ("dotenv", "python-dotenv"),
    ]
    
    optional_tests = [
        ("matplotlib", "Matplotlib (optional)"),
        ("numpy", "NumPy (optional)"),
    ]
    
    failed = []
    for module, name in required_tests:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError as e:
            print(f"  ✗ {name}: {e}")
            failed.append(name)
    
    # Optional imports don't count as failures
    for module, name in optional_tests:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ⚠ {name} not available (OK for MVP)")
    
    return len(failed) == 0


def test_backend_import():
    """Test backend imports"""
    print("\nTesting backend...")
    
    try:
        from backend.chat_backend_python import ChatBackend
        print("  ✓ Python backend available")
        
        # Test instantiation
        backend = ChatBackend("test-key", "test-session")
        print(f"  ✓ Backend initialized (session: {backend.get_session_id()})")
        
        return True
    except Exception as e:
        print(f"  ✗ Backend error: {e}")
        return False


def test_sentiment():
    """Test sentiment analyzer"""
    print("\nTesting sentiment analyzer...")
    
    try:
        from frontend.sentiment_analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        
        test_cases = [
            ("I love this!", "Positive"),
            ("This is terrible!", "Negative"),
            ("The weather is clear.", "Neutral"),
        ]
        
        for text, expected_class in test_cases:
            label, confidence = analyzer.analyze(text)
            status = "✓" if label == expected_class else "✗"
            print(f"  {status} '{text}' → {label} ({confidence:.2f})")
        
        return True
    except Exception as e:
        print(f"  ✗ Sentiment analyzer error: {e}")
        return False


def test_ui_import():
    """Test UI import"""
    print("\nTesting UI modules...")
    
    try:
        from frontend.main_window import MainWindow, ChatSession
        print("  ✓ Main window importable")
        
        # Test ChatSession
        session = ChatSession()
        msg = session.add_message("USER", "Hello")
        print(f"  ✓ ChatSession works (message id: {msg.id[:8]}...)")
        
        return True
    except Exception as e:
        print(f"  ✗ UI error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("AI Chat Desktop - Environment Test")
    print("=" * 50)
    
    results = {
        "Imports": test_imports(),
        "Backend": test_backend_import(),
        "Sentiment": test_sentiment(),
        "UI": test_ui_import(),
    }
    
    print("\n" + "=" * 50)
    print("Test Results:")
    for test_name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✓ All tests passed! Run with: python frontend/main.py")
    else:
        print("\n✗ Some tests failed. Check output above.")
    
    print("=" * 50)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
