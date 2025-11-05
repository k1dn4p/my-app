from pptx import Presentation
from googletrans import Translator
import re
import os
import ssl
import urllib3

ssl._create_default_https_context = ssl._create_unverified_context

# Google Translate API 초기화
translator = Translator()

def is_korean(text):
    # 텍스트가 한글인지 확인하는 간단한 정규 표현식
    return re.search("[\u3131-\uD79D]", text) is not None

def translate_text(text):
    # 텍스트를 영어로 번역
    translated = translator.translate(text, src='ko', dest='en')
    return translated.text

def translate_pptx(input_file, output_file):
    # PPT 파일 열기
    prs = Presentation(input_file)

    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        if is_korean(run.text):
                            # 한글 텍스트를 영어로 번역
                            translated_text = translate_text(run.text)
                            run.text = translated_text

    # 번역된 PPT 저장
    prs.save(output_file)

# 사용 예시
folder_path = r"C:\Users\jkim36\OneDrive - Deloitte (O365D)\김진욱\참고자료\제안서"
input_pptx = os.path.join(folder_path,'Proposal_아시아나 화물사업부 매각관련_Draft_V1.2.pptx')
output_pptx = os.path.join(folder_path,'영문자동번역_Proposal_아시아나 화물사업부 매각관련_Draft_V1.2.pptx')
translate_pptx(input_pptx, output_pptx)