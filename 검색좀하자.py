from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

import time
import clipboard as cb

chromedriver_path = r".\chromedriver.exe"
service = webdriver.ChromeService(executable_path=chromedriver_path)
driver = webdriver.Chrome(service=service)
company_name = "오토앤"


def google_search_count(driver, company_name):
    query = ' "{}", "SMT", "채용"'.format(company_name)
    search_url = f"https://www.google.com/search?q={query}"
    driver.get(search_url)
    time.sleep(1)
    tools_css = "#hdtb-tls"
    tools_btn = driver.find_element("css selector", tools_css)
    tools_btn.click()

    # result_xpath = '//*[@id="result-stats"]/text()'
    time.sleep(2)  # 페이지 로딩 대기
    result_css = "#result-stats"
    result_text = driver.find_element("css selector", result_css).text
    print(company_name, ":", result_text)
    time.sleep(2)  # 페이지 로딩 대기
    return result_text

company_list = cb.paste().split("\r\n")
company_list

for company_name in company_list:
    google_search_count(driver, company_name)


# 실행 예시
google_search_count("Python 웹 스크래핑")