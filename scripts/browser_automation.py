#!/usr/bin/env python3
"""
腾讯云文档测试 - 浏览器自动化脚本

此脚本用于自动打开阿拉丁文档测试Agent工具页面，
按照测试流程配置工具并提交文档链接进行测试。

使用方式:
    python browser_automation.py <写写链接> [--scene <场景>] [--extra <额外要求>]

场景类型:
    default     - 通用文档测试（默认）
    code_check  - 参数代码组合检查
    step_check  - 操作步骤检查+前端自动化
    compare     - 竞品对比
    tapd        - TAPD回归检查
    partial     - 文档局部更新测试
"""

import argparse
import platform
import subprocess
import sys
import time
import re

# 阿拉丁文档测试Agent工具地址
TOOL_URL = "https://aladin.woa.com/CPEO/agent/document-integrity"

# 场景-提示词映射
SCENE_PROMPT_MAP = {
    "default": "文档测试4.0",
    "code_check": "参数代码组合检查",
    "step_check": "操作步骤检查",
    "compare": "文档测试4.0",
    "tapd": "文档测试4.0",
    "partial": "文档测试4.0",
}

# 场景描述
SCENE_DESC = {
    "default": "通用文档测试",
    "code_check": "参数代码组合检查",
    "step_check": "操作步骤检查+前端自动化",
    "compare": "竞品对比",
    "tapd": "TAPD回归检查",
    "partial": "文档局部更新测试",
}


def validate_write_url(url: str) -> bool:
    """验证写写链接格式"""
    pattern = r'^https://write\.woa\.com/document/\d+$'
    return bool(re.match(pattern, url))


def detect_scene(write_url: str, extra: str = "") -> str:
    """根据用户输入自动检测测试场景"""
    extra_lower = extra.lower() if extra else ""

    if "竞品对比" in extra or "竞品" in extra_lower:
        return "compare"
    if "缺陷单" in extra or "tapd" in extra_lower or "回归" in extra:
        return "tapd"
    if "局部" in extra or "检查本次更新" in extra or "指定章节" in extra:
        return "partial"
    if "代码检查" in extra or "参数检查" in extra or "代码片段" in extra:
        return "code_check"
    if "操作步骤" in extra or "前端自动化" in extra or "测试用例" in extra:
        return "step_check"

    return "default"


def build_input_text(write_url: str, tapd_url: str = "", extra: str = "") -> str:
    """构建工具输入框的文本内容"""
    lines = [write_url]

    if tapd_url:
        lines.append(tapd_url)

    if extra:
        lines.append(extra)

    return "\n".join(lines)


def open_browser(url: str) -> bool:
    """使用系统默认浏览器打开URL"""
    system = platform.system()

    try:
        if system == "Darwin":  # macOS
            subprocess.run(["open", url], check=True)
        elif system == "Linux":
            subprocess.run(["xdg-open", url], check=True)
        elif system == "Windows":
            subprocess.run(["start", url], shell=True, check=True)
        else:
            print(f"❌ 不支持的操作系统: {system}")
            return False

        print(f"✅ 已在浏览器中打开: {url}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打开浏览器失败: {e}")
        return False
    except FileNotFoundError:
        print("❌ 未找到浏览器命令，请手动打开以下链接:")
        print(f"   {url}")
        return False


def print_operation_guide(scene: str, input_text: str, prompt_name: str):
    """打印浏览器操作指引"""
    print("\n" + "=" * 60)
    print(f"📋 文档测试操作指引 — {SCENE_DESC.get(scene, '通用测试')}")
    print("=" * 60)

    print(f"\n🔧 第1步：选择提示词")
    print(f"   在提示词配置中选择: \"{prompt_name}\"")
    print(f"   ⚠️  选择后必须点击「确认」按钮！")

    print(f"\n🤖 第2步：选择模型")
    print(f"   推荐: DeepSeek-V3.1")
    print(f"   备选: DeepSeek-R1-0528（输出异常时切换）")

    print(f"\n📝 第3步：在输入框中填写以下内容:")
    print("-" * 40)
    print(input_text)
    print("-" * 40)

    print(f"\n🚀 第4步：点击发送/提交按钮")
    print(f"\n⏳ 第5步：等待结果输出（通常 1-5 分钟）")

    if scene == "step_check":
        print(f"\n📊 第6步：查看操作步骤测试用例")
        print(f"   生成后可在阿拉丁平台调试并执行")
        print(f"   点击「执行历史」查看测试报告")

    print("\n" + "=" * 60)


