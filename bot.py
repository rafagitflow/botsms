import os
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

from sms_activate import list_services, list_countries, get_prices
from asaas import get_balance, get_account
from storage import get_user, save_user, add_history

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton('Serviços', callback_data='show_services')],
        [InlineKeyboardButton('Países', callback_data='show_countries')],
        [InlineKeyboardButton('Perfil', callback_data='profile')],
    ]
    await update.message.reply_text('Escolha uma opção:', reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    if data == 'show_services':
        try:
            services = list_services()
        except Exception as e:
            await query.edit_message_text(f'Erro ao buscar serviços: {e}')
            return
        keyboard = []
        for s in services[:20]:
            sid = s.get('id') or s.get('code') or s.get('name')
            text = f"{s.get('name', sid)}"
            keyboard.append([InlineKeyboardButton(text, callback_data=f'service:{sid}')])
        await query.edit_message_text('Serviços disponíveis:', reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith('service:'):
        sid = data.split(':', 1)[1]
        try:
            prices = get_prices(service_id=sid)
        except Exception as e:
            await query.edit_message_text(f'Erro ao buscar preços: {e}')
            return
        text = f'Preços para serviço {sid}:\n'
        if not prices:
            text += 'Sem preços disponíveis.'
        for p in prices[:20]:
            country = p.get('country', {}).get('name') if isinstance(p.get('country'), dict) else p.get('country')
            price = p.get('price') or p.get('cost') or p.get('priceUsd')
            text += f"{country}: {price}\n"
        await query.edit_message_text(text)

    elif data == 'show_countries':
        try:
            countries = list_countries()
        except Exception as e:
            await query.edit_message_text(f'Erro ao buscar países: {e}')
            return
        keyboard = []
        for c in countries[:50]:
            cid = c.get('id')
            keyboard.append([InlineKeyboardButton(c.get('name', str(cid)), callback_data=f'country:{cid}')])
        await query.edit_message_text('Selecione o país:', reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith('country:'):
        cid = data.split(':', 1)[1]
        try:
            services = list_services()
        except Exception as e:
            await query.edit_message_text(f'Erro ao buscar serviços: {e}')
            return
        keyboard = []
        for s in services[:20]:
            sid = s.get('id') or s.get('code')
            keyboard.append([InlineKeyboardButton(s.get('name', sid), callback_data=f'buy:{sid}:{cid}')])
        await query.edit_message_text('Serviços neste país:', reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith('buy:'):
        # buy:service:country
        _, sid, cid = data.split(':', 2)
        # For demo, just record a purchase intent
        record = {'action': 'buy', 'service': sid, 'country': cid}
        try:
            add_history(user_id, record)
        except Exception:
            pass
        await query.edit_message_text(f'Pedido criado para serviço {sid} no país {cid}. Para finalizar, entre em contato com o admin.')

    elif data == 'profile':
        try:
            acct = get_account()
        except Exception:
            acct = {}
        try:
            bal = get_balance()
        except Exception:
            bal = {}
        user = get_user(user_id)
        text = f"ID: {user_id}\n\nSaldo Asaas: {bal}\nPerfil Asaas: {acct}\n\nHistorico:\n"
        for h in user.get('history', [])[-10:]:
            text += str(h) + '\n'
        await query.edit_message_text(text)


def main():
    if not BOT_TOKEN:
        print('Set TELEGRAM_BOT_TOKEN environment variable')
        return
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print('Bot starting...')
    app.run_polling()

if __name__ == '__main__':
    main()
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
import requests
from dotenv import load_dotenv
import os
import asyncio

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Acessa o token da variável de ambiente
TOKEN = os.getenv('TELEGRAM_TOKEN')

# URL da API para enviar SMS
API_SMS_URL = 'URL_DA_SUA_API_DE_SMS'

# Função para iniciar o bot
async def start(update: Update, context):
    keyboard = [
        [InlineKeyboardButton("Iniciar envio de SMS", callback_data='start_sms')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('Bem-vindo ao Bot! Clique abaixo para começar a enviar SMS:', reply_markup=reply_markup)

# Função que será chamada quando o botão de "Iniciar envio de SMS" for pressionado
async def button(update: Update, context):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'start_sms':
        await query.edit_message_text(text="Digite o número de telefone e a mensagem para enviar o SMS:")

# Função para lidar com o envio do SMS
async def handle_sms(update: Update, context):
    # Supondo que o usuário envie o número e a mensagem no formato "Número|Mensagem"
    message = update.message.text
    try:
        phone, msg = message.split('|', 1)
        response = await send_sms(phone, msg)
        
        if response.status_code == 200:
            await update.message.reply_text("SMS enviado com sucesso!")
        else:
            await update.message.reply_text("Erro ao enviar SMS. Tente novamente.")
    except Exception as e:
        await update.message.reply_text(f"Erro ao processar sua solicitação: {str(e)}")

# Função que faz a requisição para a API de SMS
async def send_sms(phone, msg):
    payload = {
        'phone': phone,
        'message': msg
    }
    headers = {'Authorization': 'Bearer SUA_CHAVE_DE_API'}
    response = await requests.post(API_SMS_URL, data=payload, headers=headers)
    return response

# Função principal que configura o bot
async def main():
    # Usando a nova abordagem com Application no lugar de Updater
    application = Application.builder().token(TOKEN).build()
    
    # Adicionando os handlers
    application.add_handler(CommandHandler('start', start))  # Comando /start
    application.add_handler(CallbackQueryHandler(button))  # Botões inline
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_sms))  # Mensagens de SMS
    
    # Iniciando o bot com polling
    await application.run_polling()

# Rodar o bot diretamente
if __name__ == '__main__':
    # Usando asyncio.run() para garantir que a função main seja aguardada corretamente
    asyncio.run(main())
