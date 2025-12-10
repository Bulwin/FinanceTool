# Получение credentials.json для Google Drive API

## Шаг 1: Создание проекта
1. Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
2. Нажмите на выпадающий список проектов в верхней панели
3. Нажмите "Новый проект"
4. Введите название проекта (например, "Docs Packer")
5. Нажмите "Создать"

## Шаг 2: Включение Google Drive API
1. В боковом меню выберите "APIs & Services" > "Library"
2. В поиске введите "Google Drive API"
3. Нажмите на результат "Google Drive API"
4. Нажмите кнопку "Enable" (или "Включить")

## Шаг 3: Настройка экрана согласия OAuth
1. В боковом меню выберите "APIs & Services" > "OAuth consent screen"
2. Выберите "External" и нажмите "Create"
3. Заполните обязательные поля:
   - App name: Docs Packer
   - User support email: ваш email
   - Developer contact information: ваш email
4. Нажмите "Save and Continue"
5. На экране "Scopes" нажмите "Add or Remove Scopes"
6. Найдите и выберите "https://www.googleapis.com/auth/drive.file"
7. Нажмите "Update"
8. Нажмите "Save and Continue"
9. На экране "Test users" нажмите "Add Users"
10. Добавьте свой Google email
11. Нажмите "Save and Continue"

## Шаг 4: Создание учетных данных OAuth
1. В боковом меню выберите "APIs & Services" > "Credentials"
2. Нажмите "Create Credentials" > "OAuth client ID"
3. Выберите тип приложения "Desktop application"
4. Введите название (например, "Docs Packer Desktop")
5. Нажмите "Create"
6. В появившемся окне нажмите "Download JSON"
7. Переименуйте скачанный файл в credentials.json
8. Поместите файл credentials.json в корневую папку приложения (c:/Unit/Docs Packer)

## Шаг 5: Получение токена
1. Запустите windows/get_token.bat
2. В открывшемся браузере:
   - Выберите свой Google аккаунт
   - На экране "Google не подтвердил это приложение" нажмите "Продолжить"
   - Нажмите "Продолжить" для предоставления доступа
3. После успешной авторизации, в папке проекта появится файл token.json

## Важные замечания
- Храните файлы credentials.json и token.json в безопасном месте
- Не включайте эти файлы в систему контроля версий
- При изменении области доступа (scopes) нужно заново получить токен
- При возникновении проблем проверьте:
  * Включен ли Google Drive API
  * Добавлен ли ваш email в список тестовых пользователей
  * Правильно ли настроен экран согласия OAuth
  * Находится ли credentials.json в корневой папке проекта
