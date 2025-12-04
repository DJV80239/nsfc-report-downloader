# NSFC Report Downloader

一个用于自动下载国家自然科学基金（NSFC）结题报告在线阅读页面的简单工具。

- 自动进入“在线阅读”
- 自动翻页并下载 PNG 图片
- 自动合成 PDF（可选）

仅用于学习和个人备份，请遵守 NSFC 网站使用规定。


## 安装依赖
```
pip install -r requirements.txt
```

需要已安装最新版Google Chrome，Selenium 会自动匹配 chromedriver（无需手动安装）
。



## 使用方法

1. 打开脚本 `nsfc_report_downloader.py`
2. 修改开头的链接：
```
DETAIL_URL = "https://kd.nsfc.cn/finalDetails?id=xxxxxxxxxxxxxxxxxxxx"
```


3. 运行脚本：
```
python nsfc_report_downloader.py
```

生成的文件会保存在：
```
nsfc_pages/
```

## 依赖

selenium
requests
pillow



## 注意

- 请勿频繁爬取。
- 某些项目页数较多，运行时间可能稍长。
- 若网速加载页面较慢，可延长页面加载等待时间。