def run_with_playwright(write_url: str, scene: str, input_text: str, prompt_name: str):
    """
    使用 Playwright 进行浏览器自动化操作。
    此函数提供了完整的自动化流程模板，
    实际执行时通过 Playwright MCP 工具链调用。
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("⚠️  Playwright 未安装，切换到系统浏览器模式")
        return False

    print("🚀 正在启动 Playwright 浏览器自动化...")

    with sync_playwright() as p:
        # 启动浏览器（使用有头模式，方便用户观察）
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080}
        )

        # 尝试加载已保存的登录状态
        auth_file = "~/.tc-doc-tester-auth.json"
        try:
            import os
            auth_path = os.path.expanduser(auth_file)
            if os.path.exists(auth_path):
                context = browser.new_context(
                    storage_state=auth_path,
                    viewport={"width": 1920, "height": 1080}
                )
                print("✅ 已加载登录状态")
        except Exception:
            print("⚠️  未找到登录状态，可能需要手动登录")

        page = context.new_page()

        # 1. 访问工具页面
        print(f"\n📌 正在访问: {TOOL_URL}")
        page.goto(TOOL_URL, wait_until="networkidle")
        print("✅ 页面加载完成")

        # 2. 截图确认页面状态
        page.screenshot(path="/tmp/tc-doc-tester-step1.png")
        print("📸 已截图: /tmp/tc-doc-tester-step1.png")

        # 3. 检查是否需要登录
        if "login" in page.url.lower() or page.query_selector("[class*='login']"):
            print("\n⚠️  需要登录！请在浏览器中完成登录...")
            print("   登录完成后按 Enter 继续...")
            input()

            # 保存登录状态
            import os
            auth_path = os.path.expanduser(auth_file)
            context.storage_state(path=auth_path)
            print("✅ 登录状态已保存")

        # 4. 选择提示词
        print(f"\n🔧 正在选择提示词: {prompt_name}")
        # 注意：实际选择器需要根据页面DOM结构确定
        # 以下为示意代码，实际使用时需根据页面结构调整
        try:
            # 查找提示词下拉菜单并点击
            prompt_selector = page.query_selector("[class*='prompt'], [class*='select']")
            if prompt_selector:
                prompt_selector.click()
                time.sleep(1)

                # 选择对应的提示词选项
                option = page.query_selector(f"text={prompt_name}")
                if option:
                    option.click()
                    time.sleep(0.5)

                # 点击确认按钮
                confirm_btn = page.query_selector("text=确认")
                if confirm_btn:
                    confirm_btn.click()
                    print(f"✅ 已选择提示词: {prompt_name}")
                    time.sleep(1)
        except Exception as e:
            print(f"⚠️  自动选择提示词失败: {e}")
            print(f"   请手动选择提示词: {prompt_name}")

        # 5. 输入文档链接
        print(f"\n📝 正在输入测试内容...")
        try:
            # 查找输入框并填写内容
            input_box = page.query_selector(
                "textarea, [class*='input'], [contenteditable='true']"
            )
            if input_box:
                input_box.fill(input_text)
                print("✅ 已输入测试内容")
            else:
                print("⚠️  未找到输入框，请手动输入")
        except Exception as e:
            print(f"⚠️  自动输入失败: {e}")

        # 6. 截图确认当前状态
        page.screenshot(path="/tmp/tc-doc-tester-step2.png")
        print("📸 已截图: /tmp/tc-doc-tester-step2.png")

        # 7. 点击发送按钮
        print(f"\n🚀 正在提交...")
        try:
            send_btn = page.query_selector(
                "[class*='send'], [class*='submit'], button:has-text('发送')"
            )
            if send_btn:
                send_btn.click()
                print("✅ 已点击发送")
            else:
                print("⚠️  未找到发送按钮，请手动点击")
        except Exception as e:
            print(f"⚠️  自动提交失败: {e}")

        # 8. 等待结果
        print(f"\n⏳ 正在等待测试结果（最长等待 5 分钟）...")
        max_wait = 300  # 5 分钟
        check_interval = 15  # 每 15 秒检查一次
        elapsed = 0

        while elapsed < max_wait:
            time.sleep(check_interval)
            elapsed += check_interval
            print(f"   已等待 {elapsed} 秒...")

            # 截图检查进度
            page.screenshot(path=f"/tmp/tc-doc-tester-progress-{elapsed}.png")

            # 尝试检测结果是否已输出（根据页面结构判断）
            try:
                result_element = page.query_selector(
                    "[class*='result'], [class*='report'], [class*='output']"
                )
                if result_element:
                    result_text = result_element.inner_text()
                    if len(result_text) > 100:  # 结果内容足够长
                        print("✅ 检测到测试结果输出！")
                        break
            except Exception:
                pass

        # 9. 提取结果
        print(f"\n📊 正在提取测试结果...")
        page.screenshot(path="/tmp/tc-doc-tester-result.png")
        print("📸 最终截图: /tmp/tc-doc-tester-result.png")

        try:
            # 提取页面中的结果文本
            result_text = page.inner_text("body")
            result_file = "/tmp/tc-doc-tester-result.txt"
            with open(result_file, "w", encoding="utf-8") as f:
                f.write(result_text)
            print(f"✅ 测试结果已保存: {result_file}")
        except Exception as e:
            print(f"⚠️  提取结果失败: {e}")

        # 保持浏览器打开供用户查看
        print("\n💡 浏览器保持打开状态，可手动查看详细结果")
        print("   按 Enter 关闭浏览器...")
        input()

        browser.close()
        return True


def main():
    parser = argparse.ArgumentParser(
        description="腾讯云文档测试 - 浏览器自动化工具"
    )
    parser.add_argument(
        "write_url",
        help="写写链接（必填），格式: https://write.woa.com/document/xxx"
    )
    parser.add_argument(
        "--scene",
        choices=list(SCENE_PROMPT_MAP.keys()),
        default=None,
        help="测试场景（可选，默认自动检测）"
    )
    parser.add_argument(
        "--tapd",
        default="",
        help="TAPD需求链接（可选）"
    )
    parser.add_argument(
        "--extra",
        default="",
        help="其他测试要求（可选），如竞品对比链接、局部检查说明等"
    )
    parser.add_argument(
        "--playwright",
        action="store_true",
        default=False,
        help="使用 Playwright 进行自动化操作（默认使用系统浏览器）"
    )

    args = parser.parse_args()

    # 验证写写链接
    if not validate_write_url(args.write_url):
        print(f"❌ 无效的写写链接格式: {args.write_url}")
        print(f"   正确格式: https://write.woa.com/document/123456789")
        sys.exit(1)

    # 自动检测或使用指定场景
    scene = args.scene or detect_scene(args.write_url, args.extra)
    prompt_name = SCENE_PROMPT_MAP[scene]

    # 构建输入文本
    input_text = build_input_text(args.write_url, args.tapd, args.extra)

    print(f"\n🔍 文档测试信息:")
    print(f"   写写链接: {args.write_url}")
    print(f"   测试场景: {SCENE_DESC[scene]}")
    print(f"   提示词:   {prompt_name}")
    if args.tapd:
        print(f"   TAPD链接: {args.tapd}")
    if args.extra:
        print(f"   额外要求: {args.extra}")

    if args.playwright:
        # 使用 Playwright 自动化
        success = run_with_playwright(
            args.write_url, scene, input_text, prompt_name
        )
        if not success:
            print("\n⚠️  Playwright 自动化失败，切换到系统浏览器模式")
            open_browser(TOOL_URL)
            print_operation_guide(scene, input_text, prompt_name)
    else:
        # 使用系统浏览器
        open_browser(TOOL_URL)
        print_operation_guide(scene, input_text, prompt_name)


if __name__ == "__main__":
    main()
