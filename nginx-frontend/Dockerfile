FROM nginx:alpine

COPY index.html /usr/share/nginx/html/index.html
COPY default.conf /etc/nginx/conf.d/default.conf   
COPY docker-dashboard.ico /usr/share/nginx/html/docker-dashboard.ico
COPY docker-dashboard.svg /usr/share/nginx/html/docker-dashboard.svg

EXPOSE 80
