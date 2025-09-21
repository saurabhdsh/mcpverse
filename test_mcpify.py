#!/usr/bin/env python3
"""Test script to verify MCPify installation and basic functionality."""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing imports...")
    
    try:
        from mcpify.core.converter import MCPConverter
        from mcpify.core.discovery import ToolDiscovery
        from mcpify.core.generator import MCPGenerator
        from mcpify.core.schemas import MCPTool, GovernancePolicy
        from mcpify.cli.app import app
        from mcpify.registry.app import create_app
        print("✅ All imports successful")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality."""
    print("\n🔧 Testing basic functionality...")
    
    try:
        from mcpify.core.converter import MCPConverter
        from mcpify.core.schemas import MCPTool, GovernancePolicy
        
        # Test converter initialization
        converter = MCPConverter()
        print("✅ Converter initialized")
        
        # Test governance policy
        policy = GovernancePolicy(
            allow_frameworks=["langgraph"],
            max_tools_per_project=5
        )
        print("✅ Governance policy created")
        
        # Test tool creation
        tool = MCPTool(
            name="test_tool",
            description="Test tool",
            input_schema={"type": "object", "properties": {}},
            framework="langgraph"
        )
        print("✅ Tool created")
        
        # Test tool validation
        errors = converter.validate_tools([tool])
        print(f"✅ Tool validation: {len(errors)} errors")
        
        return True
    except Exception as e:
        print(f"❌ Functionality error: {e}")
        return False

def test_cli():
    """Test CLI functionality."""
    print("\n🖥️ Testing CLI...")
    
    try:
        from mcpify.cli.app import app
        print("✅ CLI app loaded")
        
        # Test that we can get help
        import typer
        from typer.testing import CliRunner
        
        runner = CliRunner()
        result = runner.invoke(app, ["--help"])
        
        if result.exit_code == 0:
            print("✅ CLI help command works")
            return True
        else:
            print(f"❌ CLI help failed: {result.exit_code}")
            return False
            
    except Exception as e:
        print(f"❌ CLI error: {e}")
        return False

def test_registry():
    """Test registry functionality."""
    print("\n📦 Testing registry...")
    
    try:
        from mcpify.registry.app import create_app
        from mcpify.registry.database import Database
        
        # Test app creation
        app = create_app()
        print("✅ Registry app created")
        
        # Test database
        db = Database()
        print("✅ Database initialized")
        
        return True
    except Exception as e:
        print(f"❌ Registry error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 MCPify Test Suite")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_basic_functionality,
        test_cli,
        test_registry,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! MCPify is ready to use.")
        print("\nNext steps:")
        print("1. Run the demo: python examples/demo.py")
        print("2. Try the CLI: python -m mcpify --help")
        print("3. Start the registry: python scripts/run_registry.py")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
