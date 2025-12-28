# 有听网有声书下载

修改`download.py`中`main`函数中的配置，然后执行`uv run ./download.py`，使用<kbd>Ctrl</kbd>+<kbd>C</kbd>暂停/终止下载，重新运行支持断点续传。

## 配置说明
- `url_tpl`: 书籍音频源链接， 如《覆汉》一书的第一章`https://oss-links.guoguo.org.cn/uploads/t001/14-%E8%A6%86%E6%B1%89/01.mp3`, 那么改写成模板应该是`https://oss-links.guoguo.org.cn/uploads/t001/14-%E8%A6%86%E6%B1%89/{num}.mp3`
- `num_tpl`: 章节数字的模板，如`01`为`{:02d}`，`001`为`{:03d}`
- `num_min`与`num_max`：书籍第一章与最后一章的数字

## 如何找到书籍音频源链接
浏览器中点开有听网任意书籍的第一章，打开开发者工具，选择元素，<kdb>Ctrl</kbd>+<kbd>F</kbd>搜索`jp_audio_0`。