import os
import time
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from google import genai

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

client = genai.Client(api_key=AQ.Ab8RN6K4sM2FGkHXGJPmTy4JglV_zboPPaVtMVQ32I5LEEp2hg)

def chunk_srt(srt_text, chunk_size=40):
    """SRT ෆයිල් එක කොටස් වලට කඩීම (ටයිම්ස්ටෑම්ප්ස් ආරක්ෂා කරමින්)"""
    blocks = srt_text.strip().split('\n\n')
    chunks = []
    for i in range(0, len(blocks), chunk_size):
        chunks.append("\n\n".join(blocks[i:i + chunk_size]))
    return chunks

def translate_chunk_to_spoken_sinhala(chunk_text: str) -> str:
    """Gemini හරහා ස්පෝකන් සිංහලට හැරවීම"""
    prompt = (
        "You are an expert movie subtitle translator. Translate the dialogue text in the following SRT chunk "
        "into natural, day-to-day spoken Sinhala (ස්පෝකන් සිංහල - කතා කරන භාෂාව). "
        "CRITICAL RULES:\n"
        "1. Do NOT translate or touch subtitle numbers and timestamps (e.g., 00:01:20,123 --> 00:01:25,456).\n"
        "2. Translate ONLY the spoken words into authentic, natural conversational Sinhala (e.g., use words like 'මචං', 'කොහොමද', 'යමු' instead of formal written terms).\n"
        "3. Maintain the exact SRT formatting structure.\n\n"
        f"{chunk_text}"
    )
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Error: {e}")
        return chunk_text  # මොකක්ම හරි අවස්ථාවක එරෝ එකක් ආවොත් පරණ ටෙක්ස්ට් එකම දෙනවා

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    
    if not doc.file_name.endswith(('.srt', '.txt')):
        await update.message.reply_text("మචං, `.srt` සබ්ටයිටල් ෆයිල් එකක්ම එවන්න!")
        return

    await update.message.reply_text("ෆයිල් එක ලැබුණා! ස්පෝකන් සිංහලට පට්ට විදිහට ට්‍රාන්ස්ලට් වෙමින් පවතී... පොඩ්ඩක් ඉන්න ⏳")

    file = await context.bot.get_file(doc.file_id)
    file_path = f"downloads_{doc.file_name}"
    await file.download_to_drive(file_path)

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        srt_content = f.read()

    try:
        # කොටස් වලට කැඩීම
        chunks = chunk_srt(srt_content, chunk_size=35)
        translated_chunks = []

        for index, chunk in enumerate(chunks):
            print(f"Translating chunk {index+1} of {len(chunks)}...")
            trans_chunk = translate_chunk_to_spoken_sinhala(chunk)
            translated_chunks.append(trans_chunk)
            time.sleep(2) # Rate limit එක පනින්නේ නැති වෙන්න පොඩි පරතරයක් (delay) තැබීම

        final_translated_content = "\n\n".join(translated_chunks)

        output_filename = f"Spoken_Sinhala_{doc.file_name}"
        with open(output_filename, 'w', encoding='utf-8') as f:
            f.write(final_translated_content)

        with open(output_filename, 'rb') as f:
            await update.message.reply_document(
                document=f, 
                filename=output_filename,
                caption="මෙන්න නියම ස්පෝකන් සිංහල සබ්ටයිටල් ෆයිල් එක! 🎬🔥"
            )

        os.remove(file_path)
        os.remove(output_filename)

    except Exception as e:
        await update.message.reply_text(f"අයියෝ, ට්‍රාන්ස්ලට් කරනකොට දෝෂයක් වුණා: {str(e)}")

def main():
    app = ApplicationBuilder().token8987535662:AAEonF43KsS4ITmtzqhytIr-6mZraAYdZ3Y().build()
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    print("බොට් වැඩ කරන්න පටන් ගත්තා...")
    app.run_polling()

if __name__ == '__main__':
    main()
