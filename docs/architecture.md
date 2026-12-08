# Архітектура
Flask Blueprints (контролери), Jinja (представлення), SQLite (репозиторій), GoF (бізнес-логіка).
## Use cases
Гість: каталог, реєстрація, вхід. Студент: запис, навчання, тест, прогрес, сертифікат, рекомендації. Викладач: створення/редагування курсу, результати. Адміністратор: перегляд користувачів, курси, звіти.
## Зв'язки
User 1:N Course; Course 1:N Module; Module 1:N Material; User N:M Course через Enrollment; User 1:N Attempt; User 1:N Certificate.
## GoF
Factory Method: Creator → TextCreator, VideoCreator, QuizCreator. Builder: CourseBuilder → Course/Module/Material. Observer: EventBus → ProgressObserver, CertificateObserver (послідовно). Strategy: RecommendationStrategy → CategoryStrategy, PopularStrategy.
## Обмеження
Локальний навчальний прототип; оплата умовна, відео демонстраційне, рейтинг за прогресом. Повний звіт, графічні UML та перевірка браузера ще потрібні.
