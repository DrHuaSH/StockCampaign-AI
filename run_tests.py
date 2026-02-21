"""
测试运行脚本
运行所有单元测试并生成覆盖率报告
"""

import sys
import subprocess
import os


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("运行所有单元测试...")
    print("=" * 60)
    
    # 运行pytest
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "-x"  # 遇到第一个失败就停止
    ]
    
    result = subprocess.run(cmd)
    return result.returncode


def run_with_coverage():
    """运行测试并生成覆盖率报告"""
    print("=" * 60)
    print("运行测试并生成覆盖率报告...")
    print("=" * 60)
    
    # 检查是否安装了pytest-cov
    try:
        import pytest_cov
    except ImportError:
        print("\n⚠️  未安装pytest-cov，正在安装...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest-cov"])
    
    # 运行pytest with coverage
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/",
        "-v",
        "--cov=src",
        "--cov-report=html",
        "--cov-report=term"
    ]
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n" + "=" * 60)
        print("✅ 测试完成！覆盖率报告已生成到 htmlcov/ 目录")
        print("=" * 60)
        print("\n打开 htmlcov/index.html 查看详细覆盖率报告")
    
    return result.returncode


def run_specific_test(test_file):
    """运行特定测试文件"""
    print("=" * 60)
    print(f"运行测试: {test_file}")
    print("=" * 60)
    
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        f"tests/{test_file}",
        "-v",
        "--tb=short"
    ]
    
    result = subprocess.run(cmd)
    return result.returncode


def main():
    """主函数"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--coverage":
            return run_with_coverage()
        elif sys.argv[1] == "--file":
            if len(sys.argv) > 2:
                return run_specific_test(sys.argv[2])
            else:
                print("错误: 请指定测试文件名")
                print("用法: python run_tests.py --file test_xxx.py")
                return 1
        elif sys.argv[1] == "--help":
            print("测试运行脚本")
            print("\n用法:")
            print("  python run_tests.py              # 运行所有测试")
            print("  python run_tests.py --coverage   # 运行测试并生成覆盖率报告")
            print("  python run_tests.py --file <文件> # 运行特定测试文件")
            print("  python run_tests.py --help       # 显示帮助信息")
            return 0
    
    return run_all_tests()


if __name__ == "__main__":
    sys.exit(main())
