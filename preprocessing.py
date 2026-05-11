import re

def clean_text(text):

    text = str(text)

    text = text.lower()

    text = re.sub(r"http\S+|www\S+", "", text)

    text = re.sub(r"@\w+", "", text)

    text = re.sub(r"#", "", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def preprocess_texts(texts):
    return [clean_text(t) for t in texts]