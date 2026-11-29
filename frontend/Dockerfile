FROM nginx:1.27-alpine
ARG API_URL=https://marketplace-usc-catalogo.onrender.com/api
COPY . /usr/share/nginx/html
RUN printf 'var API_URL = "%s";\n' "$API_URL" > /usr/share/nginx/html/config.js
EXPOSE 80
