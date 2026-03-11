import time
import random
import os
import db_manager
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Ссылка на категорию (можно менять на любую другую в Самокате)
URL = 'https://samokat.ru/category/produkty-11'

def parse_samokat():
    print("🚀 Инициализация Яндекс.Браузера...")
    
    options = uc.ChromeOptions()
    # Указываем путь к твоему Яндекс.Браузеру
    options.binary_location = r"C:\Users\parsa\AppData\Local\Yandex\YandexBrowser\Application\browser.exe"
    
    # Маскировка под реального пользователя
    options.add_argument('--no-first-run')
    options.add_argument('--password-store=basic')
    options.add_argument('--lang=ru')

    try:
        # Запускаем драйвер (version_main=142 соответствует твоему браузеру)
        driver = uc.Chrome(options=options, version_main=142)
        
        print(f"🌍 Переход на страницу: {URL}")
        driver.get(URL)
        
        # Ожидание появления хотя бы одного ценника (до 20 секунд)
        wait = WebDriverWait(driver, 20)
        wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), '₽')]")))
        
        print("⬇️ Прокрутка страницы для загрузки всех товаров...")
        # Листаем вниз 5 раз, чтобы подгрузить динамический контент
        for i in range(5):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            print(f"   Скролл {i+1}/5 завершен")

        # Ищем все элементы, содержащие символ рубля
        price_elements = driver.find_elements(By.XPATH, "//*[contains(text(), '₽')]")
        print(f"🔎 Найдено потенциальных ценников: {len(price_elements)}")

        parsed_data = []
        seen_names = set()

        for price_el in price_elements:
            try:
                # 1. Извлекаем и чистим цену
                raw_price = price_el.text
                # Убираем все, кроме цифр
                price_digits = "".join(filter(str.isdigit, raw_price))
                if not price_digits:
                    continue
                price = float(price_digits)

                # 2. Ищем название товара. 
                # Мы находимся в элементе цены, поднимаемся вверх к родителю (карточке),
                # чтобы найти там заголовок h3.
                # Обычно структура: Card -> ... -> Price
                parent_card = price_el.find_element(By.XPATH, "./ancestor::article | ./ancestor::div[contains(@class, 'ProductCard')]")
                
                try:
                    name_el = parent_card.find_element(By.TAG_NAME, "h3")
                    name = name_el.text.strip()
                except:
                    # Запасной вариант: берем первую строку текста из карточки
                    name = parent_card.text.split('\n')[0]

                if name and name not in seen_names and price > 0:
                    # Генерируем случайные данные для склада и срока (сайт их не дает)
                    stock = random.randint(5, 100)
                    expiry = random.randint(2, 14)
                    
                    parsed_data.append((name, price, stock, expiry))
                    seen_names.add(name)
                    print(f"✅ Спарсено: {name[:30]}... | {price} руб.")

            except Exception:
                continue

        # 3. Сохранение в базу данных
        if parsed_data:
            print(f"\n💾 Сохранение {len(parsed_data)} товаров в базу...")
            for item in parsed_data:
                db_manager.add_product(item[0], item[1], item[2], item[3])
            print("🏁 База данных успешно обновлена!")
        else:
            print("❌ Не удалось найти товары. Возможно, структура сайта изменилась или сработала защита.")

    except Exception as e:
        print(f"💀 Критическая ошибка парсинга: {e}")
    finally:
        if 'driver' in locals():
            driver.quit()
            print("🚪 Браузер закрыт.")

if __name__ == "__main__":
    # Сначала создаем таблицу в БД, если её нет
    db_manager.init_db()
    parse_samokat()