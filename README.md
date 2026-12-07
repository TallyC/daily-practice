# 楞嚴咒・早課

大佛頂首楞嚴神咒的誦念、背誦與每日定課工具（純前端，無需安裝）。

- **念**：427 句、2620 字，每 20 句一段，咒心（第 419–427 句）自成一段；可遮字背誦、可切直書／橫書
- **記**：間隔複習。看前一句，默想下一句，再翻開核對
- **日課**：誦完每段打勾，全咒誦完得「圓滿」印；也可只持咒心
- 進度只存在瀏覽器，可在「設定」備份、合併還原

## 出處與狀態（重要）

- 經文：CBETA 電子佛典，大正藏 T19 No.945 卷七，依 CBETA 標示的句號分句，未改字。限非營利用途，授權 CC BY-NC-SA 4.0。
- **尚未與法鼓山課誦本核對。** 法鼓山楞嚴咒早課影片可供對照。
- **注音是暫用的字典音，未核對。** 來自 pinyin-data（Unicode 字典讀音）轉成注音，多音字約佔一半，必有錯誤；「南無」「𤙖」手動覆寫。使用者可在「念」點「改音」逐字修正，修正存於瀏覽器並含在備份中。法鼓山課誦本核對仍待進行。
- 重新產生注音：`python3 tools/make_zhuyin.py <pinyin.txt> data/lengyan.json data/zhuyin.json`，再 `python3 tools/build.py`。
- 缺字：㘑 㘕 𠼐 𤙖 𧹞 為生僻字，部分手機可能顯示為方框。

## 重新產生

```sh
python3 tools/extract_lengyan.py T19n0945.xml data/lengyan.json   # 從 CBETA 取經文，內建 427 句、2620 字檢查
python3 tools/build.py                                            # 嵌入 tools/template.html，輸出 index.html
```

舊版（通用習慣追蹤）在提交 `7a2fca1`。
