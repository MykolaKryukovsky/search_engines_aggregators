from celery import shared_task
import requests
from bs4 import BeautifulSoup
from django.utils import timezone
from .models import Vacancy


@shared_task
def scrape_external_jobs():
    """
    Фоновая задача для автоматического сбора вакансий.
    Благодаря 'django_elasticsearch_dsl' все сохраненные вакансии
    автоматически индексируются в Elasticsearch в реальном времени.
    """
    # URL сайта-донора (в качестве примера)
    url = "https://work.ua"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return f"Ошибка доступа к сайту: статус {response.status_code}"

        soup = BeautifulSoup(response.content, "html.parser")

        # Находим карточки вакансий на странице
        cards = soup.find_all("div", class_="card-hover")[:5]  # Берем первые 5 для теста

        saved_count = 0
        for card in cards:
            title_link = card.find("a", href=True)
            if not title_link:
                continue

            title = title_link.text.strip()
            vacancy_url = "" + title_link["href"]

            # Если вакансия уже есть в нашей БД, пропускаем (защита по unique url)
            if Vacancy.objects.filter(url=vacancy_url).exists():
                continue

            company = "Неизвестная компания"
            company_div = card.find("div", class_="mt-xs")
            if company_div:
                company = company_div.find("span").text.strip()

            desc_p = card.find("p", class_="text-muted")
            description = desc_p.text.strip() if desc_p else "Описание отсутствует."

            # Сохраняем в PostgreSQL (ES подхватит запись автоматически через сигналы Django)
            Vacancy.objects.create(
                title=title,
                company=company,
                description=description,
                city="Київ",
                salary_min=30000, # Пример статичного маппинга, если парсер не нашел текст зарплаты
                salary_max=50000,
                currency="UAH",
                url=vacancy_url,
                source="Work.ua"
            )
            saved_count += 1

        return f"Парсинг успешно завершен. Добавлено новых вакансий: {saved_count}"

    except Exception as e:
        return f"Произошла ошибка во время скрейпинга: {str(e)}"
