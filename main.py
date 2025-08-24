# -*- coding: UTF-8 -*-

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Dict, Optional

import requests

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions

try:
    from shutil import which
except ImportError:
    from distutils.spawn import find_executable as which  # py<3.3 兼容

CONFIG_PATH = Path(__file__).with_name("config.json")


class NexusHD:
    def __init__(self, username: str, password: str, base_url: str = "https://www.nexushd.org/"):
        self.username = username
        self.password = password
        self.urlRoot = base_url.rstrip("/") + "/"
        self.loginPath = "takelogin.php"
        self.cookies: Optional[Dict[str, str]] = None

    def update_cookies(self, timeout: int = 20):
        """使用 requests 登录并抓取 cookie"""
        url = self.urlRoot + self.loginPath
        resp = requests.post(
            url,
            data={"username": self.username, "password": self.password},
            timeout=timeout,
            allow_redirects=True,
        )
        resp.raise_for_status()
        # 取最终响应或重定向链第一段的 cookie
        cj = resp.cookies if resp.cookies else (resp.history[0].cookies if resp.history else None)
        if not cj:
            raise RuntimeError("登录未返回任何 cookie，检查账号/密码或站点是否变更")
        self.cookies = requests.utils.dict_from_cookiejar(cj)

    # --- WebDriver 选择与创建 ---
    @staticmethod
    def _make_driver():
        """优先 PhantomJS；否则回落到无头 Chrome（Selenium 4 自动管理驱动）"""
        phantom = which("phantomjs") or which("phantomjs.exe")
        if phantom:
            try:
                drv = webdriver.PhantomJS(executable_path=phantom)
                drv.set_window_size(1280, 800)
                return drv, "phantomjs"
            except Exception:
                pass  # 回落到 Chrome

        # 无头 Chrome
        opts = ChromeOptions()
        opts.add_argument("--headless=new")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--window-size=1280,800")
        # Selenium 4 会自动找到/下载 chromedriver（无需 sudo）
        drv = webdriver.Chrome(options=opts)
        return drv, "chrome"

    def sign_in(self, screenshot_path: Path = Path("result.png")):
        assert self.cookies is not None, "请先调用 update_cookies() 获取登录 cookie"

        driver, kind = self._make_driver()
        try:
            # 先打开同域页面，才能写 cookie
            driver.get(self.urlRoot)

            # 写入 cookie
            for name, value in self.cookies.items():
                cookie = {"name": name, "value": value, "path": "/"}
                # domain 留空，Selenium 会写入当前域
                try:
                    driver.add_cookie(cookie)
                except Exception as e:
                    print(f"[WARN] 写 cookie {name} 失败：{e}")

            # 访问签到页并尝试提交
            driver.get(self.urlRoot + "signin.php")
            try:
                # 旧站点用 id='qr' 的按钮；若变更可在此调整
                textarea = driver.find_element(By.TAG_NAME, "textarea")
                textarea.send_keys(" [em4] ")
                driver.find_element(By.ID, "qr").click()
                print("[OK] 已尝试签到")
            except Exception:
                print(f"今日已签到或页面结构变更：{time.strftime('%Y-%m-%d', time.localtime())}")

            driver.save_screenshot(str(screenshot_path))
            print(f"[INFO] 截图已保存：{screenshot_path.resolve()}  （驱动：{kind}）")
        finally:
            driver.quit()


def load_or_init_config() -> dict:
    """加载 config.json；若不存在则生成模板并退出"""
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        # 基本校验
        if not cfg.get("username") or not cfg.get("password"):
            print(f"[ERR] {CONFIG_PATH} 中 username/password 为空，请填写后重试")
            sys.exit(2)
        return cfg

    # 生成模板
    tmpl = {
        "username": "your_username",
        "password": "your_password",
        "base_url": "https://www.nexushd.org/",
        "interval_seconds": 3600
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(tmpl, f, ensure_ascii=False, indent=2)
    print(f"[INIT] 已生成配置模板：{CONFIG_PATH}\n请编辑后重新运行。")
    sys.exit(0)


def main():
    cfg = load_or_init_config()

    parser = argparse.ArgumentParser(description="NexusHD 自动签到")
    parser.add_argument("--loop", action="store_true", help="开启循环模式，每隔一段时间重试")
    parser.add_argument("--interval", type=int, default=int(cfg.get("interval_seconds", 3600)),
                        help="循环间隔秒数（默认从 config.json 读取，缺省为 3600）")
    args = parser.parse_args()

    nhd = NexusHD(cfg["username"], cfg["password"], base_url=cfg.get("base_url", "https://www.nexushd.org/"))

    def once():
        nhd.update_cookies()
        nhd.sign_in()

    if not args.loop:
        once()
        return

    # 循环模式
    while True:
        try:
            print(f"[LOOP] {time.strftime('%F %T')} 开始签到尝试")
            once()
        except Exception as e:
            print(f"[ERR] 本次失败：{e}")
        # 休眠
        time.sleep(max(5, args.interval))

if __name__ == "__main__":
    main()
