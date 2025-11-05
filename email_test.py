import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# 이메일 발신자 정보 설정
sender_email = "jkim36@deloitte.com"
sender_password = "akrtft038162'"
receiver_email = "jkim36@deloitte.com"

# 이메일 내용 설정
subject = "자동화된 이메일"
body = "안녕하세요, 이것은 파이썬으로 보낸 자동화된 이메일입니다."

# MIME 객체 생성
msg = MIMEMultipart()
msg['From'] = sender_email
msg['To'] = receiver_email
msg['Subject'] = subject
msg.attach(MIMEText(body, 'plain'))

# SMTP 서버 설정 및 이메일 전송
try:

    # TLS 사용
    # server = smtplib.SMTP('smtp.office365.com', 587)
    # server.starttls()

    # 또는 SSL 사용
    server = smtplib.SMTP_SSL('smtp.office365.com', 465)

    server.login(sender_email, sender_password)
    text = msg.as_string()
    server.sendmail(sender_email, receiver_email, text)
    print("이메일이 성공적으로 전송되었습니다.")
except Exception as e:
    print(f"이메일 전송에 실패하였습니다: {e}")
finally:
    server.quit()


import clipboard as cb

cb.paste()



import camelot
import pandas as pd

# PDF 파일 경로
pdf_path = "./MyReport.PDF"

# PDF에서 표 데이터를 추출
tables = camelot.read_pdf(pdf_path, pages='all')

# 추출한 데이터를 Excel 파일로 저장
with pd.ExcelWriter("output.xlsx") as writer:
    for i, table in enumerate(tables):
        df = table.df
        df.to_excel(writer, sheet_name=f"Table_{i+1}", index=False)