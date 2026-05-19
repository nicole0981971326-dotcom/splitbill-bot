"""
分帳小幫手 LINE Bot - 主程式
====================================
這是 LINE Bot 的入口程式，負責接收 LINE 傳來的訊息，
並交給 handlers.py 處理。
"""

from flask import Flask, request, abort
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import Configuration
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent,
    PostbackEvent,
    JoinEvent,
    MemberJoinedEvent,
)
import os
from dotenv import load_dotenv

from database import init_db
from handlers import (
    handle_text_message,
    handle_postback,
    handle_join,
    handle_member_joined,
)

# 載入環境變數（從 .env 檔案讀取金鑰）
load_dotenv()

app = Flask(__name__)

# LINE Bot 設定
configuration = Configuration(
    access_token=os.getenv('LINE_CHANNEL_ACCESS_TOKEN', '')
)
handler = WebhookHandler(os.getenv('LINE_CHANNEL_SECRET', ''))

# 啟動時初始化資料庫
init_db()


@app.route("/", methods=['GET'])
def index():
    """首頁 - 用來測試伺服器是否正常運作"""
    return """
    <html>
        <head><title>分帳小幫手</title></head>
        <body style="font-family: sans-serif; text-align: center; padding: 50px;">
            <h1>💰 分帳小幫手</h1>
            <p>LINE Bot 正在運作中！</p>
            <p>請在 LINE 中加入機器人為好友，或加入群組使用。</p>
        </body>
    </html>
    """


@app.route("/callback", methods=['POST'])
def callback():
    """LINE 訊息接收端點"""
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        app.logger.error("簽章驗證失敗，請檢查 LINE_CHANNEL_SECRET 設定")
        abort(400)
    except Exception as e:
        app.logger.error(f"處理訊息時發生錯誤: {e}")

    return 'OK'


# 收到文字訊息時觸發
@handler.add(MessageEvent, message=TextMessageContent)
def on_message(event):
    handle_text_message(event, configuration)


# 收到按鈕點擊（Postback）時觸發
@handler.add(PostbackEvent)
def on_postback(event):
    handle_postback(event, configuration)


# 機器人被加入群組時觸發
@handler.add(JoinEvent)
def on_join(event):
    handle_join(event, configuration)


# 群組有新成員加入時觸發
@handler.add(MemberJoinedEvent)
def on_member_joined(event):
    handle_member_joined(event, configuration)


if __name__ == "__main__":
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
