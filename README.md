# 💰 分帳小幫手 LINE Bot

一個功能完整的 LINE 分帳機器人，把你和朋友的所有 LINE 群組變成超強分帳工具！

## ✨ 功能特色

- **📱 在 LINE 群組裡直接使用** — 不用裝 app，朋友打開 LINE 就能用
- **🎨 漂亮的 Flex Message 介面** — 像 app 一樣的卡片設計
- **💸 最少轉帳結算** — 自動計算「誰要轉錢給誰」的最簡方案
- **👥 多人群組支援** — 可以同時管理多個分帳群組（旅遊、室友、聚餐⋯）
- **🏷️ 8 種支出分類** — 餐飲、交通、住宿、娛樂、購物、票券、雜支、其他
- **📊 統計報表** — 查看各類別花費、每人付/分攤金額
- **📜 歷史紀錄** — 隨時翻看過往支出
- **❌ 撤銷支出** — 記錯了一鍵撤回
- **🌍 多幣別** — TWD、USD、JPY、EUR、CNY、KRW⋯
- **🚀 快速記帳語法** — 一句話搞定一筆帳
- **💬 自然中文對話** — 用「記帳」、「結算」、「看帳」就能操作

---

## 🎯 使用範例

```
你：成員 小明 小華 阿姨
🤖：✅ 已新增 3 位成員：小明, 小華, 阿姨

你：記帳
🤖：💰 請輸入金額和描述
你：1500 晚餐
🤖：[漂亮的卡片] 👤 誰付的錢？[小明][小華][阿姨]
你：[點 小明]
🤖：[卡片] 🏷️ 選擇分類 [🍽️餐飲][🚗交通]...
你：[點 餐飲]
🤖：✅ 支出已記錄
   🍽️ 晚餐 / TWD 1,500
   付款人：小明 / 分攤：3 人
   • 小明 TWD 500
   • 小華 TWD 500
   • 阿姨 TWD 500

你：結算
🤖：💸 結算方案 - 只要 2 次轉帳就能結清！
   小華 ➜ 小明  TWD 500
   阿姨 ➜ 小明  TWD 500
```

也可以用**快速記帳語法**：
```
小明 1500 晚餐         → 小明付 1500，全員平均分攤
小明 600 計程車 小華   → 小明付 600，只有他和小華分攤
```

---

## 🚀 部署教學（給完全新手）

整個流程大約需要 **30-60 分鐘**，免費，不需要信用卡！

### 步驟總覽

1. 申請 LINE 機器人帳號（免費）
2. 把程式碼上傳到 GitHub（免費）
3. 部署到 Render 雲端平台（免費）
4. 把網址設定回 LINE
5. 開始使用！

---

### 📌 步驟 1：申請 LINE Bot 帳號

