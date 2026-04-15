from googletrans import Translator

translator = Translator()

def translate_text(text, target="en"):

    result = translator.translate(text, dest=target)

    return result.text