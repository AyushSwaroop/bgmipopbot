import telebot
import qrcode
import time
from telebot.types import *

TOKEN="8531300936:AAFGwcG51AXKWkq9v2JIsjn3DITfUfamKNc"
ADMIN_ID=1957340334
UPI="theogayush@okaxis"

BUY_RATE=3
SELL_RATE=0.8

ADMIN_USERNAME="theogayush"

bot=telebot.TeleBot(TOKEN)

users={}

# MENU
def menu():
    m=ReplyKeyboardMarkup(resize_keyboard=True)
    m.add("🎮 Buy POP","💰 Sell POP")
    m.add("👨‍💻 Contact Admin")
    return m

# START
@bot.message_handler(commands=['start'])
def start(msg):

    bot.send_message(
        msg.chat.id,
        "🔥 BGMI POP MARKET",
        reply_markup=menu()
    )

# CONTACT
@bot.message_handler(func=lambda m:m.text=="👨‍💻 Contact Admin")
def contact(msg):

    bot.send_message(
        msg.chat.id,
        f"https://t.me/{ADMIN_USERNAME}"
    )

# BUY POP
@bot.message_handler(func=lambda m:m.text=="🎮 Buy POP")
def buy(msg):

    users[msg.chat.id]={"step":"buy_id"}

    bot.send_message(msg.chat.id,"Enter BGMI ID")

# SELL POP
@bot.message_handler(func=lambda m:m.text=="💰 Sell POP")
def sell(msg):

    users[msg.chat.id]={"step":"sell_qty"}

    bot.send_message(msg.chat.id,"Enter POP amount")

# FLOW
@bot.message_handler(content_types=['text','photo'])
def flow(msg):

    uid=msg.chat.id

    if uid not in users:
        return

    step=users[uid]["step"]

    try:

        if step=="buy_id":

            users[uid]["bgmi"]=msg.text
            users[uid]["step"]="buy_name"

            bot.send_message(uid,"Enter BGMI Name")


        elif step=="buy_name":

            users[uid]["bgmi_name"]=msg.text
            users[uid]["step"]="buy_official"

            bot.send_message(uid,"Enter Official Name")


        elif step=="buy_official":

            users[uid]["official"]=msg.text
            users[uid]["step"]="buy_qty"

            bot.send_message(uid,"Enter POP amount")


        elif step=="buy_qty":

            qty=int(msg.text)

            price=(qty/1000)*BUY_RATE

            upi=f"upi://pay?pa={UPI}&am={price}&cu=INR"

            img=qrcode.make(upi)
            img.save("qr.png")

            bot.send_photo(
                uid,
                open("qr.png","rb"),
                caption=f"""
🎮 BUY ORDER

BGMI ID: {users[uid]['bgmi']}
BGMI Name: {users[uid]['bgmi_name']}
Official Name: {users[uid]['official']}

POP: {qty}

Amount ₹{price}

Scan QR and pay
Send screenshot
"""
            )

            users[uid]["step"]="buy_proof"


        elif step=="sell_qty":

            qty=int(msg.text)

            price=(qty/1000)*SELL_RATE

            users[uid]["qty"]=qty
            users[uid]["price"]=price
            users[uid]["step"]="sell_upi"

            bot.send_message(
                uid,
                f"You will receive ₹{price}\nSend UPI ID or QR"
            )


        elif step=="sell_upi":

            data=users[uid]

            markup=InlineKeyboardMarkup()

            markup.add(
                InlineKeyboardButton(
                    "Send BGMI ID",
                    callback_data=f"bgmi_{uid}"
                )
            )

            if msg.content_type=="photo":

                bot.send_photo(
                    ADMIN_ID,
                    msg.photo[-1].file_id,
                    caption=f"SELL ORDER\nUser:{uid}\nPOP:{data['qty']}\nPay ₹{data['price']}",
                    reply_markup=markup
                )

            else:

                bot.send_message(
                    ADMIN_ID,
                    f"SELL ORDER\nUser:{uid}\nPOP:{data['qty']}\nPay ₹{data['price']}\nUPI:{msg.text}",
                    reply_markup=markup
                )

            bot.send_message(uid,"Sell request sent to admin")

            del users[uid]


        elif step=="buy_proof":

            if msg.content_type!="photo":

                bot.send_message(uid,"Send screenshot")
                return

            markup=InlineKeyboardMarkup()

            markup.add(
                InlineKeyboardButton("Approve",callback_data=f"a_{uid}"),
                InlineKeyboardButton("Reject",callback_data=f"r_{uid}")
            )

            bot.send_photo(
                ADMIN_ID,
                msg.photo[-1].file_id,
                caption=f"BUY ORDER\nUser:{uid}",
                reply_markup=markup
            )

            bot.send_message(uid,"Payment sent to admin")

    except:

        bot.send_message(uid,"Error occurred. Try again.")

# ADMIN SEND BGMI
@bot.callback_query_handler(func=lambda c:c.data.startswith("bgmi"))
def send_bgmi(call):

    uid=int(call.data.split("_")[1])

    users[ADMIN_ID]={"sendbgmi":uid}

    bot.send_message(
        ADMIN_ID,
        "Enter BGMI ID where user should send POP"
    )

# ADMIN REPLY
@bot.message_handler(func=lambda m:m.chat.id==ADMIN_ID)
def admin_reply(msg):

    if ADMIN_ID in users and "sendbgmi" in users[ADMIN_ID]:

        uid=users[ADMIN_ID]["sendbgmi"]

        bot.send_message(
            uid,
            f"""
🎮 SEND POP TO THIS BGMI ID

{msg.text}

POP send karke screenshot bheje
"""
        )

        del users[ADMIN_ID]

# APPROVE / REJECT
@bot.callback_query_handler(func=lambda c:c.data.startswith("a_") or c.data.startswith("r_"))
def approve(call):

    action,uid=call.data.split("_")

    uid=int(uid)

    if action=="a":

        bot.send_message(uid,"✅ Order Approved")

    else:

        bot.send_message(uid,"❌ Order Rejected")


# AUTO RESTART LOOP
while True:

    try:

        bot.infinity_polling()

    except Exception as e:

        print("Bot crashed, restarting...")
        time.sleep(5)