1. 前往 [LINE Developers Console](https://developers.line.biz/console/)
2. 用你的 LINE 帳號登入
3. 點 **Create a new provider**（建立提供者）
   - Provider 名稱隨便取，例如「我的機器人」
4. 在 Provider 內建立一個 **Messaging API channel**
   - **Channel name**：分帳小幫手（或你喜歡的名字）
   - **Channel description**：分帳小幫手
   - **Category**、**Subcategory** 隨便選
   - 上傳一張頭像（可選）
   - 同意條款後送出
5. 進入 channel 後找到兩個重要的金鑰：
   - **Channel secret**（在「Basic settings」分頁，往下滾找）
   - **Channel access token**（在「Messaging API」分頁，點「Issue」按鈕產生）
6. 把這兩個值先複製下來，等等會用到 ✏️

7. **重要設定**（在 Messaging API 分頁底部）：
   - **Auto-reply messages**：點「Edit」 → 關閉（Disabled）
   - **Greeting messages**：可開可關
   - **Allow bot to join group chats**：開啟（Enabled）✅

---

### 📌 步驟 2：把程式碼放上 GitHub

1. 註冊一個免費的 [GitHub 帳號](https://github.com/signup)
2. 登入後點右上角 **+** → **New repository**
3. Repository name 取一個（例如 `splitbill-bot`），選 Public（或 Private）
4. 勾選 **Add a README file**，按 **Create repository**
5. 在新建好的 repo 頁面點 **Add file** → **Upload files**
6. 把這些檔案全部拖進去：
   - `app.py`
   - `database.py`
   - `handlers.py`
   - `flex_templates.py`
   - `settle.py`
   - `requirements.txt`
   - `Procfile`
   - `runtime.txt`
   - `.gitignore`
   - `README.md`（這個檔案）
   - **不要上傳 `.env` 檔！**（裡面有金鑰）
7. 按 **Commit changes**

---

### 📌 步驟 3：部署到 Render（免費雲端伺服器）

1. 前往 [Render](https://render.com/) 並用 GitHub 帳號登入
2. 點 **New** → **Web Service**
3. 連結你剛才的 GitHub repo（按 **Connect** 旁的 Connect 按鈕）
4. 設定：
   - **Name**：splitbill-bot（隨便取）
   - **Region**：Singapore 或 Oregon
   - **Branch**：main
   - **Runtime**：Python 3
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
   - **Instance Type**：**Free**（免費方案）
5. 滾到下方 **Environment Variables**，新增兩個：
   - `LINE_CHANNEL_ACCESS_TOKEN` = 剛才複製的 access token
   - `LINE_CHANNEL_SECRET` = 剛才複製的 channel secret
6. 點 **Create Web Service**，等 2-3 分鐘部署
7. 部署完成後，畫面上方會出現一個網址，例如：
   `https://splitbill-bot-xxxx.onrender.com`
   把這個網址複製下來 ✏️

> ⚠️ **Render 免費方案的小注意**：機器人閒置 15 分鐘會「睡著」，被叫醒要等 30 秒左右才會回覆第一則訊息。之後就正常即時回應。

---

### 📌 步驟 4：把網址設回 LINE

1. 回到 LINE Developers Console，進入你的 channel
2. 點 **Messaging API** 分頁
3. 找到 **Webhook settings**：
   - **Webhook URL**：填入 `你的Render網址/callback`
     例如：`https://splitbill-bot-xxxx.onrender.com/callback`
   - 點 **Update**
   - 點 **Verify** 測試（會看到 Success ✅）
   - **Use webhook**：開啟（Enabled）✅

---

### 📌 步驟 5：加機器人到 LINE 群組

1. 在 LINE Developers Console 的 **Messaging API** 分頁，往下找到 **QR code**
2. 用你的 LINE 掃描這個 QR code，把機器人加為好友
3. 在你的 LINE 群組中：
   - 點群組設定 → 邀請 → 選擇你的機器人 → 邀請
4. 機器人加入群組後會自動跳出歡迎訊息 🎉
5. 開始用「成員 小明 小華」、「記帳」等指令吧！

---

## 📝 完整指令參考

### 成員管理
| 指令 | 說明 |
|---|---|
| `成員 小明 小華 阿姨` | 一次新增多位成員 |
| `看成員` | 查看目前所有成員 |
| `移除 小明` | 移除某位成員（需未被使用過） |

### 記帳
| 指令 | 說明 |
|---|---|
| `記帳` | 互動式新增支出（推薦新手） |
| `小明 200 午餐` | 快速記帳：小明付 200，全員平均分攤 |
| `小明 600 晚餐 小華 阿姨` | 小明付 600，只有他、小華、阿姨分攤 |

### 查詢
| 指令 | 說明 |
|---|---|
| `看帳` / `帳目` | 查看誰應收/應付多少 |
| `歷史` | 最近 15 筆支出記錄 |
| `統計` | 各類別、各成員花費統計 |

### 結算
| 指令 | 說明 |
|---|---|
| `結算` | 計算最少轉帳方案 |
| 點「✅ 確認結算」 | 完成轉帳後封存帳目，重新開始 |

### 設定
| 指令 | 說明 |
|---|---|
| `改名 我們的旅行` | 修改群組名稱 |
| `幣別 USD` | 修改顯示幣別（TWD/USD/JPY/EUR/CNY/KRW...） |
| `設定` | 查看目前設定 |

### 其他
| 指令 | 說明 |
|---|---|
| `選單` | 叫出按鈕介面 |
| `說明` | 看完整使用說明 |
| `取消` | 中斷目前操作 |

---

## 🛠️ 本機開發測試（進階）

如果你想在自己電腦先測試：

```bash
# 1. 安裝 Python 3.11+
# 2. 安裝套件
pip install -r requirements.txt

# 3. 複製 .env.example 為 .env，填入金鑰
cp .env.example .env

# 4. 啟動
python app.py

# 5. 用 ngrok 等工具建立公開網址轉接到 LINE
ngrok http 5000
```

---

## 📁 專案結構

```
splitbill-bot/
├── app.py              # Flask 入口、LINE webhook
├── handlers.py         # 訊息處理邏輯（指令解析）
├── database.py         # SQLite 資料庫操作
├── flex_templates.py   # Flex Message 卡片設計
├── settle.py           # 結算演算法（最少轉帳）
├── requirements.txt    # Python 套件清單
├── Procfile            # Render 啟動指令
├── runtime.txt         # Python 版本
├── .env.example        # 環境變數範本
├── .gitignore
└── README.md           # 本檔
```

---

## ❓ 常見問題

**Q：機器人沒有回應？**
- 確認 LINE Developers Console 的 Webhook URL 末尾有 `/callback`
- 確認「Use webhook」是開啟的
- 確認「Auto-reply messages」是關閉的（不然 LINE 自動回覆會搶先）

**Q：第一次傳訊息很慢？**
- Render 免費方案閒置 15 分鐘會睡覺，要等 30 秒喚醒。可以付費升級或改用其他平台。

**Q：資料會不見嗎？**
- Render 免費方案的檔案儲存不持久，建議升級或改接外部資料庫（如 PostgreSQL）。
- 對於輕度使用（旅行短期分帳）通常夠用，旅行結束後結算即可。

**Q：可以接信用卡刷卡功能嗎？**
- 為了你的安全，建議只記帳，實際金錢透過 LINE Pay / 街口 / 銀行轉帳。

---

## 🎁 想新增功能？

歡迎修改！這個專案開放給你自由擴充：
- 新增更多分類
- 修改顏色主題（編輯 `flex_templates.py` 最上方的 COLOR_*）
- 串接 OpenAI 自動辨識帳單照片
- 加入定期定額分帳（房租、訂閱）

有問題隨時找我（Claude）幫忙！💪
