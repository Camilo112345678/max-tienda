FROM nginx:1.27-alpine
ARG API_URL=https://marketplace-usc-catalogo.onrender.com/api
COPY . /usr/share/nginx/html
RUN sed -i "s|^var API_URL = .*;|var API_URL = \\\"${API_URL}\\\";|" /usr/share/nginx/html/config.js
EXPOSE 80
