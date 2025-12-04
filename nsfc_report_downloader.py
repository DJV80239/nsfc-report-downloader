import os
import time
from urllib.parse import urljoin

from PIL import Image
import glob

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# 下载不同报告只需在这里修改对应网址：DETAIL_URL
DETAIL_URL = "https://kd.nsfc.cn/finalDetails?id=xxxxxxxxxxxxxxxxxxxx"
BASE_URL = "https://kd.nsfc.cn"
SAVE_DIR = "nsfc_pages"


def images_to_pdf(folder, pdf_name="report.pdf"):
    """将 folder 下的 page_*.png 合成为一个多页 PDF"""
    pattern = os.path.join(folder, "page_*.png")
    files = sorted(glob.glob(pattern))

    if not files:
        print("没有找到任何 page_*.png 图片，无法生成 PDF")
        return

    images = []
    for f in files:
        img = Image.open(f)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        images.append(img)

    pdf_path = os.path.join(folder, pdf_name)
    images[0].save(pdf_path, save_all=True, append_images=images[1:])
    print(f"PDF 已生成：{pdf_path}")


def main():
    os.makedirs(SAVE_DIR, exist_ok=True)

    # 启动浏览器
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # options.add_argument("--headless=new")  # 如不需要界面，取消注释
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 20)

    driver.get(DETAIL_URL)

    # 1. 点击“在线阅读”按钮（使用文字来定位）
    try:
        view_btn = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//span[contains(text(), '在线阅读')]")
            )
        )
        view_btn.click()
    except TimeoutException:
        print("找不到『在线阅读』按钮，请检查页面是否需要下拉滚动。")
        driver.quit()
        return

    # 等待 image viewer 出现
    time.sleep(1.5)

    # 2. 建立 requests Session 来下载图片
    session = requests.Session()

    # 复制 cookie
    for c in driver.get_cookies():
        session.cookies.set(c["name"], c["value"])

    headers = {
        "User-Agent": driver.execute_script("return navigator.userAgent;")
    }

    last_src = None
    page = 1

    # 3. 循环：下载当前页 → 点击下一页 → 直到最后一页
    while True:
        try:
            # 等待当前页图片加载
            img_elem = wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "img.el-image-viewer__img")
                )
            )

            src = img_elem.get_attribute("src")
            if not src:
                print("当前图片无 src，结束。")
                break

            # 如果翻页后 src 和上一轮一样，说明已经翻到头了/翻页失败
            if src == last_src:
                print("检测到翻页后图片未变化，可能已到最后一页，结束。")
                break

            # 记录当前 src，供下一轮比较
            last_src = src

            # 补全 URL
            img_url = urljoin(BASE_URL, src)

            print(f"[+] 第 {page} 页：{img_url}")

            # 下载图片
            r = session.get(img_url, headers=headers)
            r.raise_for_status()

            out_path = os.path.join(SAVE_DIR, f"page_{page:03d}.png")
            with open(out_path, "wb") as f:
                f.write(r.content)
            print(f"    已保存 {out_path}")

            page += 1

            # 找到“下一页”按钮
            try:
                next_btn = driver.find_element(
                    By.CSS_SELECTOR,
                    "span.el-image-viewer__btn.el-image-viewer__next"
                )
            except NoSuchElementException:
                print("没有找到下一页按钮，结束。")
                break

            # 检查是否 disabled，例如 class 中包含 is-disabled
            if "is-disabled" in (next_btn.get_attribute("class") or ""):
                print("下一页按钮已禁用，结束。")
                break

            # 点击下一页
            next_btn.click()
            time.sleep(3)  # 给新一页加载时间

        except TimeoutException:
            print("等待图片超时，结束。")
            break

    driver.quit()
    print("图片下载完成，开始合成 PDF...")

    # 合成 PDF（如不需要，直接注释掉这一行）
    images_to_pdf(SAVE_DIR, pdf_name="NSFC_结题报告.pdf")
    print("全部完成！")


if __name__ == "__main__":
    main()
