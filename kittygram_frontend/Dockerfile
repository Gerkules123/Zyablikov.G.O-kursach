# Первый этап: сборка приложения
FROM node:18-alpine AS build

WORKDIR /app

# Копируем файлы зависимостей
COPY package.json package-lock.json ./

# Устанавливаем зависимости
RUN npm ci

# Копируем исходный код
COPY . .

# Собираем приложение
RUN npm run build

# Второй этап: финальный образ
FROM alpine:latest

WORKDIR /app

# Копируем собранное приложение из первого этапа
COPY --from=build /app/build /app/build

# Создаём папку для статики
RUN mkdir -p /frontend_static

# Используем ENTRYPOINT для выполнения команды при запуске
ENTRYPOINT ["/bin/sh", "-c"]

# Команда по умолчанию
CMD ["cp -r /app/build/* /frontend_static/ && if [ -d /frontend_static/static ]; then cp -rf /frontend_static/static/* /frontend_static/ && rm -rf /frontend_static/static; fi && echo 'Static files prepared successfully' && tail -f /dev/null"]