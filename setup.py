"""
Setup script for the Text Chunking Tool.
"""

import os
import sys
import subprocess


def install_requirements():
    """Install required packages."""
    print("Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    directories = ["output", "logs", "temp"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"📁 Directory already exists: {directory}")


def run_tests():
    """Run basic tests."""
    print("Running tests...")
    try:
        subprocess.check_call([sys.executable, "-m", "pytest", "tests/", "-v"])
        print("✅ All tests passed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Some tests failed: {e}")
        return False
    except FileNotFoundError:
        print("⚠️ pytest not found, skipping tests")
        return True


def main():
    """Main setup function."""
    print("🚀 Setting up Text Chunking Tool...")
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed: Could not install requirements")
        return False
    
    # Create directories
    create_directories()
    
    # Run tests
    if not run_tests():
        print("⚠️ Setup completed with test failures")
        return False
    
    print("✅ Setup completed successfully!")
    print("\n📖 Next steps:")
    print("1. Run the web interface: streamlit run app.py")
    print("2. Or use the CLI: python cli.py --help")
    print("3. Check the README.md for more information")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
